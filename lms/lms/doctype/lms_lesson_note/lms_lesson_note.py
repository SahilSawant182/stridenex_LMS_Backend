# Copyright (c) 2025, Frappe and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

VALID_COLORS = {"Red", "Blue", "Green", "Yellow", "Purple"}


class LMSLessonNote(Document):
	def before_validate(self):
		if not self.member:
			self.member = frappe.session.user

		if not self.color or self.color not in VALID_COLORS:
			self.color = "Yellow"

		if self.lesson and not self.course:
			self.course = frappe.db.get_value("Course Lesson", self.lesson, "course")

	def validate(self):
		self.validate_member()
		self.validate_content()

	def validate_member(self):
		if not self.member:
			frappe.throw(_("Member is required."))

		# Prevent non-admin/non-moderator users from modifying notes on behalf of another user
		user = frappe.session.user
		if user and user not in ("Administrator", "Guest") and user != self.member:
			user_roles = frappe.get_roles(user)
			if not any(r in user_roles for r in ["System Manager", "Moderator"]):
				frappe.throw(
					_("You do not have permission to modify notes for another user."),
					frappe.PermissionError,
				)

	def validate_content(self):
		if not self.lesson:
			frappe.throw(_("Lesson is required."))

		# Must contain either highlighted text or note content
		has_highlight = bool(self.highlighted_text and self.highlighted_text.strip())
		has_note = bool(self.note and self.note.strip())

		if not has_highlight and not has_note:
			frappe.throw(_("Note must contain either highlighted text or note content."))

