# Copyright (c) 2023, ALYF GmbH and Contributors
# See license.txt

import unittest
from unittest.mock import patch

import frappe
from frappe import _dict

from working_time.timesheet_utils import get_description
from working_time.working_time.doctype.working_time.working_time import (
	aggregate_time_logs,
	billable_row_missing_invoice_reference,
	get_note_content,
	parse_note,
	task_not_in_project,
)


class TestWorkingTime(unittest.TestCase):
	def get_working_time(self, time_logs):
		return frappe.get_doc(
			{
				"doctype": "Working Time",
				"employee": "Test Employee",
				"date": "2026-05-26",
				"time_logs": time_logs,
			}
		)

	def test_aggregate_time_logs(self):
		logs = [
			_dict(
				project="Project A",
				key="KEY-1",
				duration=3600,
				billable="100%",
				note="Internal Note 1",
			),
			_dict(
				project="Project A",
				key="KEY-1",
				duration=1800,
				billable="100%",
				note="Internal Note 2",
			),
			_dict(
				project="Project A",
				key="KEY-1",
				duration=1800,
				billable="100%",
				note="Internal Note 2",  # Duplicate, should be ignored
			),
			_dict(
				project="Project A",
				key="KEY-1",
				duration=3600,
				billable="100%",
				note="Internal Note 1",  # Not consecutive, should be added
			),
			_dict(
				project="Project B",
				key="KEY-2",
				task="Task B",
				duration=3600,
				billable="100%",
				note="+Customer Note 1",
			),
			_dict(
				project="Project B",
				key="KEY-2",
				task="Task B",
				duration=3600,
				billable="100%",
				note="+Customer Note 1",  # Duplicate, should be ignored
			),
		]

		result = aggregate_time_logs(logs)

		# Check Project A
		project_a = result[("Project A", None, "KEY-1", None)]
		self.assertEqual(project_a["hours"], 3.0)
		self.assertEqual(
			project_a["internal_notes"], ["Internal Note 1", "Internal Note 2", "Internal Note 1"]
		)
		self.assertEqual(project_a["customer_notes"], [])

		# Check Project B
		project_b = result[("Project B", "Task B", "KEY-2", None)]
		self.assertEqual(project_b["hours"], 2.0)
		self.assertEqual(project_b["internal_notes"], [])
		self.assertEqual(project_b["customer_notes"], ["Customer Note 1"])

	def test_aggregate_time_logs_without_issue_tracker(self):
		logs = [
			_dict(
				project="Project A",
				duration=3600,
				billable="100%",
				note="Internal note",
			),
		]

		result = aggregate_time_logs(logs)

		project_a = result[("Project A", None, None, None)]
		self.assertEqual(project_a["customer_notes"], [])
		self.assertEqual(project_a["internal_notes"], ["Internal note"])

	def test_aggregate_time_logs_keeps_issue_trackers_apart(self):
		logs = [
			_dict(project="Project A", key="KEY-1", issue_tracker="old", duration=3600, billable="100%"),
			_dict(project="Project A", key="KEY-1", issue_tracker="new", duration=1800, billable="100%"),
		]

		result = aggregate_time_logs(logs)

		self.assertEqual(result[("Project A", None, "KEY-1", "old")]["hours"], 1.0)
		self.assertEqual(result[("Project A", None, "KEY-1", "new")]["hours"], 0.5)

	def test_parse_note(self):
		customer_note, internal_note = parse_note("internal only")
		self.assertIsNone(customer_note)
		self.assertEqual(internal_note, "internal only")

		customer_note, internal_note = parse_note("+customer")
		self.assertEqual(customer_note, "customer")
		self.assertIsNone(internal_note)

	def test_get_note_content(self):
		self.assertEqual(get_note_content("+ invoice note"), "invoice note")
		self.assertEqual(get_note_content("internal note"), "internal note")
		self.assertEqual(get_note_content("+ab"), "ab")
		self.assertEqual(get_note_content(""), "")

	def test_billable_row_missing_invoice_reference(self):
		log = _dict(
			billable="100%",
			project="Project A",
			task=None,
			key=None,
			note=None,
			is_break=0,
		)
		self.assertTrue(billable_row_missing_invoice_reference(log))

		log.note = "plain note"
		self.assertTrue(billable_row_missing_invoice_reference(log))

		log.note = "+invoice note"
		self.assertFalse(billable_row_missing_invoice_reference(log))

		log.note = "+ab"
		self.assertTrue(billable_row_missing_invoice_reference(log))

		log.note = None
		log.key = "KEY-1"
		self.assertFalse(billable_row_missing_invoice_reference(log))

		log.key = None
		log.task = "TASK-1"
		self.assertFalse(billable_row_missing_invoice_reference(log))

		log.task = None
		log.billable = "0%"
		self.assertFalse(billable_row_missing_invoice_reference(log))

		log.billable = "50%"
		log.is_break = 1
		self.assertFalse(billable_row_missing_invoice_reference(log))

	def test_task_not_in_project(self):
		self.assertFalse(task_not_in_project(None, "Project A"))

		with patch(
			"working_time.working_time.doctype.working_time.working_time.frappe.db.get_value",
			return_value="Project B",
		):
			self.assertTrue(task_not_in_project("TASK-1", "Project A"))
			self.assertFalse(task_not_in_project("TASK-1", "Project B"))
			self.assertTrue(task_not_in_project("TASK-1", None))

		with patch(
			"working_time.working_time.doctype.working_time.working_time.frappe.db.get_value",
			return_value=None,
		):
			self.assertFalse(task_not_in_project("TASK-1", "Project A"))

	def test_get_description_without_issue_tracker(self):
		self.assertEqual(get_description(key="KEY-1"), "KEY-1")
		self.assertEqual(get_description(key="KEY-1", note="extra"), "KEY-1:\n\nextra")
		self.assertEqual(get_description(note="note"), "note")
		self.assertEqual(get_description(), "-")

	def test_get_description_with_task(self):
		with patch(
			"working_time.timesheet_utils.frappe.db.get_value",
			return_value="Fix login",
		):
			self.assertEqual(get_description(task="TASK-1"), "Fix login (TASK-1)")
			self.assertEqual(
				get_description(task="TASK-1", note="extra"),
				"Fix login (TASK-1):\n\nextra",
			)

	def test_get_description_falls_back_to_task_name(self):
		with patch(
			"working_time.timesheet_utils.frappe.db.get_value",
			return_value=None,
		):
			self.assertEqual(get_description(task="TASK-1"), "TASK-1")

	def test_task_and_issue_key_are_exclusive(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"task": "TASK-1",
					"key": "KEY-1",
					"billable": "100%",
				},
			]
		)
		working_time.before_validate()
		self.assertRaises(frappe.ValidationError, working_time.validate)

	def test_paid_break_totals(self):
		working_time = self.get_working_time(
			[
				{"from_time": "09:00:00", "to_time": "12:00:00", "is_break": 0},
				{
					"from_time": "12:00:00",
					"to_time": "12:30:00",
					"is_break": 1,
					"is_paid_break": 1,
				},
				{"from_time": "12:30:00", "to_time": "13:00:00", "is_break": 1},
				{"from_time": "13:00:00", "to_time": "17:00:00", "is_break": 0},
			]
		)

		working_time.before_validate()

		self.assertEqual(working_time.productive_time, 7 * 60 * 60)
		self.assertEqual(working_time.paid_break_time, 30 * 60)
		self.assertEqual(working_time.break_time, 60 * 60)
		self.assertEqual(working_time.working_time, 7.5 * 60 * 60)

	def test_non_break_clears_paid_break_flag(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"is_paid_break": 1,
				}
			]
		)

		working_time.before_validate()

		self.assertEqual(working_time.time_logs[0].is_paid_break, 0)
		self.assertEqual(working_time.productive_time, 60 * 60)
		self.assertEqual(working_time.paid_break_time, 0)

	def test_max_working_time_policy_uses_productive_time(self):
		policy = _dict({"max_productive_time_per_day": 8 * 60 * 60})
		working_time = self.get_working_time(
			[
				{"from_time": "09:00:00", "to_time": "17:00:00", "is_break": 0},
				{
					"from_time": "17:00:00",
					"to_time": "18:00:00",
					"is_break": 1,
					"is_paid_break": 1,
				},
			]
		)
		working_time.before_validate()

		self.assertEqual(working_time.productive_time, 8 * 60 * 60)
		self.assertEqual(working_time.working_time, 9 * 60 * 60)
		working_time.validate_max_working_time(policy)

		over_limit = self.get_working_time(
			[
				{"from_time": "09:00:00", "to_time": "17:15:00", "is_break": 0},
			]
		)
		over_limit.before_validate()

		self.assertRaises(frappe.ValidationError, over_limit.validate_max_working_time, policy)

	def test_mandatory_breaks_policy_uses_productive_time(self):
		policy = _dict(
			{"mandatory_breaks": [_dict({"work_threshold": 6 * 60 * 60, "required_break_minutes": 30 * 60})]}
		)
		working_time = self.get_working_time(
			[
				{"from_time": "09:00:00", "to_time": "14:45:00", "is_break": 0},
				{
					"from_time": "14:45:00",
					"to_time": "15:05:00",
					"is_break": 1,
					"is_paid_break": 1,
				},
			]
		)
		working_time.before_validate()

		self.assertEqual(working_time.productive_time, 5.75 * 60 * 60)
		self.assertEqual(working_time.working_time, (5.75 * 60 * 60) + (20 * 60))
		working_time.validate_mandatory_breaks(policy)

		missing_break = self.get_working_time(
			[
				{"from_time": "09:00:00", "to_time": "15:00:00", "is_break": 0},
				{
					"from_time": "15:00:00",
					"to_time": "15:20:00",
					"is_break": 1,
					"is_paid_break": 1,
				},
			]
		)
		missing_break.before_validate()

		self.assertRaises(frappe.ValidationError, missing_break.validate_mandatory_breaks, policy)

	def test_external_note_minimum_length_on_billable_row(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"billable": "100%",
				},
			]
		)
		working_time.before_validate()
		self.assertRaises(frappe.ValidationError, working_time.validate)

		working_time.time_logs[0].note = "+"
		self.assertRaises(frappe.ValidationError, working_time.validate)

		working_time.time_logs[0].note = "+xy"
		self.assertRaises(frappe.ValidationError, working_time.validate)

		working_time.time_logs[0].note = "+abc"
		working_time.validate()

	def test_note_not_required_for_breaks(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "12:00:00",
					"to_time": "12:30:00",
					"is_break": 1,
				},
			]
		)
		working_time.before_validate()
		working_time.validate()

	def test_note_optional_with_task(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"task": "TASK-1",
					"billable": "0%",
				},
			]
		)
		working_time.before_validate()
		working_time.validate()

	def test_note_optional_with_issue_key(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"key": "KEY-1",
					"billable": "0%",
				},
			]
		)
		working_time.before_validate()
		working_time.validate()

	def test_warn_about_issue_key_without_issue_tracker(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"key": "KEY-1",
					"billable": "0%",
				},
			]
		)
		working_time.before_validate()

		with patch("frappe.db.get_value", return_value=None), patch("frappe.msgprint") as msgprint:
			working_time.validate()
		msgprint.assert_called_once()

		def get_issue_tracker(doctype, *args, **kwargs):
			return "example.atlassian.net" if doctype == "Project" else None

		working_time.time_logs[0].issue_tracker = None
		with (
			patch("frappe.db.get_value", side_effect=get_issue_tracker),
			patch("frappe.msgprint") as msgprint,
		):
			working_time.validate()
		msgprint.assert_not_called()

	def test_billable_row_optional_with_task(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"task": "TASK-1",
					"billable": "100%",
				},
			]
		)
		working_time.before_validate()
		working_time.validate()

	def test_billable_row_requires_task_issue_key_or_external_note(self):
		working_time = self.get_working_time(
			[
				{
					"from_time": "09:00:00",
					"to_time": "10:00:00",
					"is_break": 0,
					"project": "Project A",
					"billable": "100%",
				},
			]
		)
		working_time.before_validate()
		self.assertRaises(frappe.ValidationError, working_time.validate)

		working_time.time_logs[0].note = "internal note"
		self.assertRaises(frappe.ValidationError, working_time.validate)

		working_time.time_logs[0].note = "+invoice note"
		working_time.validate()
