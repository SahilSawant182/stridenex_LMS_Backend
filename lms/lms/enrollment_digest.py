import base64
import hashlib
import hmac
import json
import mimetypes
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal
from urllib.parse import quote

import frappe
from frappe import _
from frappe.utils import (
	add_to_date,
	cint,
	format_date,
	format_datetime,
	get_datetime,
	now_datetime,
)
from frappe.utils.file_manager import save_file


DOWNLOAD_LINK_LIFETIME_DAYS = 7
REPORT_RETENTION_DAYS = 30
REPORT_FILE_PREFIX = "LMS-Enrollment-Digest-"


def send_weekly_enrollment_digest():
	"""Email instructors a weekly summary and private PDF of day-wise enrollments from the past 7 days."""
	end = now_datetime()
	start = add_to_date(end, days=-7)
	enrollments = _collect_enrollments(start, end)
	if not enrollments:
		return

	recipients = _collect_recipients(enrollments)
	if not recipients:
		return

	user_details = _get_user_details(
		{user for users in recipients.values() for user in users}
	)
	reports_by_instructor = defaultdict(list)
	for enrollment in enrollments:
		doctype = {"Course": "LMS Course", "Batch": "LMS Batch"}[enrollment["category"]]
		for instructor in recipients.get((doctype, enrollment["parent_name"]), []):
			reports_by_instructor[instructor].append(enrollment)

	logo = frappe.db.get_single_value("Website Settings", "app_logo")
	brand_name = (
		frappe.db.get_single_value("Website Settings", "app_name")
		or "Learning Management System"
	)
	logo_file = (
		frappe.db.get_value(
			"File", {"file_url": logo}, ["name", "file_name"], as_dict=True
		)
		if logo
		else None
	)
	logo_content = frappe.get_doc("File", logo_file.name).get_content() if logo_file else None
	if logo_content and logo_file:
		mime_type = mimetypes.guess_type(logo_file.file_name)[0] or "image/png"
		logo_url = (
			f"data:{mime_type};base64,"
			f"{base64.b64encode(logo_content).decode('ascii')}"
		)
	else:
		logo_url = frappe.utils.get_url(quote(logo, safe="/:%?=&")) if logo else None
	period = {
		"start": format_datetime(start),
		"end": format_datetime(end),
		"start_date": format_date(start, "dd MMM yyyy"),
		"end_date": format_date(end, "dd MMM yyyy"),
		"start_dt": start,
		"end_dt": end,
	}

	for instructor, rows in reports_by_instructor.items():
		user = user_details.get(instructor)
		if not user or not user.enabled or not user.email:
			continue

		period_key = end.strftime("%Y-%m-%d")
		recipient_key = hashlib.sha256(instructor.encode()).hexdigest()[:12]
		file_prefix = f"{REPORT_FILE_PREFIX}{period_key}-{recipient_key}"
		if frappe.db.exists(
			"File",
			{
				"attached_to_doctype": "User",
				"attached_to_name": instructor,
				"file_name": ["like", f"{file_prefix}%"],
			},
		):
			continue

		report = _build_report(instructor, rows, user, brand_name, logo_url, period)
		pdf_html = frappe.render_template(
			"templates/print_formats/weekly_enrollment_report.html", report
		)
		from frappe.utils.pdf import get_pdf

		pdf_content = get_pdf(pdf_html)
		file_doc = save_file(
			f"{file_prefix}.pdf",
			pdf_content,
			"User",
			instructor,
			is_private=1,
		)

		token = _create_download_token(file_doc.name, instructor)
		download_link = (
			f"{frappe.utils.get_url()}/api/method/"
			"lms.lms.enrollment_digest.download_enrollment_report"
			f"?token={token}"
		)
		email_context = _build_email_context(
			report,
			download_link,
			DOWNLOAD_LINK_LIFETIME_DAYS,
		)
		try:
			frappe.sendmail(
				recipients=user.email,
				subject=_("📊 Your weekly LMS enrollment report"),
				template="lms_weekly_enrollment_digest",
				args=email_context,
				header=[_("Weekly Enrollment Report"), "blue"],
				retry=3,
				now=True,
			)
		except Exception:
			frappe.delete_doc(
				"File", file_doc.name, ignore_permissions=True, force=True
			)
			frappe.log_error(
				frappe.get_traceback(),
				f"LMS: Weekly enrollment digest email failed for {instructor}",
			)
			raise


