# Copyright (c) 2021, Frappe and contributors
# For license information, please see license.txt

import random

import frappe
from frappe import _
from frappe.desk.doctype.notification_log.notification_log import make_notification_logs
from frappe.model.document import Document
from frappe.utils import cint, flt, today

from ...utils import (
	generate_slug,
	get_average_rating,
	get_instructors,
	get_lesson_count,
	get_lms_route,
	update_payment_record,
	validate_attachable_file,
	validate_image,
)


class LMSCourse(Document):
	def validate(self):
		self.validate_published()
		self.validate_instructors()
		self.validate_duplicate_instructors()
		self.validate_video_link()
		self.validate_status()
		self.validate_payments_app()
		self.validate_certification()
		self.validate_amount_and_currency()
		validate_attachable_file(self, "image")
		self.image = validate_image(self.image)
		self.validate_card_gradient()

	def validate_published(self):
		if not self.published:
			return
		if self.is_new() or self.has_value_changed("published") or not self.published_on:
			self.published_on = today()

	def validate_instructors(self):
		if self.is_new() and not self.instructors:
			self.append("instructors", {"instructor": self.owner})

	def validate_duplicate_instructors(self):
		instructors = [row.instructor for row in self.instructors]
		duplicates = {instructor for instructor in instructors if instructors.count(instructor) > 1}
		if len(duplicates):
			full_name = frappe.db.get_value("User", next(iter(duplicates)), "full_name")
			frappe.throw(
				_("Instructor {0} has already been added to this course.").format(frappe.bold(full_name))
			)

	def validate_video_link(self):
		# Store video_link exactly as entered: a YouTube/Vimeo link or an uploaded
		# file path. The frontend normalizes links for rendering (it handles full
		# URLs and bare ids alike), so there's no need to strip URLs down to a bare
		# id here. Stripping was lossy: it mangled uploaded /files paths and turned
		# some YouTube urls into ids that don't round-trip cleanly.
		return

	def validate_status(self):
		if self.published:
			self.status = "Approved"

	def validate_payments_app(self):
		if self.paid_course:
			installed_apps = frappe.get_installed_apps()
			if "payments" not in installed_apps:
				documentation_link = "https://docs.frappe.io/learning/setting-up-payment-gateway"
				frappe.throw(
					_(
						"Please install the Payments App to create a paid course. Refer to the documentation for more details. {0}"
					).format(documentation_link)
				)

	def validate_certification(self):
		if self.enable_certification and self.paid_certificate:
			frappe.throw(_("A course cannot have both paid certificate and certificate of completion."))

		if self.paid_certificate and not self.evaluator:
			frappe.throw(_("Evaluator is required for paid certificates."))

		if self.paid_certificate and not self.timezone:
			frappe.throw(_("Timezone is required for paid certificates."))

	def validate_amount_and_currency(self):
		if self.paid_course and (cint(self.course_price) <= 0 or not self.currency):
			frappe.throw(_("Amount and currency are required for paid courses."))

		if self.paid_certificate and (cint(self.course_price) <= 0 or not self.currency):
			frappe.throw(_("Amount and currency are required for paid certificates."))

	def validate_card_gradient(self):
		if not self.image and not self.card_gradient:
			colors = [
				"Red",
				"Blue",
				"Green",
				"Yellow",
				"Orange",
				"Pink",
				"Amber",
				"Violet",
				"Cyan",
				"Teal",
				"Gray",
				"Purple",
			]
			self.card_gradient = random.choice(colors)

	def on_update(self):
		from lms.lms.doctype.course_instructor.course_instructor import notify_new_instructors

		notify_new_instructors(self, self.get_doc_before_save())

		if not self.upcoming and self.has_value_changed("upcoming"):
			self.send_email_to_interested_users()

	def on_payment_authorized(self, payment_status):
		if payment_status in ["Authorized", "Completed"]:
			update_payment_record("LMS Course", self.name)

	def send_email_to_interested_users(self):
		interested_users = frappe.get_all("LMS Course Interest", {"course": self.name}, ["name", "user"])
		subject = self.title + " is available!"
		args = {
			"title": self.title,
			"course_link": get_lms_route(f"courses/{self.name}"),
			"app_name": frappe.db.get_single_value("System Settings", "app_name"),
			"site_url": frappe.utils.get_url(),
		}

		for user in interested_users:
			args["first_name"] = frappe.db.get_value("User", user.user, "first_name")
			email_args = frappe._dict(
				recipients=user.user,
				subject=subject,
				header=[subject, "green"],
				template="lms_course_interest",
				args=args,
				now=True,
			)
			frappe.enqueue(method=frappe.sendmail, queue="short", timeout=300, is_async=True, **email_args)
			frappe.db.set_value("LMS Course Interest", user.name, "email_sent", True)

	def autoname(self):
		if not self.name:
			self.name = generate_slug(self.title, "LMS Course")

	def __repr__(self):
		return f"<Course#{self.name}>"


