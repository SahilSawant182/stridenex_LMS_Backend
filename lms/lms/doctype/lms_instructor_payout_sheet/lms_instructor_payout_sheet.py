import frappe
from frappe import _
from frappe.model.document import Document

class LMSInstructorPayoutSheet(Document):
    def validate(self):
        self.title = f"Instructor Payout: {self.start_date} to {self.end_date} ({self.billing_cycle})"
        if self.docstatus == 0 and self.start_date and self.end_date and not self.get("instructor_rows"):
            self._populate_instructor_rows()

    def _populate_instructor_rows(self):
        from lms.lms.stride_lms import _get_billing_settings, _calculate_instructor_financials

        settings = _get_billing_settings()
        role_users = frappe.db.sql(
            """SELECT DISTINCT u.name FROM `tabUser` u
               JOIN `tabHas Role` hr ON hr.parent = u.name
               WHERE hr.role IN ('Instructor', 'Course Creator', 'Moderator')
                 AND u.enabled = 1 AND u.name NOT IN ('Administrator','Guest')""",
            as_dict=True,
        )
        instructor_emails = [u.name for u in role_users]
        content_owners = frappe.db.sql(
            """SELECT DISTINCT owner FROM `tabLMS Course` WHERE owner NOT IN ('Administrator','Guest')
               UNION
               SELECT DISTINCT owner FROM `tabLMS Batch` WHERE owner NOT IN ('Administrator','Guest')""",
            as_dict=True,
        )
        for r in content_owners:
            if r.owner and r.owner not in instructor_emails:
                instructor_emails.append(r.owner)

        for email in instructor_emails:
            if not frappe.db.exists("User", email):
                continue
            data = _calculate_instructor_financials(email, self.start_date, self.end_date, settings)
            if data is None or data.get("gross_sales", 0) <= 0:
                continue
            self.append("instructor_rows", {
                "released": 0,
                "instructor": data["instructor"],
                "instructor_name": data["instructor_name"],
                "total_sales": data["total_sales"],
                "gross_sales": data["gross_sales"],
                "platform_commission_rate": data["platform_commission_rate"],
                "platform_commission": data["platform_commission"],
                "gst_on_commission": data["gst_on_commission"],
                "refunds": data["refunds"],
                "net_earnings": data["net_earnings"],
                "tds_rate": data["tds_rate"],
                "tds_amount": data["tds_amount"],
                "net_payout": data["net_payout"],
                "status": "Draft",
            })

    def on_submit(self):
        from lms.lms.stride_lms import approve_instructor_payout
        try:
            approve_instructor_payout(self.name)
        except Exception as e:
            frappe.log_error(f'approve_instructor_payout failed on submit of {self.name}: {str(e)}', 'LMS Payout Submit')
        self.notify_instructors_of_payout()

    def notify_instructors_of_payout(self):
        """Item 62: Send email to each instructor when payout sheet is generated/released."""
        outgoing = frappe.get_cached_value(
            "Email Account", {"default_outgoing": 1, "enable_outgoing": 1}, "name"
        )
        if not (outgoing or frappe.conf.get("mail_login")):
            return

        from lms.lms.utils import get_frontend_url
        site_url = get_frontend_url()
        app_name = "Stridenex-LMS"
        payout_link = "/instructor/payouts"
        start_date = getattr(self, "start_date", None) or frappe.utils.nowdate()
        end_date = getattr(self, "end_date", None) or frappe.utils.nowdate()
        period_str = f"{frappe.utils.format_date(start_date, 'medium')} - {frappe.utils.format_date(end_date, 'medium')}"

        rows = getattr(self, "instructor_rows", None) or frappe.get_all(
            "LMS Instructor Payout Sheet Row",
            {"parent": self.name},
            ["instructor", "instructor_name", "total_sales", "gross_sales", "platform_commission", "net_payout", "tds_amount", "status"]
        )

        for row in rows:
            instructor_email = getattr(row, "instructor", None) or (row.get("instructor") if isinstance(row, dict) else None)
            if not instructor_email:
                continue

            inst_name = (
                getattr(row, "instructor_name", None)
                or (row.get("instructor_name") if isinstance(row, dict) else None)
                or frappe.db.get_value("User", instructor_email, "full_name")
                or instructor_email
            )
            total_sales = getattr(row, "total_sales", 0) or (row.get("total_sales", 0) if isinstance(row, dict) else 0)
            gross_sales = getattr(row, "gross_sales", 0.0) or (row.get("gross_sales", 0.0) if isinstance(row, dict) else 0.0)
            platform_comm = getattr(row, "platform_commission", 0.0) or (row.get("platform_commission", 0.0) if isinstance(row, dict) else 0.0)
            net_payout = getattr(row, "net_payout", 0.0) or (row.get("net_payout", 0.0) if isinstance(row, dict) else 0.0)
            tds_amount = getattr(row, "tds_amount", 0.0) or (row.get("tds_amount", 0.0) if isinstance(row, dict) else 0.0)
            payout_status = getattr(row, "status", None) or (row.get("status") if isinstance(row, dict) else None) or getattr(self, "status", "Generated")

            subject = _("💰 Payout Generated: {0} ({1})").format(period_str, getattr(self, "billing_cycle", "Monthly"))
            args = {
                "instructor_name": inst_name,
                "payout_title": getattr(self, "name", "Payout Statement") or getattr(self, "title", "Payout Statement"),
                "billing_period": period_str,
                "billing_cycle": getattr(self, "billing_cycle", "Monthly"),
                "total_sales": total_sales,
                "gross_sales": f"{gross_sales:,.2f}" if isinstance(gross_sales, (int, float)) else str(gross_sales),
                "platform_commission": f"{platform_comm:,.2f}" if isinstance(platform_comm, (int, float)) else str(platform_comm),
                "net_payout": f"{net_payout:,.2f}" if isinstance(net_payout, (int, float)) else str(net_payout),
                "tds_amount": f"{tds_amount:,.2f}" if isinstance(tds_amount, (int, float)) else str(tds_amount),
                "currency": "INR",
                "payout_status": payout_status,
                "payout_link": payout_link,
                "site_url": site_url,
                "app_name": app_name,
            }

            # 1. In-App System Notification
            from frappe.desk.doctype.notification_log.notification_log import make_notification_logs
            payout_notif = frappe._dict(
                {
                    "subject": subject,
                    "email_content": _("Your payout statement for period {0} has been generated. Net payout: INR {1}").format(
                        period_str, f"{net_payout:,.2f}" if isinstance(net_payout, (int, float)) else str(net_payout)
                    ),
                    "document_type": "LMS Instructor Payout Sheet",
                    "document_name": getattr(self, "name", "Payout Statement"),
                    "from_user": frappe.session.user if frappe.session.user != "Guest" else "Administrator",
                    "type": "Alert",
                    "link": payout_link,
                }
            )
            try:
                make_notification_logs(payout_notif, [instructor_email])
            except Exception:
                frappe.log_error(frappe.get_traceback(), "LMS: Instructor payout in-app alert failed")

            # 2. Email Notification
            try:
                frappe.sendmail(
                    recipients=instructor_email,
                    subject=subject,
                    template="instructor_payout_generated",
                    args=args,
                    header=[subject, "teal"],
                    retry=3,
                    now=True,
                )
            except Exception:
                frappe.log_error(frappe.get_traceback(), "LMS: Instructor payout generated email failed")

class LmsInstructorPayoutSheet(LMSInstructorPayoutSheet):
    pass
