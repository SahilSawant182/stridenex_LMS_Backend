import frappe


@frappe.whitelist(allow_guest=True)
def get_dropdown_options(
    doctype,
    txt="",
    limit=50,
    filters=None,
    user=None
):
    try:
        if not doctype:
            return {
                "success": False,
                "message": "DocType is required."
            }
        

        limit = int(limit or 50)

        if isinstance(filters, str):
            filters = frappe.parse_json(filters)

        filters = filters or {}
        if user:
            filters["owner"] = user

        # Check DocType exists
        if not frappe.db.exists("DocType", doctype):
            return {
                "success": False,
                "message": f"{doctype} does not exist."
            }

        meta = frappe.get_meta(doctype)

        fields = ["name"]

        # Possible label fields
        for field in ["title", "course_name", "full_name"]:
            if meta.has_field(field):
                fields.append(field)

        # Search fields
        or_filters = [
            ["name", "like", f"%{txt}%"]
        ]

        for field in ["title", "course_name", "full_name"]:
            if meta.has_field(field):
                or_filters.append(
                    [field, "like", f"%{txt}%"]
                )

        data = frappe.get_list(
            doctype,
            filters=filters,
            fields=fields,
            or_filters=or_filters,
            order_by="modified desc",
            limit_page_length=limit
        )

        options = []

        for row in data:

            label = (
                row.get("title")
                or row.get("course_name")
                or row.get("full_name")
                or row.get("name")
            )

            options.append({
                "value": row.get("name"),
                "label": label
            })

        return {
            "success": True,
            "data": options
        }

    except Exception as e:

        frappe.log_error(
            frappe.get_traceback(),
            "LMS Dropdown API Error"
        )

        return {
            "success": False,
            "message": str(e)
        }


import frappe


@frappe.whitelist(methods=["GET"])
def get_certificate(course, member):
    try:
        # 1. Validate required parameters
        if not course:
            frappe.local.response["http_status_code"] = 400
            return {
                "success": False,
                "message": "Course is required"
            }

        if not member:
            frappe.local.response["http_status_code"] = 400
            return {
                "success": False,
                "message": "Member is required"
            }

        # 2. Validate course
        if not frappe.db.exists("LMS Course", course):
            frappe.local.response["http_status_code"] = 404
            return {
                "success": False,
                "message": "Course not found"
            }

        # 3. Validate member
        if not frappe.db.exists("User", member):
            frappe.local.response["http_status_code"] = 404
            return {
                "success": False,
                "message": "Member not found"
            }

        # 4. Fetch certificate
        certificates = frappe.get_list(
            "LMS Certificate",
            filters={
                "course": course,
                "member": member
            },
            fields=["*"],
            order_by="creation desc",
            limit_page_length=1
        )

        # 5. Check certificate availability
        if not certificates:
            return {
                "success": True,
                "message": "No certificate found for this course and member",
                "data": None
            }

        # 6. Return certificate
        return {
            "success": True,
            "message": "Certificate fetched successfully",
            "data": certificates[0]
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Get Certificate API Error"
        )

        frappe.local.response["http_status_code"] = 500

        return {
            "success": False,
            "message": "Failed to fetch certificate"
        }