def _collect_enrollments(start, end):
	course_enrollments = frappe.get_all(
		"LMS Enrollment",
		filters=[
			["creation", ">=", start],
			["creation", "<", end],
			["member_type", "=", "Student"],
		],
		fields=[
			"name",
			"course",
			"member",
			"payment",
			"enrollment_from_batch",
			"creation",
		],
	)
	batch_enrollments = frappe.get_all(
		"LMS Batch Enrollment",
		filters=[["creation", ">=", start], ["creation", "<", end]],
		fields=["name", "batch", "member", "payment", "creation"],
	)
	course_rows = [row for row in course_enrollments if not row.enrollment_from_batch]
	course_names = {row.course for row in course_rows}
	batch_names = {row.batch for row in batch_enrollments}

	courses_by_name = {
		row.name: row
		for row in frappe.get_all(
			"LMS Course",
			filters={"name": ["in", list(course_names)]},
			fields=["name", "title", "paid_course"],
		)
	} if course_names else {}
	batches_by_name = {
		row.name: row
		for row in frappe.get_all(
			"LMS Batch",
			filters={"name": ["in", list(batch_names)]},
			fields=["name", "title", "paid_batch"],
		)
	} if batch_names else {}
	payments_by_key = _get_confirmed_payments(
		course_names, batch_names, course_rows, batch_enrollments
	)
	member_names = {
		row.member
		for row in [*course_rows, *batch_enrollments]
		if row.member
	}
	user_details = _get_user_details(member_names)
	enrollments = []

	for row in course_rows:
		course = courses_by_name.get(row.course)
		if not course:
			continue
		payment = payments_by_key.get(("LMS Course", row.course, row.member))
		enrollments.append(
			_format_enrollment(
				"Course",
				row.name,
				row.course,
				course.title or row.course,
				row.member,
				row.creation,
				bool(course.paid_course),
				payment,
				user_details,
			)
		)

	for row in batch_enrollments:
		batch = batches_by_name.get(row.batch)
		if not batch:
			continue
		payment = payments_by_key.get(("LMS Batch", row.batch, row.member))
		enrollments.append(
			_format_enrollment(
				"Batch",
				row.name,
				row.batch,
				batch.title or row.batch,
				row.member,
				row.creation,
				bool(batch.paid_batch),
				payment,
				user_details,
			)
		)

	return enrollments


def _get_confirmed_payments(course_names, batch_names, course_rows, batch_rows):
	document_names = list(course_names | batch_names)
	if not document_names:
		return {}

	payments = frappe.get_all(
		"LMS Payment",
		filters={
			"payment_for_document_type": ["in", ["LMS Course", "LMS Batch"]],
			"payment_for_document": ["in", document_names],
			"payment_received": 1,
		},
		fields=[
			"name",
			"payment_for_document_type",
			"payment_for_document",
			"member",
			"amount",
			"currency",
			"payment_received",
		],
		order_by="creation desc",
	)
	payments_by_key = {}
	for payment in payments:
		key = (
			payment.payment_for_document_type,
			payment.payment_for_document,
			payment.member,
		)
		payments_by_key.setdefault(key, payment)

	payment_names = {
		row.payment for row in [*course_rows, *batch_rows] if row.payment
	}
	if payment_names:
		explicit_payments = frappe.get_all(
			"LMS Payment",
			filters={"name": ["in", list(payment_names)], "payment_received": 1},
			fields=[
				"name",
				"payment_for_document_type",
				"payment_for_document",
				"member",
				"amount",
				"currency",
				"payment_received",
			],
		)
		for payment in explicit_payments:
			key = (
				payment.payment_for_document_type,
				payment.payment_for_document,
				payment.member,
			)
			payments_by_key[key] = payment
	return payments_by_key