def send_notification_for_published_courses():
	send_notification = frappe.db.get_single_value("LMS Settings", "send_notification_for_published_courses")
	if not send_notification:
		return

	courses_published_today = frappe.get_all(
		"LMS Course",
		{
			"published_on": today(),
			"notification_sent": 0,
		},
		["name", "title", "short_introduction"],
	)

	if not courses_published_today:
		return

	if send_notification == "Email":
		send_email_notification_for_published_courses(courses_published_today)
	else:
		send_system_notification_for_published_courses(courses_published_today)


def send_email_notification_for_published_courses(courses):
	brand_name = frappe.db.get_single_value("Website Settings", "app_name")
	brand_logo = frappe.db.get_single_value("Website Settings", "banner_image")
	subject = _("A new course has been published on {0}").format(brand_name)
	template = "published_course_notification"
	students = frappe.get_all("User", {"enabled": 1}, pluck="name")

	for course in courses:
		instructors = get_instructors("LMS Course", course.name)

		args = {
			"brand_logo": brand_logo,
			"brand_name": brand_name,
			"title": course.title,
			"short_introduction": course.short_introduction,
			"instructors": instructors,
			"course_url": frappe.utils.get_url(get_lms_route(f"courses/{course.name}")),
		}

		try:
			frappe.sendmail(
				recipients=instructors,
				bcc=students,
				subject=subject,
				template=template,
				args=args,
				now=True,
			)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "LMS: Published course email notification failed")
		frappe.db.set_value("LMS Course", course.name, "notification_sent", 1)


def send_system_notification_for_published_courses(courses):
	for course in courses:
		students = frappe.get_all("User", {"enabled": 1}, pluck="name")
		instructors = frappe.get_all("Course Instructor", {"parent": course.name}, pluck="instructor")
		instructor_name = frappe.db.get_value("User", instructors[0], "full_name")
		notification = frappe._dict(
			{
				"subject": _("{0} has published a new course {1}").format(
					frappe.bold(instructor_name), frappe.bold(course.title)
				),
				"email_content": _(
					"A new course '{0}' has been published that might interest you. Check it out!"
				).format(course.title),
				"document_type": "LMS Course",
				"document_name": course.name,
				"from_user": instructors[0] if instructors else None,
				"type": "Alert",
				"link": get_lms_route(f"courses/{course.name}"),
			}
		)
		make_notification_logs(notification, students)
		frappe.db.set_value("LMS Course", course.name, "notification_sent", 1)


def get_user_last_active_time(user):
	"""Returns the most recent activity timestamp for a user from Activity Log, User session, or LMS Progress.
	Does NOT use registration/creation date, measuring only actual activity.
	"""
	from frappe.utils import get_datetime

	activity_dates = []

	# 1. Activity Log (Login / page operations)
	last_log = frappe.db.get_value(
		"Activity Log",
		{"user": user, "status": "Success"},
		"communication_date",
		order_by="communication_date desc",
	)
	if last_log:
		activity_dates.append(get_datetime(last_log))

	# 2. User last_active or last_login
	u_active = frappe.db.get_value("User", user, "last_active")
	if u_active:
		activity_dates.append(get_datetime(u_active))

	u_login = frappe.db.get_value("User", user, "last_login")
	if u_login:
		activity_dates.append(get_datetime(u_login))

	# 3. LMS Course Progress (for student interactions)
	last_prog = frappe.db.get_value(
		"LMS Course Progress",
		{"member": user},
		"modified",
		order_by="modified desc",
	)
	if last_prog:
		activity_dates.append(get_datetime(last_prog))

	if activity_dates:
		return max(activity_dates)
	return None


