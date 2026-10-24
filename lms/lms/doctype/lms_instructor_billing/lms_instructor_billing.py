import frappe
from frappe import _
from frappe.model.document import Document

class LMSInstructorBilling(Document):
    pass

class LmsInstructorBilling(LMSInstructorBilling):
    pass

def send_instructor_commission_tier_change_email(
    instructor,
    tier_label,
    commission_rate,
    instructor_share=None,
    gross_threshold=None,
    effective_date=None,
):
    """Item 63: Notify instructor when their commission tier changes."""
    outgoing = frappe.get_cached_value(
        "Email Account", {"default_outgoing": 1, "enable_outgoing": 1}, "name"
    )
    if not (outgoing or frappe.conf.get("mail_login")):
        return

    inst_name = frappe.db.get_value("User", instructor, "full_name") or instructor
    from lms.lms.utils import get_frontend_url
    site_url = get_frontend_url()
    app_name = "Stridenex-LMS"
    dashboard_link = "/instructor/earnings"

    try:
        comm_flt = float(commission_rate)
        inst_share_val = (100.0 - comm_flt) if instructor_share is None else float(instructor_share)
    except Exception:
        inst_share_val = 80.0

    eff_date = effective_date or frappe.utils.format_date(frappe.utils.nowdate(), "medium")
    subject = _("🏆 Commission Tier Updated: {0} ({1}% Revenue Share)").format(tier_label, inst_share_val)

    args = {
        "instructor_name": inst_name,
        "tier_label": tier_label,
        "commission_rate": commission_rate,
        "instructor_share": inst_share_val,
        "gross_threshold": f"{gross_threshold:,.2f}" if gross_threshold and isinstance(gross_threshold, (int, float)) else (gross_threshold or "0.00"),
        "currency": "INR",
        "effective_date": eff_date,
        "dashboard_link": dashboard_link,
        "site_url": site_url,
        "app_name": app_name,
    }

    # 1. In-App System Notification
    from frappe.desk.doctype.notification_log.notification_log import make_notification_logs
    tier_notif = frappe._dict(
        {
            "subject": subject,
            "email_content": _("Congratulations! Your commission tier has been updated to {0} with an instructor revenue share of {1}%.").format(
                tier_label, inst_share_val
            ),
            "document_type": "User",
            "document_name": instructor,
            "from_user": frappe.session.user if frappe.session.user != "Guest" else "Administrator",
            "type": "Alert",
            "link": dashboard_link,
        }
    )
    try:
        make_notification_logs(tier_notif, [instructor])
    except Exception:
        frappe.log_error(frappe.get_traceback(), "LMS: Instructor tier change in-app alert failed")

    # 2. Email Notification
    try:
        frappe.sendmail(
            recipients=instructor,
            subject=subject,
            template="instructor_commission_tier_changed",
            args=args,
            header=[subject, "purple"],
            retry=3,
            now=True,
        )
    except Exception:
        frappe.log_error(frappe.get_traceback(), "LMS: Instructor commission tier change email failed")