def _get_user_details(user_names):
	if not user_names:
		return {}
	return {
		row.name: row
		for row in frappe.get_all(
			"User",
			filters={"name": ["in", list(user_names)]},
			fields=["name", "full_name", "email", "enabled"],
		)
	}


def _format_enrollment(
	category, record_name, parent_name, title, member, creation, is_paid, payment, users
):
	user = users.get(member)
	confirmed_payment = payment if payment and payment.payment_received else None
	created_dt = get_datetime(creation)
	return {
		"category": category,
		"record_name": record_name,
		"parent_name": parent_name,
		"title": title,
		"student_name": (user.full_name if user else None) or member,
		"student_email": (user.email if user and user.email else member),
		"enrolled_at": format_datetime(creation),
		"enrolled_date": format_date(created_dt, "dd MMM yyyy"),
		"enrolled_time": created_dt.strftime("%I:%M %p"),
		"day_key": created_dt.strftime("%Y-%m-%d"),
		"day_name": created_dt.strftime("%A"),
		"created_at": created_dt,
		"is_paid": is_paid,
		"payment_received": bool(confirmed_payment),
		"amount": Decimal(str(confirmed_payment.amount or 0))
		if confirmed_payment
		else Decimal("0"),
		"currency": confirmed_payment.currency or "INR"
		if confirmed_payment
		else None,
	}


def _collect_recipients(enrollments):
	course_names = {row["parent_name"] for row in enrollments if row["category"] == "Course"}
	batch_names = {row["parent_name"] for row in enrollments if row["category"] == "Batch"}

	rows = []
	for doctype, names in (
		("LMS Course", course_names),
		("LMS Batch", batch_names),
	):
		if names:
			rows.extend(
				(doctype, row.parent, row.instructor)
				for row in frappe.get_all(
					"Course Instructor",
					filters={"parent": ["in", list(names)], "parenttype": doctype},
					fields=["parent", "instructor"],
				)
			)

	instructors_by_record = defaultdict(set)
	for doctype, parent, instructor in rows:
		instructors_by_record[(doctype, parent)].add(instructor)

	return {
		(doctype, parent): sorted(instructors)
		for (doctype, parent), instructors in instructors_by_record.items()
	}


def _build_daily_summary(enrollments, period):
	end_dt = get_datetime(period.get("end_dt") or now_datetime())
	end_date = end_dt.date()
	base_dates = [end_date - timedelta(days=offset) for offset in range(6, -1, -1)]

	enrollments_by_day = defaultdict(list)
	for row in enrollments:
		created_dt = get_datetime(row["created_at"])
		enrollments_by_day[created_dt.date()].append(row)

	all_dates = sorted(set(base_dates) | set(enrollments_by_day.keys()))
	daily_summary = []

	for day_date in all_dates:
		day_rows = sorted(
			enrollments_by_day.get(day_date, []),
			key=lambda r: (get_datetime(r["created_at"]), r["category"], r["title"].lower()),
		)
		c_count = sum(r["category"] == "Course" for r in day_rows)
		c_paid = sum(r["category"] == "Course" and r["is_paid"] for r in day_rows)
		c_free = c_count - c_paid

		b_count = sum(r["category"] == "Batch" for r in day_rows)
		b_paid = sum(r["category"] == "Batch" and r["is_paid"] for r in day_rows)
		b_free = b_count - b_paid

		day_payments = defaultdict(Decimal)
		for r in day_rows:
			if r["payment_received"]:
				day_payments[r["currency"]] += r["amount"]

		day_payment_list = [
			{"currency": curr, "amount": amt}
			for curr, amt in sorted(day_payments.items())
		]
		day_payment_text = (
			", ".join(f"{p['currency']} {p['amount']:,.2f}" for p in day_payment_list)
			if day_payment_list
			else "—"
		)

		daily_summary.append(
			{
				"date_key": day_date.strftime("%Y-%m-%d"),
				"date_label": format_date(day_date, "dd MMM yyyy"),
				"short_date": day_date.strftime("%d %b"),
				"day_name": day_date.strftime("%A"),
				"day_short": day_date.strftime("%a"),
				"course_count": c_count,
				"course_free_count": c_free,
				"course_paid_count": c_paid,
				"batch_count": b_count,
				"batch_free_count": b_free,
				"batch_paid_count": b_paid,
				"free_count": c_free + b_free,
				"paid_count": c_paid + b_paid,
				"total_count": c_count + b_count,
				"payment_totals": day_payment_list,
				"payment_totals_text": day_payment_text,
				"enrollments": day_rows,
			}
		)

	return daily_summary