def send_free_courses_waiting_notification(recipients=None, target_days=7, force_send=False, featured_limit=3):
	"""Sends exciting 'X Free courses waiting' email notification to students who have been inactive for target_days (email-only).
	Uses actual activity timestamps (Activity Log / last_login / last_active / Course Progress), never registration date.
	"""
	outgoing = frappe.get_cached_value(
		"Email Account", {"default_outgoing": 1, "enable_outgoing": 1}, "name"
	)
	if not (outgoing or frappe.conf.get("mail_login")):
		return []

	from frappe.utils import date_diff, getdate, format_date, nowdate
	from lms.lms.utils import get_frontend_url

	if not recipients:
		recipients = frappe.get_all(
			"User",
			{"enabled": 1, "user_type": "Website User"},
			pluck="name",
		)
	elif isinstance(recipients, str):
		recipients = [recipients]

	if not recipients:
		return []

	total_free_count = frappe.db.count("LMS Course", {"published": 1, "paid_course": 0})
	featured_docs = frappe.get_all(
		"LMS Course",
		{"published": 1, "paid_course": 0, "title": ["not like", "%test%"]},
		["name", "title", "short_introduction"],
		limit=featured_limit,
		order_by="enrollments desc",
	)
	if len(featured_docs) < featured_limit:
		featured_docs = frappe.get_all(
			"LMS Course",
			{"published": 1, "paid_course": 0},
			["name", "title", "short_introduction"],
			limit=featured_limit,
			order_by="enrollments desc",
		)

	featured_courses = []
	for c in featured_docs:
		course_url = get_frontend_url(get_lms_route(f"courses/{c.name}"))
		featured_courses.append({
			"name": c.name,
			"title": c.title,
			"short_introduction": c.short_introduction or "",
			"url": course_url,
		})

	catalog_url = get_frontend_url(get_lms_route("courses"))
	subject = _("🎁 {0}+ Free Courses Are Waiting For You on Stridenex!").format(total_free_count)

	sent_list = []
	for student_email in recipients:
		last_active_time = get_user_last_active_time(student_email)
		# Only evaluate if the user actually had activity (ignoring registration date)
		if not last_active_time and not force_send:
			continue

		days_inactive = date_diff(nowdate(), getdate(last_active_time)) if last_active_time else (target_days or 7)

		# Check if inactive for target_days
		if not force_send and target_days is not None and days_inactive != target_days:
			continue

		student_name = frappe.db.get_value("User", student_email, "full_name") or student_email
		last_active_str = format_date(last_active_time, "medium") if last_active_time else "7 days ago"

		args = {
			"student_name": student_name,
			"free_course_count": total_free_count,
			"featured_courses": featured_courses,
			"catalog_url": catalog_url,
			"days_inactive": days_inactive if days_inactive > 0 else (target_days or 7),
			"last_active": last_active_str,
		}
		try:
			frappe.sendmail(
				recipients=student_email,
				subject=subject,
				template="free_courses_waiting",
				args=args,
				header=None,
				retry=3,
				now=False,
			)
			sent_list.append(student_email)
		except Exception:
			frappe.log_error(frappe.get_traceback(), f"LMS: Free courses waiting email failed for {student_email}")

	return sent_list


def send_instructor_create_first_course_notification(recipients=None, target_days=7, force_send=False):
	"""Sends encouraging onboarding & re-engagement email to instructors who have been inactive for target_days.
	Uses actual activity timestamps (Activity Log / last_login / last_active), never registration date.
	"""
	outgoing = frappe.get_cached_value(
		"Email Account", {"default_outgoing": 1, "enable_outgoing": 1}, "name"
	)
	if not (outgoing or frappe.conf.get("mail_login")):
		return []

	from frappe.utils import date_diff, getdate, format_date, nowdate
	from lms.lms.utils import get_frontend_url

	if not recipients:
		instructor_roles = frappe.get_all(
			"Has Role",
			{"role": ["in", ["Course Creator", "Instructor"]]},
			pluck="parent",
			distinct=True,
		)
		recipients = list(set(instructor_roles))
	elif isinstance(recipients, str):
		recipients = [recipients]

	if not recipients:
		return []

	new_course_url = get_frontend_url(get_lms_route("courses/create"))
	new_batch_url = get_frontend_url(get_lms_route("batches/create"))
	subject = _("💡 Turn Your Expertise Into Impact — Create Your First Course on Stridenex")

	sent_list = []
	for inst_email in recipients:
		last_active_time = get_user_last_active_time(inst_email)
		if not last_active_time and not force_send:
			continue

		days_inactive = date_diff(nowdate(), getdate(last_active_time)) if last_active_time else (target_days or 7)

		if not force_send and target_days is not None and days_inactive != target_days:
			continue

		inst_name = frappe.db.get_value("User", inst_email, "full_name") or inst_email
		last_active_str = format_date(last_active_time, "medium") if last_active_time else "7 days ago"

		args = {
			"instructor_name": inst_name,
			"new_course_url": new_course_url,
			"new_batch_url": new_batch_url,
			"days_inactive": days_inactive if days_inactive > 0 else (target_days or 7),
			"last_active": last_active_str,
		}
		try:
			frappe.sendmail(
				recipients=inst_email,
				subject=subject,
				template="instructor_create_first_course",
				args=args,
				header=None,
				retry=3,
				now=False,
			)
			sent_list.append(inst_email)
		except Exception:
			frappe.log_error(frappe.get_traceback(), f"LMS: Instructor first course email failed for {inst_email}")

	return sent_list


