# Copyright (c) 2023, ALYF GmbH and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils.password import Auth

from working_time.issue_utils import get_issue_url
from working_time.patches import rename_jira_site_to_issue_tracker

COMPANY = "_Test Company 1"
DATE = "2026-05-15"
OLD_TRACKER = "old-tracker.example.com"
NEW_TRACKER = "new-tracker.example.com"


class IntegrationTestIssueTracker(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		for site_url in (OLD_TRACKER, NEW_TRACKER):
			frappe.get_doc(
				{
					"doctype": "Issue Tracker",
					"type": "Jira",
					"site_url": site_url,
					"username": "bot",
					"api_token": "secret",
				}
			).insert()

	def setUp(self):
		super().setUp()
		self.project = (
			frappe.get_doc(
				{
					"doctype": "Project",
					"project_name": frappe.generate_hash(length=10),
					"company": COMPANY,
					"issue_tracker": OLD_TRACKER,
				}
			)
			.insert()
			.name
		)

	def get_freelancer_time(self):
		return frappe.get_doc(
			{
				"doctype": "Freelancer Time",
				"from_date": DATE,
				"to_date": DATE,
				"time_logs": [
					{"date": DATE, "project": self.project, "duration": 3600, "issue_key": "ABC-1"},
				],
			}
		)

	def test_get_issue_url(self):
		self.assertEqual(get_issue_url(OLD_TRACKER, "ABC-1"), f"https://{OLD_TRACKER}/browse/ABC-1")
		self.assertIsNone(get_issue_url(OLD_TRACKER, None))
		self.assertIsNone(get_issue_url(None, "ABC-1"))

	def test_rename_patch_keeps_api_token(self):
		frappe.qb.update(Auth).set(Auth.doctype, "Jira Site").where(
			(Auth.doctype == "Issue Tracker") & (Auth.name == OLD_TRACKER)
		).run()

		rename_jira_site_to_issue_tracker.execute()

		tracker = frappe.get_doc("Issue Tracker", OLD_TRACKER)
		self.assertEqual(tracker.get_password("api_token"), "secret")

	def test_log_with_key_gets_issue_tracker_of_project(self):
		freelancer_time = self.get_freelancer_time()
		freelancer_time.append(
			"time_logs", {"date": DATE, "project": self.project, "duration": 3600, "note": "+invoice note"}
		)
		freelancer_time.insert()

		self.assertEqual(freelancer_time.time_logs[0].issue_tracker, OLD_TRACKER)
		self.assertIsNone(freelancer_time.time_logs[1].issue_tracker)

	def test_working_time_log_with_key_gets_issue_tracker_of_project(self):
		working_time = frappe.get_doc(
			{
				"doctype": "Working Time",
				"employee": "Test Employee",
				"date": DATE,
				"time_logs": [
					{
						"from_time": "09:00:00",
						"to_time": "10:00:00",
						"project": self.project,
						"key": "ABC-1",
						"billable": "100%",
					},
				],
			}
		)
		working_time.before_validate()
		working_time.validate()

		self.assertEqual(working_time.time_logs[0].issue_tracker, OLD_TRACKER)

	def test_log_keeps_issue_tracker_after_project_changes_tracker(self):
		freelancer_time = self.get_freelancer_time().insert()
		frappe.db.set_value("Project", self.project, "issue_tracker", NEW_TRACKER)

		freelancer_time.save()
		amended = frappe.copy_doc(freelancer_time)
		amended.insert()

		self.assertEqual(freelancer_time.time_logs[0].issue_tracker, OLD_TRACKER)
		self.assertEqual(amended.time_logs[0].issue_tracker, OLD_TRACKER)

	@patch("working_time.issue_utils.JiraClient.get_issue_summary", return_value="Fix login")
	def test_timesheet_uses_issue_tracker_of_log(self, get_issue_summary):
		freelancer_time = self.get_freelancer_time().insert()
		frappe.db.set_value("Project", self.project, "issue_tracker", NEW_TRACKER)

		freelancer_time.create_timesheets()

		timesheet = frappe.get_last_doc("Timesheet", filters={"freelancer_time": freelancer_time.name})
		self.assertEqual(timesheet.time_logs[0].issue_url, f"https://{OLD_TRACKER}/browse/ABC-1")
		self.assertEqual(timesheet.time_logs[0].description, "Fix login (ABC-1)")
		get_issue_summary.assert_called_once_with("ABC-1")