def _build_item_summary(enrollments):
	items_grouped = defaultdict(list)
	for row in enrollments:
		items_grouped[
			(row["category"], row["parent_name"], row["title"], row["is_paid"])
		].append(row)

	item_summary = []
	for (category, parent_name, title, is_paid), item_rows in sorted(
		items_grouped.items(), key=lambda x: (x[0][0], x[0][2].lower())
	):
		item_payments = defaultdict(Decimal)
		for r in item_rows:
			if r["payment_received"]:
				item_payments[r["currency"]] += r["amount"]
		item_payment_text = (
			", ".join(
				f"{curr} {amt:,.2f}" for curr, amt in sorted(item_payments.items())
			)
			if item_payments
			else (_("Awaiting confirmation") if is_paid else _("Free"))
		)
		item_summary.append(
			{
				"category": category,
				"parent_name": parent_name,
				"title": title,
				"is_paid": is_paid,
				"enrollment_count": len(item_rows),
				"confirmed_count": sum(1 for r in item_rows if r["payment_received"]),
				"payment_totals_text": item_payment_text,
			}
		)
	return item_summary


def _build_report(instructor, enrollments, user, brand_name, logo_url, period):
	enrollments = sorted(
		enrollments,
		key=lambda row: (
			get_datetime(row["created_at"]),
			row["category"],
			row["title"].lower(),
		),
	)
	counts = {
		category: sum(row["category"] == category for row in enrollments)
		for category in ("Course", "Batch")
	}
	paid_counts = {
		category: sum(row["category"] == category and row["is_paid"] for row in enrollments)
		for category in ("Course", "Batch")
	}
	free_counts = {
		category: counts[category] - paid_counts[category]
		for category in ("Course", "Batch")
	}
	payment_totals = defaultdict(Decimal)
	for row in enrollments:
		if row["payment_received"]:
			payment_totals[row["currency"]] += row["amount"]

	payment_totals_list = [
		{"currency": currency, "amount": amount}
		for currency, amount in sorted(payment_totals.items())
	]
	payment_totals_text = (
		", ".join(
			f"{row['currency']} {row['amount']:,.2f}" for row in payment_totals_list
		)
		or _("No confirmed payments")
	)

	daily_summary = _build_daily_summary(enrollments, period)
	active_days = [day for day in daily_summary if day["total_count"] > 0]
	peak_day = (
		max(active_days, key=lambda d: (d["total_count"], d["date_key"]))
		if active_days
		else None
	)
	item_summary = _build_item_summary(enrollments)

	total_enrollments = counts["Course"] + counts["Batch"]
	total_free = free_counts["Course"] + free_counts["Batch"]
	total_paid = paid_counts["Course"] + paid_counts["Batch"]

	return {
		"instructor_name": user.full_name or user.name,
		"instructor_email": user.email or user.name,
		"brand_name": brand_name,
		"logo_url": logo_url,
		"period_start": period["start"],
		"period_end": period["end"],
		"period_start_date": period.get("start_date") or period["start"],
		"period_end_date": period.get("end_date") or period["end"],
		"generated_at": format_datetime(now_datetime()),
		"enrollments": enrollments,
		"counts": counts,
		"paid_counts": paid_counts,
		"free_counts": free_counts,
		"total_enrollments": total_enrollments,
		"total_free": total_free,
		"total_paid": total_paid,
		"payment_totals": payment_totals_list,
		"payment_totals_text": payment_totals_text,
		"daily_summary": daily_summary,
		"active_days": active_days,
		"active_days_count": len(active_days),
		"total_days_count": len(daily_summary),
		"peak_day": peak_day,
		"item_summary": item_summary,
	}


