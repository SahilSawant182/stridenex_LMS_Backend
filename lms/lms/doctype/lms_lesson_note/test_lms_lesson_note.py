# Copyright (c) 2025, Frappe and Contributors
# See license.txt

import unittest
import frappe

from lms.lms.api import (
	delete_lesson_highlight,
	delete_lesson_note,
	get_lesson_notes,
	get_my_notes,
	save_lesson_note,
)


class TestLMSLessonNote(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		frappe.set_user("Administrator")
		cls.student1_email = "student_notes_1@example.com"
		cls.student2_email = "student_notes_2@example.com"

		if not frappe.db.exists("User", cls.student1_email):
			u1 = frappe.get_doc(
				{
					"doctype": "User",
					"email": cls.student1_email,
					"first_name": "NoteStudent1",
					"roles": [{"role": "LMS Student"}],
				}
			)
			u1.insert(ignore_permissions=True)

		if not frappe.db.exists("User", cls.student2_email):
			u2 = frappe.get_doc(
				{
					"doctype": "User",
					"email": cls.student2_email,
					"first_name": "NoteStudent2",
					"roles": [{"role": "LMS Student"}],
				}
			)
			u2.insert(ignore_permissions=True)

		cls.course = frappe.get_doc(
			{
				"doctype": "LMS Course",
				"title": f"Test Notes Course {frappe.generate_hash()[:6]}",
				"short_introduction": "Test short intro",
				"description": "Test description",
				"published": 1,
			}
		).insert(ignore_permissions=True)

		cls.chapter = frappe.get_doc(
			{
				"doctype": "Course Chapter",
				"title": "Test Notes Chapter",
				"course": cls.course.name,
			}
		).insert(ignore_permissions=True)

		cls.lesson = frappe.get_doc(
			{
				"doctype": "Course Lesson",
				"title": "Test Notes Lesson",
				"chapter": cls.chapter.name,
				"course": cls.course.name,
				"body": "<p>Test lesson content for notes and highlights.</p>",
			}
		).insert(ignore_permissions=True)
		frappe.db.commit()

	@classmethod
	def tearDownClass(cls):
		frappe.set_user("Administrator")
		if hasattr(cls, "lesson") and frappe.db.exists("Course Lesson", cls.lesson.name):
			frappe.delete_doc("Course Lesson", cls.lesson.name, ignore_permissions=True)
		if hasattr(cls, "chapter") and frappe.db.exists("Course Chapter", cls.chapter.name):
			frappe.delete_doc("Course Chapter", cls.chapter.name, ignore_permissions=True)
		if hasattr(cls, "course") and frappe.db.exists("LMS Course", cls.course.name):
			frappe.delete_doc("LMS Course", cls.course.name, ignore_permissions=True)
		frappe.db.commit()

	def tearDown(self):
		frappe.set_user("Administrator")
		for name in frappe.get_all("LMS Lesson Note", {"lesson": self.lesson.name}, pluck="name"):
			frappe.delete_doc("LMS Lesson Note", name, ignore_permissions=True)
		frappe.db.commit()

	def test_create_and_validate_highlight_note(self):
		"""Test creating a highlight note with valid fields and automatic defaults."""
		frappe.set_user(self.student1_email)
		res = save_lesson_note(
			lesson=self.lesson.name,
			highlighted_text="The mitochondria is the powerhouse of the cell.",
			color="Blue",
		)
		self.assertTrue(res.get("success"))
		note_data = res.get("note")
		self.assertEqual(note_data.get("color"), "Blue")
		self.assertEqual(note_data.get("member"), self.student1_email)
		self.assertEqual(note_data.get("lesson"), self.lesson.name)
		self.assertEqual(note_data.get("course"), self.course.name)

	def test_save_lesson_notebook_note_upsert(self):
		"""Test taking lesson notebook notes, ensuring it upserts rather than duplicates."""
		frappe.set_user(self.student1_email)

		# Initial note creation
		res1 = save_lesson_note(
			lesson=self.lesson.name,
			note="<p>Review key formulas before the quiz.</p>",
			color="Yellow",
		)
		self.assertTrue(res1.get("success"))
		note_name_1 = res1["note"]["name"]

		# Second save with new text (simulating debounced auto-save)
		res2 = save_lesson_note(
			lesson=self.lesson.name,
			note="<p>Review key formulas and chapter 2 exercises.</p>",
		)
		self.assertTrue(res2.get("success"))
		note_name_2 = res2["note"]["name"]

		# Must be the same document updated
		self.assertEqual(note_name_1, note_name_2)
		doc = frappe.get_doc("LMS Lesson Note", note_name_1)
		self.assertIn("chapter 2 exercises", doc.note)

	def test_get_lesson_notes_partitioning(self):
		"""Test that get_lesson_notes correctly partitions highlights and the notebook note."""
		frappe.set_user(self.student1_email)

		# Create one highlight
		save_lesson_note(
			lesson=self.lesson.name,
			highlighted_text="Sentence 1",
			color="Green",
		)
		# Create notebook note
		save_lesson_note(
			lesson=self.lesson.name,
			note="Notebook summary",
		)

		res = get_lesson_notes(lesson=self.lesson.name)
		self.assertTrue(res.get("success"))
		self.assertEqual(len(res["highlights"]), 1)
		self.assertEqual(res["highlights"][0]["highlighted_text"], "Sentence 1")
		self.assertIsNotNone(res["notebook"])
		self.assertEqual(res["notebook"]["note"], "Notebook summary")

	def test_delete_lesson_highlight_by_text(self):
		"""Test deleting highlight specifically by text snippet."""
		frappe.set_user(self.student1_email)
		phrase = "Delete this highlighted sentence."
		save_lesson_note(
			lesson=self.lesson.name,
			highlighted_text=phrase,
			color="Red",
		)

		del_res = delete_lesson_highlight(lesson=self.lesson.name, highlighted_text=phrase)
		self.assertTrue(del_res.get("success"))
		self.assertEqual(del_res.get("deleted_count"), 1)

		# Verify no longer exists
		remaining = frappe.get_all(
			"LMS Lesson Note",
			filters={"lesson": self.lesson.name, "member": self.student1_email, "highlighted_text": phrase},
		)
		self.assertEqual(len(remaining), 0)

	def test_delete_lesson_note_by_name(self):
		"""Test deleting a note by ID."""
		frappe.set_user(self.student1_email)
		res = save_lesson_note(
			lesson=self.lesson.name,
			note="Temporary note to delete",
		)
		name = res["note"]["name"]

		del_res = delete_lesson_note(name)
		self.assertTrue(del_res.get("success"))
		self.assertFalse(frappe.db.exists("LMS Lesson Note", name))

	def test_permission_isolation_between_students(self):
		"""Verify that student 2 cannot view or edit student 1's private note."""
		frappe.set_user(self.student1_email)
		res = save_lesson_note(
			lesson=self.lesson.name,
			note="Secret personal revision note",
		)
		student1_note_name = res["note"]["name"]

		# Switch to student 2
		frappe.set_user(self.student2_email)

		# Attempting to view student 1's notes should raise PermissionError
		with self.assertRaises(frappe.PermissionError):
			get_lesson_notes(lesson=self.lesson.name, member=self.student1_email)

		# Attempting to update student 1's note should raise PermissionError
		with self.assertRaises(frappe.PermissionError):
			save_lesson_note(
				lesson=self.lesson.name,
				name=student1_note_name,
				note="Tampered note",
			)

		# Attempting to delete student 1's note should raise PermissionError
		with self.assertRaises(frappe.PermissionError):
			delete_lesson_note(student1_note_name)

	def test_color_default_and_content_validation(self):
		"""Test invalid color fallback and empty note validation."""
		frappe.set_user(self.student1_email)

		# Note with invalid color should default to Yellow
		res = save_lesson_note(
			lesson=self.lesson.name,
			highlighted_text="Some text",
			color="Magenta",
		)
		self.assertEqual(res["note"]["color"], "Yellow")

		# Note with neither highlight nor note text should raise ValidationError
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(
				{
					"doctype": "LMS Lesson Note",
					"lesson": self.lesson.name,
					"member": self.student1_email,
					"highlighted_text": "",
					"note": "",
				}
			).insert()

	def test_get_my_notes_endpoint(self):
		"""Test fetching all notes for current user across course."""
		frappe.set_user(self.student1_email)
		save_lesson_note(
			lesson=self.lesson.name,
			note="My course wide note",
		)

		res = get_my_notes(course=self.course.name)
		self.assertTrue(res.get("success"))
		self.assertTrue(len(res.get("notes", [])) > 0)
		self.assertEqual(res["notes"][0]["course"], self.course.name)


def run_lesson_note_tests():
	suite = unittest.TestLoader().loadTestsFromTestCase(TestLMSLessonNote)
	runner = unittest.TextTestRunner(verbosity=2)
	result = runner.run(suite)
	if not result.wasSuccessful():
		raise Exception(f"Tests failed: {len(result.failures)} failures, {len(result.errors)} errors")
	return {
		"total": result.testsRun,
		"failures": len(result.failures),
		"errors": len(result.errors),
		"wasSuccessful": result.wasSuccessful(),
	}