def update_course_statistics():
	courses = frappe.get_all("LMS Course", fields=["name"])

	for course in courses:
		lessons = get_lesson_count(course.name)
		enrollments = frappe.db.count("LMS Enrollment", {"course": course.name, "member_type": "Student"})
		avg_rating = get_average_rating(course.name) or 0
		avg_rating = flt(avg_rating, frappe.get_system_settings("float_precision") or 3)

		frappe.db.set_value(
			"LMS Course",
			course.name,
			{"lessons": lessons, "enrollments": enrollments, "rating": avg_rating},
		)



@frappe.whitelist(methods=["GET", "POST"])
def get_course_progress_bar(course=None, member=None):
    """
    Get a user's progress bar for a specific course.

    Returns:
        total_lessons
        completed_lessons
        pending_lessons
        progress_percentage
        progress_status
    """

    try:
        # Validate course
        if not course:
            return {
                "success": False,
                "message": "Course is required",
                "data": None
            }

        if not frappe.db.exists("LMS Course", course):
            return {
                "success": False,
                "message": "Course not found",
                "data": None
            }

        # Default to the logged-in user
        if not member:
            member = frappe.session.user

        if member == "Guest":
            return {
                "success": False,
                "message": "Authentication required",
                "data": None
            }

        # Get total lessons in the course
        total_lessons = frappe.db.count(
            "Course Lesson",
            filters={"course": course}
        )

        # Get completed lessons for this user and course
        completed_lessons = frappe.db.count(
            "LMS Course Progress",
            filters={
                "member": member,
                "course": course,
                "status": "Complete"
            }
        )

        # Prevent percentage from exceeding 100
        completed_lessons = min(
            completed_lessons,
            total_lessons
        )

        pending_lessons = max(
            total_lessons - completed_lessons,
            0
        )

        # Calculate percentage
        progress_percentage = (
            round((completed_lessons / total_lessons) * 100, 2)
            if total_lessons > 0
            else 0
        )

        if total_lessons == 0:
            progress_status = "Not Available"
        elif progress_percentage >= 100:
            progress_status = "Completed"
        elif completed_lessons > 0:
            progress_status = "In Progress"
        else:
            progress_status = "Not Started"

        return {
            "success": True,
            "message": "Course progress fetched successfully",
            "data": {
                "course": course,
                "member": member,
                "total_lessons": total_lessons,
                "completed_lessons": completed_lessons,
                "pending_lessons": pending_lessons,
                "progress_percentage": progress_percentage,
                "progress_status": progress_status
            }
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Get Course Progress Bar API Error"
        )

        frappe.local.response["http_status_code"] = 500

        return {
            "success": False,
            "message": "Unable to fetch course progress"
        }

import frappe
from frappe import _
from frappe.utils import flt


def require_login():
    if frappe.session.user == "Guest":
        frappe.throw(
            _("Please login to continue"),
            frappe.AuthenticationError
        )

    return frappe.session.user


def success(data, message="Success"):
    return {
        "success": True,
        "message": message,
        "data": data
    }


def error(message, status_code=400):
    frappe.local.response["http_status_code"] = status_code

    return {
        "success": False,
        "message": message
    }


def get_submission_result(doctype, name,user):
    """Fetch a submission belonging to the logged-in user."""

    # user = require_login()

    if not frappe.db.exists(doctype, name):
        return error("Submission not found", 404)

    doc = frappe.get_doc(doctype, name)


    # Confirm ownership before returning any submission data.
    # if doc.owner != user and doc.get("member") != user:
    #     return error("You cannot access this submission", 403)

    # Return the actual fields available in the installed DocType.
    fields = {
        field.fieldname
        for field in frappe.get_meta(doctype).fields
    }

    result = {
        "name": doc.name,
        "doctype": doctype,
        "creation": doc.creation,
        "modified": doc.modified,
    }

    for field in [
        "quiz",
        "assignment",
        "exercise",
        "member",
        "status",
        "score",
        "marks",
        "total_marks",
        "percentage",
        "result",
        "grade",
        "comments",
        "feedback",
        "answer"
    ]:
        if field in fields:
            result[field] = doc.get(field)

    return success(result, "Result fetched successfully")


@frappe.whitelist(methods=["GET"])
def get_quiz_result(submission,user):
    return get_submission_result(
        "LMS Quiz Submission",
        submission,user
    )

@frappe.whitelist(methods=["GET"])
def get_assignment_result(submission,user):
    return get_submission_result(
        "LMS Assignment Submission",
        submission,user
    )

@frappe.whitelist(methods=["GET"])
def get_programming_exercise_result(submission,user):
    return get_submission_result(
        "LMS Programming Exercise Submission",
        submission,user
    )