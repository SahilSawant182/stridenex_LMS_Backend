# Copyright (c) 2021, FOSS United and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.desk.doctype.notification_log.notification_log import make_notification_logs
from frappe.model.document import Document
from frappe.utils import cint
import json
from lms.lms.html_sanitizer import sanitize_rich_text
from lms.lms.utils import get_lms_route


class LMSQuizSubmission(Document):
	def validate(self):
		self.validate_if_max_attempts_exceeded()
		self.sanitize_result_html()
		self.validate_marks()
		self.set_percentage()

	def sanitize_result_html(self):
		"""A child doctype fires no doc_events, so the parent cleans its rows. Both fields
		render outside the SPA (reports, exports, the jinja portal)."""
		for row in getattr(self, "result", []) or []:
			row.answer = sanitize_rich_text(getattr(row, "answer", None))
			row.question = sanitize_rich_text(getattr(row, "question", None))

	def after_insert(self):
		"""N30 – Notify instructor if this submission exhausts all allowed attempts."""
		self.notify_instructor_of_exhausted_attempts()

	def on_update(self):
		self.notify_member()

	def validate_if_max_attempts_exceeded(self):
		max_attempts = frappe.db.get_value("LMS Quiz", self.quiz, ["max_attempts"])
		if max_attempts == 0:
			return

		current_user_submission_count = frappe.db.count(
			self.doctype, filters={"quiz": self.quiz, "member": self.member}
		)
		if current_user_submission_count >= max_attempts:
			frappe.throw(
				_("You have exceeded the maximum number of attempts ({0}) for this quiz").format(
					max_attempts
				),
				MaximumAttemptsExceededError,
			)

	def validate_marks(self):
		self.score = 0
		for row in self.result:
			if cint(row.marks) > cint(row.marks_out_of):
				frappe.throw(
					_(
						"Marks for question number {0} cannot be greater than the marks allotted for that question."
					).format(row.idx)
				)
			else:
				self.score += cint(row.marks)

	def set_percentage(self):
		if self.score and self.score_out_of:
			# Floored at zero, or negative marking throws the whole submission away.
			self.percentage = max(0, (self.score / self.score_out_of) * 100)

	def notify_member(self):
		if self.score != 0 and self.has_value_changed("score"):
			notification = frappe._dict(
				{
					"subject": _("You have got a score of {0} for the quiz {1}").format(
						(frappe.bold(self.score)), frappe.bold(self.quiz_title)
					),
					"email_content": _(
						"There has been an update on your submission. You have got a score of {0} for the quiz {1}"
					).format(frappe.bold(self.score), frappe.bold(self.quiz_title)),
					"document_type": self.doctype,
					"document_name": self.name,
					"for_user": self.member,
					"from_user": frappe.session.user,
					"type": "Alert",
					"link": "",
				}
			)

			make_notification_logs(notification, [self.member])

			# N28 – First-attempt pass celebration notification
			self.notify_first_attempt_pass()

	def notify_first_attempt_pass(self):
		"""N28 – Positive in-app alert when the student passes a quiz on their very first attempt."""
		passing_percentage = frappe.db.get_value("LMS Quiz", self.quiz, "passing_percentage") or 0
		if not passing_percentage:
			return

		if (self.percentage or 0) < cint(passing_percentage):
			return  # did not pass

		# Check this is the first submission for this quiz by this member
		submission_count = frappe.db.count(
			self.doctype, {"quiz": self.quiz, "member": self.member}
		)
		if submission_count != 1:
			return  # not first attempt

		notification = frappe._dict(
			{
				"subject": _("🎉 You passed {0} on your first try! Score: {1}/{2}").format(
					frappe.bold(self.quiz_title), self.score, self.score_out_of
				),
				"email_content": _(
					"Great job! You scored {0} out of {1} on '{2}' on your first attempt — keep it up!"
				).format(self.score, self.score_out_of, self.quiz_title),
				"document_type": self.doctype,
				"document_name": self.name,
				"from_user": frappe.session.user,
				"type": "Alert",
				"link": "",
			}
		)
		try:
			make_notification_logs(notification, [self.member])
		except Exception:
			frappe.log_error(frappe.get_traceback(), "LMS: First-attempt pass notification failed")

	def notify_instructor_of_exhausted_attempts(self):
		"""N30 – Notify course instructors when a student has used all allowed quiz attempts."""
		max_attempts = frappe.db.get_value("LMS Quiz", self.quiz, "max_attempts") or 0
		if not max_attempts:
			return  # unlimited attempts, no need to notify

		attempt_count = frappe.db.count(
			self.doctype, {"quiz": self.quiz, "member": self.member}
		)
		if attempt_count < cint(max_attempts):
			return  # still has attempts left

		# Find instructors for the course linked to this quiz
		course = frappe.db.get_value("LMS Quiz", self.quiz, "course")
		if not course:
			return

		instructors = frappe.get_all(
			"Course Instructor",
			{"parent": course, "parenttype": "LMS Course"},
			pluck="instructor",
		)
		if not instructors:
			return

		student_name = frappe.db.get_value("User", self.member, "full_name") or self.member
		notification = frappe._dict(
			{
				"subject": _("⚠️ {0} has used all {1} attempts for quiz {2}").format(
					frappe.bold(student_name), max_attempts, frappe.bold(self.quiz_title)
				),
				"email_content": _(
					"{0} has exhausted all {1} allowed attempts for the quiz '{2}'. "
					"You may want to reset their attempts or provide additional support."
				).format(student_name, max_attempts, self.quiz_title),
				"document_type": "LMS Quiz Submission",
				"document_name": self.name,
				"from_user": self.member,
				"type": "Alert",
				"link": "",
			}
		)
		try:
			make_notification_logs(notification, instructors)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "LMS: Quiz exhausted attempts instructor notification failed")



