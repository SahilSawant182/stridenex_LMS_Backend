import sys
import os
import time
import json
import frappe
from frappe.utils import now_datetime, format_date, format_time

def setup_frappe():
    frappe.init(site="devstridenex.quantcloud.in", sites_path="/home/dev/frappe-bench/sites")
    frappe.connect()
    
    # Ensure Stridenex (abhisheksadale96@gmail.com) is default outgoing
    frappe.db.set_value("Email Account", "officestridenex", "default_outgoing", 0)
    frappe.db.set_value("Email Account", "Stridenex", {
        "default_outgoing": 1,
        "enable_outgoing": 1
    })
    frappe.db.commit()

def build_notification_catalog(target_email="abhisheksadale196@gmail.com"):
    site_url = "https://devstridenex.quantcloud.in"
    app_name = "StrideNex LMS"
    student_name = "Abhishek Sadale"
    instructor_name = "Dr. Rajesh Sharma"
    evaluator_name = "Dr. Rajesh Sharma"
    
    catalog = [
        # 1. Free Course Enrollment Confirmation
        {
            "id": "N01",
            "category": "Enrollment & Course Access",
            "event": "Student self-enrolls in a free course",
            "recipient_role": "Student",
            "subject": "🎉 Enrollment Confirmed: Full Stack Web Development with Django & React",
            "template": "course_enrollment_confirmation",
            "args": {
                "student_name": student_name,
                "course_title": "Full Stack Web Development with Django & React",
                "course_link": "/course/full-stack-web-dev",
                "enrollment_date": "29 Oct 2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 2. Paid Course Enrollment Confirmation (Student)
        {
            "id": "N03",
            "category": "Enrollment & Course Access",
            "event": "Payment received & automatic enrollment (Student)",
            "recipient_role": "Student",
            "subject": "✅ Payment Confirmed: Enrolled in Python Data Science Masterclass",
            "template": "paid_course_enrollment_confirmation",
            "args": {
                "student_name": student_name,
                "course_title": "Python Data Science Masterclass",
                "amount": "4,999.00",
                "currency": "INR",
                "payment_id": "PAY-2026-STX-9841",
                "payment_date": "29 Oct 2026",
                "enrollment_date": "29 Oct 2026",
                "site_url": site_url,
                "course_link": "/course/python-data-science",
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 3. Paid Course Enrollment Notification (Instructor)
        {
            "id": "N04",
            "category": "Enrollment & Course Access",
            "event": "Payment received & automatic enrollment (Instructor)",
            "recipient_role": "Instructor",
            "subject": f"🎓 New Paid Enrollment in Python Data Science Masterclass: {student_name}",
            "template": "instructor_paid_enrollment",
            "args": {
                "instructor_name": instructor_name,
                "student_name": student_name,
                "student_email": target_email,
                "course_title": "Python Data Science Masterclass",
                "course": "python-data-science",
                "amount": "4,999.00",
                "currency": "INR",
                "commission_rate": 80.0,
                "estimated_earnings": "3,999.20",
                "enrollment_date": "29 Oct 2026",
                "course_link": "/course/python-data-science",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 4. Incomplete Payment 24-Hour Recovery Reminder
        {
            "id": "N05",
            "category": "Enrollment & Course Access",
            "event": "Incomplete payment after 24 hours",
            "recipient_role": "Student",
            "subject": "⏳ Complete Your Course Enrollment: Python Data Science Masterclass",
            "template": "payment_reminder",
            "args": {
                "student_name": student_name,
                "billing_name": student_name,
                "course_title": "Python Data Science Masterclass",
                "amount": "₹4,999.00",
                "link": f"{site_url}/lms/checkout?course=python-data-science",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "orange",
        },
        # 5. Course Interest / Waitlist (Course Goes Live)
        {
            "id": "N06",
            "category": "Enrollment & Course Access",
            "event": "Student registers interest; course goes live",
            "recipient_role": "Interested Student",
            "subject": "🚀 Great News: Full Stack Web Development is Now Live!",
            "template": "lms_course_interest",
            "args": {
                "student_name": student_name,
                "course_title": "Full Stack Web Development with Django & React",
                "instructor_name": instructor_name,
                "course_link": f"{site_url}/lms/course/full-stack-web-dev",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 6. Course Interest / Waitlist (Upcoming = False)
        {
            "id": "N07",
            "category": "Enrollment & Course Access",
            "event": "Course marked upcoming = False (available for enrollment)",
            "recipient_role": "Interested Student",
            "subject": "🌟 Enrollment Opened: Advanced Artificial Intelligence & LLMs",
            "template": "lms_course_interest",
            "args": {
                "student_name": student_name,
                "course_title": "Advanced Artificial Intelligence & LLMs",
                "instructor_name": "Prof. Anjali Deshmukh",
                "course_link": f"{site_url}/lms/course/advanced-ai",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 7. Batch Enrollment Confirmation (Student)
        {
            "id": "N08",
            "category": "Batch Enrollment & Management",
            "event": "Student enrolled in a cohort batch",
            "recipient_role": "Student",
            "subject": "🎉 Cohort Confirmed: Cloud Engineering Cohort (Oct 2026 Batch)",
            "template": "batch_confirmation",
            "args": {
                "student_name": student_name,
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "start_date": "30 Oct 2026",
                "start_time": "06:30 PM",
                "medium": "Live Interactive Webinar + Zoom Classroom",
                "batch_link": f"{site_url}/lms/batches/cloud-oct-2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 8. Batch Starts Tomorrow (Student)
        {
            "id": "N09",
            "category": "Batch Enrollment & Management",
            "event": "Batch starts tomorrow (1 day before) (Student)",
            "recipient_role": "Enrolled Student",
            "subject": "⏰ Reminder: Your Cohort Batch Starts Tomorrow!",
            "template": "batch_start_reminder",
            "args": {
                "student_name": student_name,
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "start_date": "Tomorrow (30 Oct 2026)",
                "start_time": "06:30 PM",
                "instructor_name": "Prof. Anjali Deshmukh",
                "batch_link": f"{site_url}/lms/batches/cloud-oct-2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "orange",
        },
        # 9. Batch Starts Tomorrow (Instructor)
        {
            "id": "N10",
            "category": "Batch Enrollment & Management",
            "event": "Batch starts tomorrow (Instructor)",
            "recipient_role": "Instructor",
            "subject": "⏰ Instructor Reminder: Batch Starts Tomorrow! (Cloud Engineering Cohort)",
            "template": "instructor_batch_start_reminder",
            "args": {
                "instructor_name": instructor_name,
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "student_count": 35,
                "start_date": "30 Oct 2026",
                "start_time": "06:30 PM",
                "medium": "Zoom Live Video Conference",
                "batch_link": "/batches/cloud-oct-2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 10. New Batch Published Announcement
        {
            "id": "N11",
            "category": "Batch Enrollment & Management",
            "event": "A batch is published",
            "recipient_role": "All Enabled Students",
            "subject": "🚀 New Cohort Batch Published: Cloud Engineering Cohort",
            "template": "published_batch_notification",
            "args": {
                "title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "short_introduction": "Join an immersive 12-week live cohort covering Docker, Kubernetes, Terraform, and AWS Cloud Architecture.",
                "start_date": "30 Oct 2026",
                "end_date": "20 Jan 2027",
                "start_time": "06:30 PM",
                "timezone": "IST",
                "batch_url": f"{site_url}/lms/batches/cloud-oct-2026",
                "brand_name": "StrideNex LMS",
                "brand_logo": f"{site_url}/assets/lms/images/logo.png",
                "instructors": [{"full_name": instructor_name, "user_image": ""}],
            },
            "header_color": "indigo",
        },
        # 11. New Course Published Announcement
        {
            "id": "N12",
            "category": "Course Publication & Updates",
            "event": "New course published (daily check)",
            "recipient_role": "All Students",
            "subject": "🌟 New Course Alert: Advanced Artificial Intelligence & LLM Engineering",
            "template": "published_course_notification",
            "args": {
                "title": "Advanced Artificial Intelligence & LLM Engineering",
                "short_introduction": "Master Transformers, LangChain, RAG Systems, LoRA Model Fine-Tuning, and enterprise LLM deployment pipelines.",
                "course_url": f"{site_url}/lms/courses/advanced-ai",
                "brand_name": "StrideNex LMS",
                "brand_logo": f"{site_url}/assets/lms/images/logo.png",
                "instructors": [{"full_name": instructor_name, "user_image": ""}],
            },
            "header_color": "blue",
        },
        # 12. Course Content Significantly Updated
        {
            "id": "N13",
            "category": "Course Publication & Updates",
            "event": "Course content significantly updated",
            "recipient_role": "Enrolled Student",
            "subject": "📚 Course Content Updated: Full Stack Web Development (New Chapter Added)",
            "template": "course_content_update",
            "args": {
                "student_name": student_name,
                "course_title": "Full Stack Web Development with Django & React",
                "chapter_title": "Chapter 8: Real-Time WebSockets & Celery Asynchronous Workers",
                "update_type": "New Chapter & Video Lessons Added",
                "update_description": "We have added 4 new in-depth interactive lessons covering Celery worker configuration, Redis message broker setup, and full-duplex WebSockets.",
                "course_link": "/course/full-stack-web-dev",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 13. Student Submits Assignment (Instructor / Evaluator)
        {
            "id": "N14",
            "category": "Assignments",
            "event": "Student submits an assignment",
            "recipient_role": "Instructor / Evaluator",
            "subject": f"📝 New Assignment Submission: Milestone 3 Capstone by {student_name}",
            "template": "instructor_assignment_submission",
            "args": {
                "evaluator_name": evaluator_name,
                "student_name": student_name,
                "assignment_title": "Milestone 3: Database Optimization & Indexing Capstone",
                "course_title": "Backend Engineering Masterclass",
                "submission_date": "29 Oct 2026, 11:00 AM IST",
                "submission_link": "/lms/grading/sub-9481",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 14. Assignment Graded: Pass Result
        {
            "id": "N15",
            "category": "Assignments",
            "event": "Assignment graded with Pass result",
            "recipient_role": "Student",
            "subject": "✅ Assignment Evaluation Result: Passed with Distinction (94/100)",
            "template": "assignment_graded_pass",
            "args": {
                "student_name": student_name,
                "assignment_title": "Milestone 3: Database Optimization & Indexing Capstone",
                "course_title": "Backend Engineering Masterclass",
                "evaluator_name": evaluator_name,
                "comments": "Excellent query optimization and composite index selection. Execution plan analysis showed 10x throughput improvement.",
                "submission_link": "/assignments/milestone-3",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 15. Assignment Graded: Fail / Revision Result
        {
            "id": "N16",
            "category": "Assignments",
            "event": "Assignment graded with Fail/Revision result",
            "recipient_role": "Student",
            "subject": "📝 Assignment Result: Milestone 3 Capstone — Revision Required",
            "template": "assignment_graded_fail",
            "args": {
                "student_name": student_name,
                "assignment_title": "Milestone 3: Database Optimization & Indexing Capstone",
                "course_title": "Backend Engineering Masterclass",
                "evaluator_name": evaluator_name,
                "comments": "Great attempt! However, connection pooling settings in db_pool.py are leaking connections under concurrency. Please review the comments and resubmit.",
                "submission_link": "/assignments/milestone-3",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "orange",
        },
        # 16. LMS Certificate Issued
        {
            "id": "N17",
            "category": "Certificates",
            "event": "LMS Certificate issued to student",
            "recipient_role": "Student",
            "subject": "🎓 Congratulations! Your Official StrideNex Certificate is Issued",
            "template": "certification",
            "args": {
                "member_name": student_name,
                "student_name": student_name,
                "course_title": "Full Stack Web Development with Django & React",
                "name": "STX-CERT-2026-8819",
                "certificate_url": f"{site_url}/certificates/STX-CERT-2026-8819",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 17. Paid Certificate Evaluation Slot Booked (Student)
        {
            "id": "N18",
            "category": "Certificates",
            "event": "Student books evaluation slot (Student)",
            "recipient_role": "Student",
            "subject": "📅 Certificate Evaluation Booked: Advanced Backend Architecture",
            "template": "certificate_request_notification",
            "args": {
                "member_name": student_name,
                "course": "Advanced Backend Architecture",
                "date": "Friday, 31 Oct 2026",
                "start_time": "04:00 PM",
                "timezone": "IST",
                "evaluator": evaluator_name,
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 18. Paid Certificate Evaluation Slot Booked (Evaluator CC)
        {
            "id": "N19",
            "category": "Certificates",
            "event": "Student books evaluation slot (Evaluator Copy)",
            "recipient_role": "Evaluator",
            "subject": f"📋 New Evaluation Booking: {student_name} (Advanced Backend Architecture)",
            "template": "certificate_request_notification",
            "args": {
                "member_name": f"{student_name} (Candidate)",
                "course": "Advanced Backend Architecture",
                "date": "Friday, 31 Oct 2026",
                "start_time": "04:00 PM",
                "timezone": "IST",
                "evaluator": evaluator_name,
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 19. Evaluation Slot Scheduled (Calendar Meet Link)
        {
            "id": "N20",
            "category": "Certificates",
            "event": "Evaluation slot scheduled (Calendar Invite)",
            "recipient_role": "Student and Evaluator",
            "subject": "�� Confirmed: 1-on-1 Certificate Evaluation Slot with Senior Architect",
            "template": "certificate_evaluation_scheduled",
            "args": {
                "student_name": student_name,
                "course_title": "Advanced Backend Architecture",
                "evaluator_name": evaluator_name,
                "session_time": "Friday, 31 Oct 2026 at 04:00 PM IST (45 Minutes)",
                "meet_link": "https://meet.google.com/stx-eval-demo",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 20. Evaluation Result Issued (Pass)
        {
            "id": "N21",
            "category": "Certificates",
            "event": "Evaluation result issued (Pass)",
            "recipient_role": "Student",
            "subject": "✅ Certificate Evaluation Passed: Advanced Backend Architecture",
            "template": "certificate_evaluation_result",
            "args": {
                "status": "Pass",
                "student_name": student_name,
                "course_title": "Advanced Backend Architecture",
                "evaluator_name": evaluator_name,
                "score": "95 / 100 (Grade: A+)",
                "feedback": "Demonstrated exemplary understanding of asynchronous task queuing, caching strategies with Redis, and relational database indexing. Code walkthrough was crisp and precise.",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 21. Evaluation Result Issued (Revision)
        {
            "id": "N22",
            "category": "Certificates",
            "event": "Evaluation result issued (Revision Required)",
            "recipient_role": "Student",
            "subject": "📝 Certificate Evaluation Feedback & Next Steps: Advanced Backend Architecture",
            "template": "certificate_evaluation_result",
            "args": {
                "status": "Revision",
                "student_name": student_name,
                "course_title": "Advanced Backend Architecture",
                "evaluator_name": evaluator_name,
                "score": "68 / 100 (Revision Required)",
                "feedback": "Candidate understands core architectural concepts, but database transaction isolation levels and distributed lock handling need reinforcement before certificate issuance.",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "orange",
        },
        # 22. User Mentioned in Discussion Forum
        {
            "id": "N23",
            "category": "Discussions (Forums)",
            "event": "User is mentioned in a discussion",
            "recipient_role": "Mentioned User",
            "subject": "💬 Abhishek, you were mentioned in: 'Resolving Docker container port binding error'",
            "template": "mention_template",
            "args": {
                "mentioned_user": student_name,
                "author_name": instructor_name,
                "topic_title": "Resolving Docker container port binding error",
                "content": "@Abhishek check your docker-compose.yml port mapping syntax on line 14 to see if 8080:80 is bound.",
                "link": f"{site_url}/lms/discussions/topic-441",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 23. Live Class Scheduled
        {
            "id": "N24",
            "category": "Live Classes",
            "event": "Live class scheduled in student's batch",
            "recipient_role": "Enrolled Student",
            "subject": "📹 Live Class Scheduled: System Design - Distributed Caching (Cloud Cohort)",
            "template": "live_class_scheduled",
            "args": {
                "student_name": student_name,
                "class_title": "System Design - Distributed Caching with Redis & Memcached",
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "batch_name": "cloud-oct-2026",
                "date": "Friday, 31 Oct 2026",
                "time": "07:00 PM",
                "duration": 60,
                "instructor_name": instructor_name,
                "batch_link": "/batches/cloud-oct-2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 24. Live Class Today (Morning Reminder)
        {
            "id": "N25",
            "category": "Live Classes",
            "event": "Live class is today (day-of reminder)",
            "recipient_role": "Enrolled Student",
            "subject": "🔴 Reminder: Live Class Today - System Design - Distributed Caching",
            "template": "live_class_reminder",
            "args": {
                "student_name": student_name,
                "class_title": "System Design - Distributed Caching with Redis & Memcached",
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "time": "07:00 PM",
                "instructor_name": instructor_name,
                "batch_link": f"{site_url}/lms/live/redis-cache",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "red",
        },
        # 25. Live Class Rescheduled
        {
            "id": "N26",
            "category": "Live Classes",
            "event": "Live class rescheduled",
            "recipient_role": "Enrolled Student",
            "subject": "🗓️ Notice: Live Class Rescheduled - System Design - Distributed Caching",
            "template": "live_class_rescheduled_or_cancelled",
            "args": {
                "action_type": "Rescheduled",
                "student_name": student_name,
                "class_title": "System Design - Distributed Caching with Redis & Memcached",
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "new_date": "Saturday, 01 Nov 2026",
                "new_time": "06:00 PM IST",
                "old_date": "Friday, 31 Oct 2026",
                "old_time": "07:00 PM IST",
                "reason": "Speaker faculty conflict resolved; moved to Saturday evening for deeper interactive capstone workshop.",
                "batch_link": "/batches/cloud-oct-2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "orange",
        },
        # 26. Live Class Cancelled
        {
            "id": "N27",
            "category": "Live Classes",
            "event": "Live class cancelled",
            "recipient_role": "Enrolled Student",
            "subject": "⚠️ Urgent Notice: Live Class Cancelled - Advanced Microservices Lab",
            "template": "live_class_rescheduled_or_cancelled",
            "args": {
                "action_type": "Cancelled",
                "student_name": student_name,
                "class_title": "Advanced Microservices Lab - Session 4",
                "batch_title": "Cloud Engineering Cohort (Oct 2026 Batch)",
                "old_date": "Thursday, 29 Oct 2026",
                "old_time": "08:00 PM IST",
                "reason": "Host emergency. A recorded deep-dive walkthrough and rescheduled live Q&A slot have been posted to the batch portal.",
                "batch_link": "/batches/cloud-oct-2026",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "red",
        },
        # 27. Live Class Starting in 30 Minutes
        {
            "id": "N28",
            "category": "Live Classes",
            "event": "Live class joining link becomes available (30 minutes before)",
            "recipient_role": "Enrolled Student",
            "subject": "🔴 Live Class Starting in 30 Minutes: System Design - Distributed Caching",
            "template": "live_class_30min_alert",
            "args": {
                "student_name": student_name,
                "class_title": "System Design - Distributed Caching with Redis & Memcached",
                "start_time": "07:00 PM IST",
                "join_url": f"{site_url}/lms/live/redis-cache",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "red",
        },
        # 28. Badge Awarded (Student)
        {
            "id": "N29",
            "category": "Badges",
            "event": "Badge manually assigned by instructor",
            "recipient_role": "Student",
            "subject": "🏅 You've Earned a New Badge: Master Algorithm Architect!",
            "template": "badge_awarded",
            "args": {
                "student_name": student_name,
                "badge_title": "Master Algorithm Architect",
                "description": "Awarded for scoring 95%+ across advanced algorithmic problem sets and database optimization challenges on the first attempt.",
                "profile_link": f"{site_url}/lms/badges",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "purple",
        },
        # 29. Student Applies for Job (Employer)
        {
            "id": "N30",
            "category": "Jobs",
            "event": "Student applies for a job",
            "recipient_role": "Employer",
            "subject": f"💼 New Candidate Application: Full Stack Developer - {student_name}",
            "template": "job_application",
            "args": {
                "company_name": "TechCorp Innovations",
                "job_title": "Full Stack Developer",
                "job_id": "JOB-2026-042",
                "candidate_name": student_name,
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "slate",
        },
        # 30. Job Reported as Inappropriate (Admin)
        {
            "id": "N31",
            "category": "Jobs",
            "event": "Job reported as inappropriate",
            "recipient_role": "System Manager",
            "subject": "🚨 Platform Alert: Job Opportunity #JOB-2026-042 Reported as Inappropriate",
            "template": "job_report",
            "args": {
                "job_title": "Senior Backend Engineer (Ref: #JOB-2026-042)",
                "reason": "Suspected phishing / suspicious third-party deposit requested in job description",
                "timestamp": "29 Oct 2026, 11:15 AM IST",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "red",
        },
        # 31. Progress Milestone: 75% Completed
        {
            "id": "N32",
            "category": "Course Progress Milestones",
            "event": "Student completes 75% of course",
            "recipient_role": "Student",
            "subject": "🔥 You're Almost There! 75% Completed: Backend Cloud Engineering",
            "template": "course_milestone_75",
            "args": {
                "student_name": "Abhishek",
                "course_title": "Backend Cloud Engineering",
                "course_link": f"{site_url}/lms/course/backend-cloud",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "orange",
        },
        # 32. Progress Milestone: 100% Completed Celebration
        {
            "id": "N33",
            "category": "Course Progress Milestones",
            "event": "Student completes 100% of course",
            "recipient_role": "Student",
            "subject": "🎉 Outstanding! 100% Completed: Backend Cloud Engineering",
            "template": "course_milestone_100",
            "args": {
                "student_name": "Abhishek",
                "course_title": "Backend Cloud Engineering",
                "certificate_link": f"{site_url}/lms/course/backend-cloud",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "green",
        },
        # 33. Inactivity Re-engagement: 7 Days
        {
            "id": "N34",
            "category": "Course Progress Milestones",
            "event": "Student inactive for 7 days",
            "recipient_role": "Student",
            "subject": "👋 We miss you! Continue learning Full Stack Web Development",
            "template": "student_inactivity_7days",
            "args": {
                "student_name": "Abhishek",
                "course_title": "Full Stack Web Development with Django & React",
                "progress": 60,
                "last_active": "22 Oct 2026",
                "site_url": site_url,
                "course_link": "/course/full-stack-web-dev",
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 34. Inactivity Re-engagement: 14 Days
        {
            "id": "N35",
            "category": "Course Progress Milestones",
            "event": "Student inactive for 14 days",
            "recipient_role": "Student",
            "subject": "⏰ Final reminder: Your course Full Stack Web Development is waiting!",
            "template": "student_inactivity_14days",
            "args": {
                "student_name": "Abhishek",
                "course_title": "Full Stack Web Development with Django & React",
                "progress": 60,
                "last_active": "15 Oct 2026",
                "site_url": site_url,
                "course_link": "/course/full-stack-web-dev",
                "app_name": app_name,
            },
            "header_color": "purple",
        },
        # 35. Instructor Payout Sheet Generated
        {
            "id": "N36",
            "category": "Instructor-Specific Notifications",
            "event": "Instructor payout sheet generated",
            "recipient_role": "Instructor",
            "subject": "💰 StrideNex Instructor Payout Statement — Cycle: October 2026",
            "template": "instructor_payout_generated",
            "args": {
                "instructor_name": instructor_name,
                "billing_cycle": "October 2026",
                "billing_period": "01 Oct 2026 to 29 Oct 2026",
                "gross_sales": "1,68,000.00",
                "net_payout": "1,34,400.00",
                "currency": "INR",
                "payout_link": "/instructor/payouts",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "emerald",
        },
        # 36. Instructor Commission Tier Changes
        {
            "id": "N37",
            "category": "Instructor-Specific Notifications",
            "event": "Instructor commission tier changes",
            "recipient_role": "Instructor",
            "subject": "📈 Commission Tier Updated: Tier 1 Elite (80% Revenue Share)",
            "template": "instructor_commission_tier_changed",
            "args": {
                "instructor_name": instructor_name,
                "tier_name": "Tier 1 Elite Partner",
                "commission_rate": 80.0,
                "instructor_share": "80%",
                "platform_share": "20%",
                "gross_threshold": "1,50,000.00",
                "effective_date": "01 Nov 2026",
                "currency": "INR",
                "dashboard_link": "/instructor/billing",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 37. Instructor Assigned to Course or Batch
        {
            "id": "N38",
            "category": "Instructor-Specific Notifications",
            "event": "Instructor added to a course or batch",
            "recipient_role": "Instructor",
            "subject": "👨‍🏫 You Have Been Assigned as Lead Instructor: Cloud DevOps Masterclass",
            "template": "instructor_assignment_notification",
            "args": {
                "instructor_name": instructor_name,
                "assignment_type": "Lead Course Instructor",
                "parenttype": "LMS Course",
                "parent_name": "Cloud DevOps Masterclass (Batch Fall 2026)",
                "assigned_by": "Curriculum Administration Team",
                "assigned_date": "29 Oct 2026",
                "start_date": "05 Nov 2026",
                "dashboard_link": "/lms/instructor",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "indigo",
        },
        # 38. Welcome Email on Account Creation
        {
            "id": "N39",
            "category": "Account & System",
            "event": "New user account created (welcome)",
            "recipient_role": "Student",
            "subject": "🎉 Welcome to StrideNex LMS – Let's Start Learning!",
            "template": "student_welcome",
            "args": {
                "student_name": student_name,
                "student_email": target_email,
                "join_date": "29 Oct 2026",
                "site_url": site_url,
                "set_password_link": f"{site_url}/update-password?key=welcome-key-101",
                "explore_courses_link": f"{site_url}/courses",
                "instructor_portal_link": f"{site_url}/instructor",
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 39. Authentication: OTP Sign-In Code
        {
            "id": "N40",
            "category": "Account & System",
            "event": "OTP or magic link for login (OTP)",
            "recipient_role": "User",
            "subject": "🔑 Your StrideNex LMS Verification Code: 489201",
            "template": "user_otp_verification",
            "args": {
                "user_name": "Abhishek",
                "otp": "489201",
                "magic_link": f"{site_url}/login/magic?token=stx89201",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "slate",
        },
        # 40. Authentication: Password Reset
        {
            "id": "N41",
            "category": "Account & System",
            "event": "Password reset request",
            "recipient_role": "User",
            "subject": "Reset Your StrideNex Password",
            "template": "user_password_reset",
            "args": {
                "user_name": "Abhishek",
                "user_email": target_email,
                "reset_password_link": f"{site_url}/update-password?key=reset-token-9982",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "blue",
        },
        # 41. Master Program Completion
        {
            "id": "N42",
            "category": "Account & System",
            "event": "Student completes all courses in a program",
            "recipient_role": "Student",
            "subject": "🏆 Extraordinary Achievement! You Have Completed the Full Stack Cloud Program",
            "template": "program_completion",
            "args": {
                "student_name": student_name,
                "program_title": "Full Stack Cloud Architecture Master Program",
                "credential_id": "STX-PROG-2026-0042",
                "transcript_link": f"{site_url}/lms/programs/full-stack-cloud",
                "site_url": site_url,
                "app_name": app_name,
            },
            "header_color": "purple",
        },
    ]
    return catalog

def dispatch_all_emails(target_email="abhisheksadale196@gmail.com"):
    setup_frappe()
    catalog = build_notification_catalog(target_email)
    
    print(f"================================================================================")
    print(f"🚀 STRIDENEX LMS COMPLETE EMAIL NOTIFICATION TEST RUNNER")
    print(f"Target Recipient: {target_email}")
    print(f"Total Workflows to Test: {len(catalog)}")
    print(f"Default Outgoing Account: Stridenex (abhisheksadale96@gmail.com)")
    print(f"================================================================================\n")
    
    results = []
    
    for idx, item in enumerate(catalog, 1):
        n_id = item["id"]
        category = item["category"]
        event = item["event"]
        role = item["recipient_role"]
        subject = item["subject"]
        template = item["template"]
        args = item["args"]
        
        print(f"[{idx:02d}/{len(catalog):02d}] Dispatching {n_id} ({category}): {event[:40]}...")
        try:
            # Render template
            template_path = f"lms/templates/emails/{template}.html"
            rendered_message = frappe.render_template(template_path, args)
            
            # Send email
            frappe.sendmail(
                recipients=[target_email],
                subject=subject,
                message=rendered_message,
                header=[subject, item.get("header_color", "blue")],
                now=True,
            )
            frappe.db.commit()
            
            # Check last queue entry
            last_queue = frappe.db.sql(
                "SELECT name, status, error FROM `tabEmail Queue` ORDER BY creation DESC LIMIT 1",
                as_dict=True
            )
            queue_status = last_queue[0]["status"] if last_queue else "Queued"
            queue_name = last_queue[0]["name"] if last_queue else ""
            
            print(f"     -> SUCCESS: Sent! Queue ID: {queue_name} | Status: {queue_status}")
            results.append({
                "index": idx,
                "id": n_id,
                "category": category,
                "event": event,
                "recipient_role": role,
                "subject": subject,
                "template": template,
                "queue_id": queue_name,
                "status": "Delivered" if queue_status == "Sent" else queue_status,
                "error": None
            })
            
            # Small 0.6s pause to satisfy Gmail SMTP transaction sequencing
            time.sleep(0.6)
            
        except Exception as e:
            error_msg = str(e)
            print(f"     -> ERROR: {error_msg}")
            results.append({
                "index": idx,
                "id": n_id,
                "category": category,
                "event": event,
                "recipient_role": role,
                "subject": subject,
                "template": template,
                "queue_id": None,
                "status": "Failed",
                "error": error_msg
            })
            
    print(f"\n================================================================================")
    print(f"🎉 EXECUTION COMPLETED: {len([r for r in results if r['status'] in ('Delivered', 'Sent')])} / {len(results)} Delivered Successfully!")
    print(f"================================================================================")
    
    # Save results log to json
    report_path = "/home/dev/frappe-bench/apps/lms_notification_dispatch_report.json"
    with open(report_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Full execution audit log saved to {report_path}")
    return results

if __name__ == "__main__":
    email = sys.argv[1] if len(sys.argv) > 1 else "abhisheksadale196@gmail.com"
    dispatch_all_emails(email)