def _build_email_context(report, download_link, expiry_days):
	return {
		"instructor_name": report["instructor_name"],
		"brand_name": report["brand_name"],
		"period_start": report["period_start"],
		"period_end": report["period_end"],
		"period_start_date": report["period_start_date"],
		"period_end_date": report["period_end_date"],
		"total_enrollments": report["total_enrollments"],
		"total_free": report["total_free"],
		"total_paid": report["total_paid"],
		"course_count": report["counts"]["Course"],
		"course_free_count": report["free_counts"]["Course"],
		"course_paid_count": report["paid_counts"]["Course"],
		"batch_count": report["counts"]["Batch"],
		"batch_free_count": report["free_counts"]["Batch"],
		"batch_paid_count": report["paid_counts"]["Batch"],
		"payment_totals": report["payment_totals_text"],
		"daily_summary": report["daily_summary"],
		"active_days_count": report["active_days_count"],
		"total_days_count": report["total_days_count"],
		"peak_day": report["peak_day"],
		"download_link": download_link,
		"expiry_days": expiry_days,
	}


def _create_download_token(file_name, recipient):
	secret = frappe.conf.get("encryption_key")
	if not secret:
		frappe.throw(_("The site encryption key is required to create report links."))

	payload = {
		"file": file_name,
		"recipient": recipient,
		"expires": int(
			add_to_date(now_datetime(), days=DOWNLOAD_LINK_LIFETIME_DAYS).timestamp()
		),
	}
	encoded = base64.urlsafe_b64encode(
		json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
	).decode().rstrip("=")
	signature = hmac.new(
		secret.encode(), encoded.encode(), hashlib.sha256
	).hexdigest()
	return f"{encoded}.{signature}"


def _decode_download_token(token):
	try:
		encoded, supplied_signature = token.split(".", 1)
		secret = frappe.conf.get("encryption_key")
		if not secret:
			frappe.throw(_("Report downloads are temporarily unavailable."))
		expected_signature = hmac.new(
			secret.encode(), encoded.encode(), hashlib.sha256
		).hexdigest()
		if not hmac.compare_digest(supplied_signature, expected_signature):
			frappe.throw(_("This report download link is invalid."))
		padding = "=" * (-len(encoded) % 4)
		payload = json.loads(base64.urlsafe_b64decode(encoded + padding))
		if cint(payload["expires"]) <= int(now_datetime().timestamp()):
			frappe.throw(_("This report download link has expired."))
		return payload
	except (ValueError, KeyError, TypeError):
		frappe.throw(_("This report download link is invalid."), frappe.PermissionError)


@frappe.whitelist(allow_guest=True)
def download_enrollment_report(token):
	"""Download a report only through its signed, time-limited email link."""
	payload = _decode_download_token(token)
	file_doc = frappe.get_doc("File", payload["file"])
	if (
		not file_doc.is_private
		or file_doc.attached_to_doctype != "User"
		or file_doc.attached_to_name != payload["recipient"]
		or not file_doc.file_name.startswith(REPORT_FILE_PREFIX)
		or not file_doc.file_name.lower().endswith(".pdf")
	):
		frappe.throw(_("This report download link is invalid."), frappe.PermissionError)

	frappe.local.response.filename = file_doc.file_name
	frappe.local.response.filecontent = file_doc.get_content()
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "attachment"


def cleanup_expired_enrollment_reports():
	"""Delete private report files after the 30-day retention period."""
	expiry = add_to_date(now_datetime(), days=-REPORT_RETENTION_DAYS)
	expired_files = frappe.get_all(
		"File",
		filters=[
			["file_name", "like", f"{REPORT_FILE_PREFIX}%"],
			["is_private", "=", 1],
			["creation", "<", expiry],
		],
		pluck="name",
	)
	for file_name in expired_files:
		frappe.delete_doc("File", file_name, ignore_permissions=True, force=True)
