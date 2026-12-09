import frappe

@frappe.whitelist()
def get_student_instructor_users(role=None, limit=20, start=0):
    try:
        limit = min(max(int(limit), 1), 100)
        start = max(int(start), 0)

        if role and role not in ["Student", "Instructor"]:
            return {
                "status": "error",
                "message": "Invalid role. Use Student or Instructor."
            }

        role_filter = ""
        values = {
            "limit": limit,
            "start": start
        }

        if role:
            role_filter = "AND ur.role = %(role)s"
            values["role"] = role

        users = frappe.db.sql("""
            SELECT
                u.name AS user,
                u.first_name,
                u.last_name,
                u.full_name,
                u.email,
                u.enabled,
                GROUP_CONCAT(DISTINCT ur.role) AS roles
            FROM `tabUser` u
            INNER JOIN `tabHas Role` ur
                ON ur.parent = u.name
            WHERE u.enabled = 1
                AND u.name NOT IN ('Administrator', 'Guest')
                AND ur.role IN ('Student', 'Instructor')
                {role_filter}
            GROUP BY u.name
            ORDER BY u.creation DESC
            LIMIT %(limit)s OFFSET %(start)s
        """.format(role_filter=role_filter), values, as_dict=True)

        return {
            "status": "success",
            "count": len(users),
            "data": users
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Get Student Instructor Users"
        )
        return {
            "status": "error",
            "message": "Failed to fetch users"
        }

@frappe.whitelist(allow_guest=True)
def get_lms_course_list(
    status="All",
    payment="All",
    owner=None,
    search=None,
    limit=20,
    start=0
):
    try:
        limit = min(max(int(limit), 1), 100)
        start = max(int(start), 0)

        filters = {}

        # Published / Unpublished
        if status == "Published":
            filters["published"] = 1
        elif status == "Unpublished":
            filters["published"] = 0
        elif status != "All":
            return {
                "status": "error",
                "message": "Invalid status. Use Published, Unpublished or All."
            }

        # Paid / Unpaid
        if payment == "Paid":
            filters["paid_certificate"] = 1
        elif payment == "Unpaid":
            filters["paid_certificate"] = 0
        elif payment != "All":
            return {
                "status": "error",
                "message": "Invalid payment. Use Paid, Unpaid or All."
            }

        # Owner filter
        if owner:
            filters["owner"] = owner

        # Search filter
        if search:
            filters["title"] = ["like", f"%{search}%"]

        courses = frappe.get_all(
            "LMS Course",
            filters=filters,
            fields=[
                "name",
                "title",
                "owner",
                "published",
                "paid_certificate",
                "creation",
                "modified",
                "short_introduction",
                "image"
            ],
            order_by="creation desc",
            start=start,
            page_length=limit
        )

        # Add enrollment count and completion rate
        for course in courses:

            enrollment_count = frappe.db.count(
                "LMS Enrollment",
                {
                    "course": course.name
                }
            )

            completed_count = frappe.db.count(
                "LMS Enrollment",
                {
                    "course": course.name,
                    "progress": 100
                }
            )

            completion_rate = (
                round((completed_count / enrollment_count) * 100, 2)
                if enrollment_count else 0
            )

            course["enrollment_count"] = enrollment_count
            course["completion_rate"] = completion_rate

        total = frappe.db.count("LMS Course", filters=filters)

        return {
            "status": "success",
            "total": total,
            "count": len(courses),
            "limit": limit,
            "start": start,
            "data": courses
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "LMS Course List API Error"
        )
        return {
            "status": "error",
            "message": "Failed to fetch LMS courses"
        }


import frappe