class MaximumAttemptsExceededError(frappe.DuplicateEntryError):
	pass



import json
import frappe
from frappe.utils import flt


@frappe.whitelist(methods=["POST"])
def create_quiz_submission(quiz, answers):
    try:
        # 1. Validate logged-in user
        user = frappe.session.user

        if user == "Guest":
            frappe.local.response["http_status_code"] = 401
            return {
                "success": False,
                "message": "Please login first"
            }

        # 2. Validate quiz
        if not frappe.db.exists("LMS Quiz", quiz):
            frappe.local.response["http_status_code"] = 404
            return {
                "success": False,
                "message": "Quiz not found"
            }

        # 3. Parse answers
        if isinstance(answers, str):
            answers = json.loads(answers)

        if not isinstance(answers, list) or not answers:
            frappe.throw("Answers must be a non-empty list")

        # 4. Get quiz document
        quiz_doc = frappe.get_doc("LMS Quiz", quiz)

        # Build the list of questions belonging to this quiz
        quiz_questions = {}

        for row in quiz_doc.get("questions", []):
            if row.question:
                quiz_questions[row.question] = row

        if not quiz_questions:
            frappe.throw("No questions found in this quiz")

        # 5. Validate submitted answers
        submitted_questions = set()

        for answer in answers:
            if not isinstance(answer, dict):
                frappe.throw("Each answer must be an object")

            question = answer.get("question")

            if not question or question not in quiz_questions:
                frappe.throw(
                    f"Invalid question: {question}"
                )

            if question in submitted_questions:
                frappe.throw(
                    f"Duplicate answer for question: {question}"
                )

            submitted_questions.add(question)

            if "answer" not in answer:
                frappe.throw(
                    f"Answer is required for question: {question}"
                )

        # 6. Create submission document
        submission = frappe.new_doc("LMS Quiz Submission")

        submission.quiz = quiz
        submission.quiz_title = quiz_doc.title
        submission.course = quiz_doc.course
        submission.member = user

        submission.member_name = frappe.db.get_value(
            "User", user, "full_name"
        )

        submission.passing_percentage = flt(
            quiz_doc.get("passing_percentage") or 0
        )

        submission.score = 0
        submission.score_out_of = 0
        submission.percentage = 0

        total_score = 0
        total_marks = 0

        # 7. Evaluate each answer
        for submitted_answer in answers:

            question_name = submitted_answer["question"]
            user_answer = submitted_answer["answer"]

            question_doc = frappe.get_doc(
                "LMS Question",
                question_name
            )

            # Determine the maximum marks for this question.
            # Use the quiz question row when it defines marks.
            quiz_question_row = quiz_questions[question_name]

            question_marks = flt(
                quiz_question_row.get("marks")
                or question_doc.get("marks")
                or 0
            )

            total_marks += question_marks

            # Identify question type
            question_type = question_doc.get("type") or ""

            # Determine correct answer.
            # Adapt this section to the actual fields in your
            # LMS Question and LMS Question Option DocTypes.
            correct_answers = []

            if question_type == "Choices":

                for fieldname in (
                    "option_1",
                    "option_2",
                    "option_3",
                    "option_4"
                ):
                    option_value = question_doc.get(fieldname)

                    is_correct = question_doc.get(
                        f"is_correct_{fieldname[-1]}"
                    )

                    if option_value and is_correct:
                        correct_answers.append(
                            str(option_value).strip()
                        )

            elif question_type == "User Input":

                correct_value = (
                    question_doc.get("answer")
                    or question_doc.get("correct_answer")
                )

                if correct_value is not None:
                    correct_answers.append(
                        str(correct_value).strip()
                    )

            # Evaluate answer
            if question_type == "Choices":

                if isinstance(user_answer, list):
                    normalized_user_answer = sorted(
                        str(value).strip().casefold()
                        for value in user_answer
                    )
                else:
                    normalized_user_answer = [
                        str(user_answer).strip().casefold()
                    ]

                normalized_correct_answers = sorted(
                    value.casefold()
                    for value in correct_answers
                )

                is_correct = (
                    normalized_user_answer
                    == normalized_correct_answers
                    and bool(normalized_correct_answers)
                )

            elif question_type == "User Input":

                is_correct = (
                    bool(correct_answers)
                    and str(user_answer).strip().casefold()
                    == correct_answers[0].casefold()
                )

            else:
                # Open-ended answers require manual evaluation.
                is_correct = False

            obtained_marks = (
                question_marks if is_correct else 0
            )

            total_score += obtained_marks

            # 8. Save child-table result
            result = submission.append("result", {})

            result.question = question_doc.get("question")
            result.question_name = question_name
            result.question_type = question_type
            result.answer = (
                json.dumps(user_answer)
                if isinstance(user_answer, (list, dict))
                else str(user_answer)
            )

            result.marks = obtained_marks
            result.marks_out_of = question_marks
            result.is_correct = 1 if is_correct else 0

        # 9. Calculate final score and percentage
        submission.score = total_score
        submission.score_out_of = total_marks

        submission.percentage = (
            (total_score / total_marks) * 100
            if total_marks > 0
            else 0
        )

        # 10. Save submission
        submission.insert(ignore_permissions=True)

        frappe.db.commit()

        # 11. Return submission result
        return {
            "success": True,
            "message": "Quiz submitted successfully",
            "data": {
                "submission_id": submission.name,
                "quiz": quiz,
                "quiz_title": quiz_doc.title,
                "course": quiz_doc.course,
                "member": user,
                "score": submission.score,
                "score_out_of": submission.score_out_of,
                "percentage": submission.percentage,
                "passing_percentage": submission.passing_percentage,
                "passed": (
                    submission.percentage
                    >= submission.passing_percentage
                ),
                "results": [
                    {
                        "question": row.question_name,
                        "question_type": row.question_type,
                        "answer": row.answer,
                        "marks": row.marks,
                        "marks_out_of": row.marks_out_of,
                        "is_correct": row.is_correct
                    }
                    for row in submission.get("result", [])
                ]
            }
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Create Quiz Submission Error"
        )
        raise
