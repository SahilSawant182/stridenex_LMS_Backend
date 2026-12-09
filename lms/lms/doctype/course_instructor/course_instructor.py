# Copyright (c) 2022, Frappe and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.desk.doctype.notification_log.notification_log import make_notification_logs
from frappe.model.document import Document

from lms.lms.utils import get_frontend_url, get_lms_route


class CourseInstructor(Document):
	def after_insert(self):
		notify_instructor_assigned(
			instructor=self.instructor,
			parenttype=self.parenttype,
			parent=self.parent,
			assigned_by=getattr(self, "owner", None) or frappe.session.user,
		)


def notify_new_instructors(doc, previous_doc=None):
	"""Notify instructors added through a course or batch child table."""
	previous_instructors = {
		row.name: row.instructor
		for row in (previous_doc.get("instructors") or [])
	} if previous_doc else {}

	for row in doc.get("instructors") or []:
		if previous_instructors.get(row.name) == row.instructor:
			continue
		notify_instructor_assigned(
			instructor=row.instructor,
			parenttype=doc.doctype,
			parent=doc.name,
			assigned_by=frappe.session.user,
		)


def notify_instructor_assigned(instructor, parenttype, parent, assigned_by=None):
	"""Item 66: Alert instructor immediately via In-App System and Email when added to a course or batch."""
	if not instructor or not parent:
		return

	# Don't notify if user is assigning themselves
	assigner = assigned_by or frappe.session.user or "Administrator"
	if instructor == assigner:
		return
	assigner_name = frappe.db.get_value("User", assigner, "full_name") or assigner or "Administrator"
	inst_name = frappe.db.get_value("User", instructor, "full_name") or instructor

	assignment_type = "Course" if parenttype == "LMS Course" or not parenttype else "Batch"

	start_date_str = None
	if assignment_type == "Course":
		title = frappe.db.get_value("LMS Course", parent, "title") or parent
		dashboard_route = get_lms_route(f"courses/{parent}")
	else:
		batch_data = frappe.db.get_value("LMS Batch", parent, ["title", "start_date"], as_dict=True)
		title = batch_data.title if batch_data else parent
		start_date_str = frappe.utils.format_date(batch_data.start_date, "medium") if batch_data and batch_data.start_date else None
		dashboard_route = get_lms_route(f"batches/{parent}")

	site_url = get_frontend_url()
	app_name = "Stridenex-LMS"
	dashboard_url = get_frontend_url(dashboard_route)

	subject = _("🎯 You've been assigned as Instructor for {0}: {1}").format(assignment_type, title)

	# 1. In-App System Notification
	in_app_content = _("You have been assigned as an instructor for {0} '{1}' by {2}.").format(
		assignment_type, title, assigner_name
	)
	notification = frappe._dict(
		{
			"subject": subject,
			"email_content": in_app_content,
			"document_type": parenttype or "LMS Course",
			"document_name": parent,
			"from_user": assigner,
			"type": "Alert",
			"link": dashboard_route,
		}
	)
	try:
		make_notification_logs(notification, [instructor])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "LMS: Instructor assignment in-app alert failed")

	# 2. Email Notification
	outgoing = frappe.get_cached_value(
		"Email Account", {"default_outgoing": 1, "enable_outgoing": 1}, "name"
	)
	if not (outgoing or frappe.conf.get("mail_login")):
		return

	args = {
		"instructor_name": inst_name,
		"assigned_by": assigner_name,
		"assignment_type": assignment_type,
		"title": title,
		"assigned_date": frappe.utils.format_date(frappe.utils.nowdate(), "medium"),
		"start_date": start_date_str,
		"dashboard_url": dashboard_url,
		"workspace_action": _("Open Course Workspace") if assignment_type == "Course" else _("Open Batch Workspace"),
		"site_url": site_url,
		"app_name": app_name,
	}

	try:
		frappe.sendmail(
			recipients=instructor,
			subject=subject,
			template="instructor_assignment_notification",
			args=args,
			header=[subject, "dark"],
			retry=3,
			now=True,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "LMS: Instructor assignment email alert failed")
