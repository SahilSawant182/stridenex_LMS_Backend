# Copyright (c) 2025, Frappe and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from lms.lms.doctype.lms_batch_feedback.lms_batch_feedback import LMSBatchFeedback

# On IntegrationTestCase, the doctype test records and all
# link-field test record dependencies are recursively loaded
# Use these module variables to add/remove to/from that list
EXTRA_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]
IGNORE_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]


class UnitTestLMSBatchFeedback(UnitTestCase):
	"""
	Unit tests for LMSBatchFeedback.
	Use this class for testing individual functions and methods.
	"""

	@patch("lms.lms.doctype.lms_batch_feedback.lms_batch_feedback.make_notification_logs")
	@patch("lms.lms.doctype.lms_batch_feedback.lms_batch_feedback.frappe.db.get_value")
	@patch("lms.lms.doctype.lms_batch_feedback.lms_batch_feedback.frappe.get_all")
	def test_feedback_notification_uses_feedback_tab_route(self, get_all, get_value, make_logs):
		get_all.return_value = ["instructor@example.com"]
		get_value.side_effect = ["Student Name", "Batch Title"]
		feedback = frappe._dict(
			{
				"batch": "big-data-analytics-with-tableau",
				"member": "student@example.com",
				"name": "feedback-1",
				"content": 5,
				"instructors": 5,
				"value": 5,
				"feedback": "Great batch",
			}
		)

		LMSBatchFeedback.notify_instructors_of_feedback(feedback)

		notification = make_logs.call_args.args[0]
		self.assertEqual(
			notification.link,
			"/lms/batches/big-data-analytics-with-tableau#feedback",
		)
		self.assertEqual(make_logs.call_args.args[1], ["instructor@example.com"])


class IntegrationTestLMSBatchFeedback(IntegrationTestCase):
	"""
	Integration tests for LMSBatchFeedback.
	Use this class for testing interactions between multiple components.
	"""

	pass