@frappe.whitelist(methods=["GET"])
def get_quiz_submissions(quiz=None, limit=20, start=0):
    try:
        # Get logged-in user
        user = frappe.session.user

        if user == "Guest":
            frappe.local.response["http_status_code"] = 401
            return {
                "success": False,
                "message": "Please login first"
            }

        filters = {
            "member": user
        }

        # Optional quiz filter
        if quiz:
            filters["quiz"] = quiz

        # Fetch submissions
        submissions = frappe.get_all(
            "LMS Quiz Submission",
            filters=filters,
            fields=[
               "*"
            ],
            order_by="creation desc",
            limit_start=int(start),
            limit_page_length=min(int(limit), 100)
        )

        total = frappe.db.count(
            "LMS Quiz Submission",
            filters=filters
        )

        return {
            "success": True,
            "message": "Quiz submissions fetched successfully",
            "data": submissions,
            "total": total
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Get Quiz Submissions Error"
        )
        raise




@frappe.whitelist(methods=["GET"])
def get_quiz_submission_details(submission):
    try:
        user = frappe.session.user

        if user == "Guest":
            frappe.local.response["http_status_code"] = 401
            return {
                "success": False,
                "message": "Please login first"
            }

        if not frappe.db.exists(
            "LMS Quiz Submission", submission
        ):
            frappe.local.response["http_status_code"] = 404
            return {
                "success": False,
                "message": "Quiz submission not found"
            }

        doc = frappe.get_doc(
            "LMS Quiz Submission", submission
        )

        if doc.member != user:
            frappe.local.response["http_status_code"] = 403
            return {
                "success": False,
                "message": "You cannot access this submission"
            }

        quiz = frappe.get_doc("LMS Quiz", doc.quiz)

        # Overall result
        score = doc.score or 0
        score_out_of = doc.score_out_of or 0
        percentage = doc.percentage or 0
        passing_percentage = doc.passing_percentage or 0

        result_data = {
            "submission_id": doc.name,
            "quiz": doc.quiz,
            "quiz_title": doc.quiz_title,
            "course": doc.course,
            "member": doc.member,
            "member_name": doc.member_name,
            "score": score,
            "score_out_of": score_out_of,
            "percentage": percentage,
            "passing_percentage": passing_percentage,
            "passed": percentage >= passing_percentage,
            "show_answers": quiz.show_answers,
            "creation": doc.creation,
            "violation_count": doc.violation_count,
            "submission_reason": doc.submission_reason,
            "questions": []
        }

        # Return all stored child-table result fields.
        # Question-level mapping will depend on LMS Quiz Result fields.
        for row in doc.get("result", []):
            result_data["questions"].append(
                row.as_dict()
            )

        return {
            "success": True,
            "message": "Quiz submission details fetched successfully",
            "data": result_data
        }

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Get Quiz Submission Details Error"
        )
        raise