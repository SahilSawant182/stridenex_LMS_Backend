# Copyright (c) 2026, Frappe and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class VideoWatchProgress(Document):
	pass


import frappe
from frappe.utils import now

@frappe.whitelist(methods=["POST"])
def update_video_progress(
    lesson,
    course,
    video_duration,
    watched_duration,
    last_position
):
    try:
        student = frappe.session.user

        if student == "Guest":
            frappe.throw("Please login first")

        video_duration = float(video_duration)
        watched_duration = float(watched_duration)
        last_position = float(last_position)

        if video_duration <= 0:
            frappe.throw("Invalid video duration")

        if min(watched_duration, last_position) < 0:
            frappe.throw("Invalid video progress")

        # Validate lesson belongs to course
        if not frappe.db.exists(
            "Course Lesson",
            {"name": lesson, "course": course}
        ):
            frappe.throw("Invalid lesson")

        watched_duration = min(watched_duration, video_duration)
        last_position = min(last_position, video_duration)

        progress = frappe.db.get_value(
            "Video Watch Progress",
            {
                "student": student,
                "lesson": lesson
            },
            "name"
        )

        if progress:
            doc = frappe.get_doc(
                "Video Watch Progress", progress
            )

            # Keep maximum progress to avoid losing progress
            doc.watched_duration = max(
                doc.watched_duration or 0,
                watched_duration
            )

            doc.video_duration = video_duration
            doc.last_position = last_position

        else:
            doc = frappe.get_doc({
                "doctype": "Video Watch Progress",
                "student": student,
                "course": course,
                "lesson": lesson,
                "video_duration": video_duration,
                "watched_duration": watched_duration,
                "last_position": last_position
            })

        doc.watched_percentage = min(
            100,
            (doc.watched_duration / video_duration) * 100
        )

        doc.is_completed = (
            doc.watched_percentage >= 90
        )

        doc.last_watched = now()

        doc.save(ignore_permissions=True)

        frappe.db.commit()

        return {
            "status": "success",
            "watched_duration": doc.watched_duration,
            "video_duration": doc.video_duration,
            "watched_percentage": doc.watched_percentage,
            "is_completed": doc.is_completed,
            "last_position": doc.last_position
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Video Watch Progress Error"
        )
        frappe.throw("Unable to update video progress")

@frappe.whitelist()
def get_course_video_progress(course):

    student = frappe.session.user

    if student == "Guest":
        frappe.throw("Please login first")

    progress = frappe.get_all(
        "Video Watch Progress",
        filters={
            "student": student,
            "course": course
        },
        fields=[
            "lesson",
            "video_duration",
            "watched_duration",
            "watched_percentage",
            "last_position",
            "is_completed",
            "last_watched"
        ],
        order_by="modified desc"
    )

    total_videos = len(progress)

    completed_videos = sum(
        1 for p in progress if p.is_completed
    )

    return {
        "course": course,
        "total_videos": total_videos,
        "completed_videos": completed_videos,
        "videos": progress
    }