# Copyright (c) 2026, Frappe and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class DefaultCertificate(Document):
	pass


import frappe
from frappe import _


@frappe.whitelist()
def create_default_certificate(instructor, certificate):
    """
    Create or replace instructor's default certificate.
    Only one default certificate is allowed per instructor.
    """

    try:
        # Validate instructor
        if not instructor:
            frappe.throw(_("Instructor is required."))

        if not frappe.db.exists("User", instructor):
            frappe.throw(_("Instructor does not exist."))

        # Validate certificate template
        if not certificate:
            frappe.throw(_("Certificate template is required."))

        if not frappe.db.exists("Print Format", certificate):
            frappe.throw(_("Certificate template does not exist."))

        print_format = frappe.get_doc("Print Format", certificate)

        if print_format.doc_type != "LMS Certificate":
            frappe.throw(_("Please select a valid LMS Certificate Print Format."))

        if print_format.disabled:
            frappe.throw(_("This certificate template is disabled."))

        # Find existing certificate for instructor
        existing_records = frappe.get_all(
            "Default Certificate",
            filters={
                "instructor": instructor
            },
            pluck="name"
        )

        # Delete existing records
        for record_name in existing_records:
            existing_doc = frappe.get_doc(
                "Default Certificate",
                record_name
            )

            # Cancel first if submitted
            if existing_doc.docstatus == 1:
                existing_doc.cancel(ignore_permissions=True)

            existing_doc.delete(ignore_permissions=True)

        # Create new default certificate
        doc = frappe.get_doc({
            "doctype": "Default Certificate",
            "instructor": instructor,
            "link_fsxq": certificate
        })

        doc.insert(ignore_permissions=True)

        # Submit because Default Certificate is a submittable DocType
        doc.submit()

        frappe.db.commit()

        return {
            "status": "success",
            "message": "Default certificate saved successfully.",
            "data": {
                "name": doc.name,
                "instructor": doc.instructor,
                "certificate": doc.link_fsxq
            }
        }

    except Exception:
        frappe.db.rollback()

        frappe.log_error(
            frappe.get_traceback(),
            "Create Default Certificate Error"
        )

        raise