@frappe.whitelist(allow_guest=True)
def get_course_enrollment_students(
    course,
    status=None,
    search=None,
    limit=20,
    start=0
):
    try:
        limit = min(max(int(limit), 1), 100)
        start = max(int(start), 0)

        if not course:
            return {
                "status": "error",
                "message": "Course is required"
            }

        if not frappe.db.exists("LMS Course", course):
            return {
                "status": "error",
                "message": "Course does not exist"
            }

        if not frappe.db.exists("DocType", "LMS Enrollment"):
            return {
                "status": "error",
                "message": "LMS Enrollment DocType does not exist"
            }

        meta = frappe.get_meta("LMS Enrollment")

        if not meta.has_field("course") or not meta.has_field("member"):
            return {
                "status": "error",
                "message": "Required course/member fields are missing"
            }

        conditions = ["e.course = %s"]
        values = [course]

        # Status filter
        has_status = meta.has_field("status")

        if status and status != "All":
            if not has_status:
                return {
                    "status": "error",
                    "message": "Status field does not exist in LMS Enrollment"
                }

            conditions.append("e.status = %s")
            values.append(status)

        # Search filter
        if search:
            conditions.append(
                "(u.full_name LIKE %s OR u.name LIKE %s)"
            )
            values.extend([
                f"%{search}%",
                f"%{search}%"
            ])

        where_clause = " AND ".join(conditions)

        status_field = (
            "e.status AS enrollment_status,"
            if has_status else "NULL AS enrollment_status,"
        )

        # Fetch students
        query = f"""
            SELECT
                e.name AS enrollment,
                e.member,
                e.course,
                e.progress,
                {status_field}
                e.creation,
                u.full_name,
                u.email,
                u.enabled
            FROM `tabLMS Enrollment` e
            LEFT JOIN `tabUser` u
                ON u.name = e.member
            WHERE {where_clause}
            ORDER BY e.creation DESC
            LIMIT %s OFFSET %s
        """

        students = frappe.db.sql(
            query,
            tuple(values + [limit, start]),
            as_dict=True
        )

        # Total filtered records
        count_query = f"""
            SELECT COUNT(*)
            FROM `tabLMS Enrollment` e
            LEFT JOIN `tabUser` u
                ON u.name = e.member
            WHERE {where_clause}
        """

        total = frappe.db.sql(
            count_query,
            tuple(values)
        )[0][0]

        return {
            "status": "success",
            "course": course,
            "total": total,
            "count": len(students),
            "limit": limit,
            "start": start,
            "data": students
        }

    except Exception as e:
        error = frappe.get_traceback()

        frappe.log_error(
            error,
            "Course Enrollment Students API"
        )

        return {
            "status": "error",
            "message": str(e)
        }
import frappe
import frappe

@frappe.whitelist(allow_guest=True)
def get_student_enrolled_courses(
    student=None,
    status=None,
    search=None,
    limit=20,
    start=0
):
    try:
        limit = min(max(int(limit), 1), 100)
        start = max(int(start), 0)

        # Default logged-in user
        if not student:
            student = frappe.session.user

        if student == "Guest":
            frappe.throw("Please login to view enrolled courses")

        if not frappe.db.exists("User", student):
            return {
                "status": "error",
                "message": "Student does not exist"
            }

        # # Prevent students from viewing another student's enrollments
        # if (
        #     student != frappe.session.user
        #     and not frappe.has_role("System Manager")
        # ):
        #     frappe.throw("You are not permitted to view this student's courses")

        # Check DocTypes
        if not frappe.db.exists("DocType", "LMS Enrollment"):
            frappe.throw("LMS Enrollment DocType does not exist")

        if not frappe.db.exists("DocType", "LMS Course"):
            frappe.throw("LMS Course DocType does not exist")

        enrollment_meta = frappe.get_meta("LMS Enrollment")
        course_meta = frappe.get_meta("LMS Course")

        if not enrollment_meta.has_field("member") or not enrollment_meta.has_field("course"):
            frappe.throw("Required fields member or course are missing")

        # Build dynamic fields
        course_fields = [
            "c.title",
            "c.owner"
        ]

        for field in ["published", "image", "short_introduction"]:
            if course_meta.has_field(field):
                course_fields.append(f"c.`{field}`")

        if enrollment_meta.has_field("status"):
            status_field = "e.status AS enrollment_status"
        else:
            status_field = "NULL AS enrollment_status"

        conditions = ["e.member = %s"]
        values = [student]

        # Status filter
        if status and status != "All":
            if not enrollment_meta.has_field("status"):
                frappe.throw("Status field does not exist")

            conditions.append("e.status = %s")
            values.append(status)

        # Search course title
        if search:
            conditions.append("c.title LIKE %s")
            values.append(f"%{search}%")

        where_clause = " AND ".join(conditions)

        # Fetch courses
        query = f"""
            SELECT
                e.name AS enrollment,
                e.member,
                e.course,
                {status_field},
                e.creation,
                {", ".join(course_fields)}
            FROM `tabLMS Enrollment` e
            INNER JOIN `tabLMS Course` c
                ON c.name = e.course
            WHERE {where_clause}
            ORDER BY e.creation DESC
            LIMIT %s OFFSET %s
        """

        courses = frappe.db.sql(
            query,
            tuple(values + [limit, start]),
            as_dict=True
        )

        # Total filtered courses
        count_query = f"""
            SELECT COUNT(*)
            FROM `tabLMS Enrollment` e
            INNER JOIN `tabLMS Course` c
                ON c.name = e.course
            WHERE {where_clause}
        """

        total = frappe.db.sql(
            count_query,
            tuple(values)
        )[0][0]

        return {
            "status": "success",
            "student": student,
            "total": total,
            "count": len(courses),
            "limit": limit,
            "start": start,
            "data": courses
        }

    except Exception as e:

        frappe.log_error(
            frappe.get_traceback(),
            "Student Enrolled Courses API"
        )

        return {
            "status": "error",
            "message": str(e)
        }