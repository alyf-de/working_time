# Copyright (c) 2023, ALYF GmbH and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests import UnitTestCase


class TestFreelancerTime(UnitTestCase):
	def get_freelancer_time(self, time_logs):
		return frappe.get_doc(
			{
				"doctype": "Freelancer Time",
				"from_date": "2026-05-01",
				"to_date": "2026-05-31",
				"time_logs": time_logs,
			}
		)

	def test_log_requires_task_issue_key_or_external_note(self):
		freelancer_time = self.get_freelancer_time(
			[
				{
					"date": "2026-05-15",
					"project": "Project A",
					"duration": 3600,
				},
			]
		)
		self.assertRaises(frappe.ValidationError, freelancer_time.validate)

		freelancer_time.time_logs[0].note = "internal note"
		self.assertRaises(frappe.ValidationError, freelancer_time.validate)

		freelancer_time.time_logs[0].note = "+ab"
		self.assertRaises(frappe.ValidationError, freelancer_time.validate)

		freelancer_time.time_logs[0].note = "+invoice note"
		freelancer_time.validate()

		freelancer_time.time_logs[0].note = None
		freelancer_time.time_logs[0].issue_key = "KEY-1"
		freelancer_time.validate()

		freelancer_time.time_logs[0].issue_key = None
		freelancer_time.time_logs[0].task = "TASK-1"
		freelancer_time.validate()

	def test_task_and_issue_key_are_exclusive(self):
		freelancer_time = self.get_freelancer_time(
			[
				{
					"date": "2026-05-15",
					"project": "Project A",
					"duration": 3600,
					"task": "TASK-1",
					"issue_key": "KEY-1",
				},
			]
		)
		self.assertRaises(frappe.ValidationError, freelancer_time.validate)

	def test_warn_about_issue_key_without_issue_tracker(self):
		freelancer_time = self.get_freelancer_time(
			[
				{
					"date": "2026-05-15",
					"project": "Project A",
					"duration": 3600,
					"issue_key": "KEY-1",
				},
			]
		)

		with patch("frappe.db.get_value", return_value=None), patch("frappe.msgprint") as msgprint:
			freelancer_time.validate()
		msgprint.assert_called_once()

		freelancer_time.time_logs[0].issue_tracker = None
		with (
			patch("frappe.db.get_value", return_value="example.atlassian.net"),
			patch("frappe.msgprint") as msgprint,
		):
			freelancer_time.validate()
		msgprint.assert_not_called()
