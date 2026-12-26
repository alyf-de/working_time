# Copyright (c) 2023, ALYF GmbH and Contributors
# See license.txt

from unittest.mock import MagicMock, patch

import frappe
import jwt
import responses
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from frappe.tests import IntegrationTestCase
from frappe.utils.password import Auth

from working_time.issue_utils import get_issue_title, get_issue_url
from working_time.patches import rename_jira_site_to_issue_tracker

COMPANY = "_Test Company 1"
DATE = "2026-05-15"
OLD_TRACKER = "old-tracker.example.com"
NEW_TRACKER = "new-tracker.example.com"
GITHUB_TRACKER = "github.com/example-org/example-repo"
GITHUB_APP_ID = "12345"
JIRA_CLOUD_ID = "11111111-2222-3333-4444-555555555555"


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
		frappe.cache.delete_value(f"working_time:jira_cloud_id:{OLD_TRACKER}")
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

	@patch("working_time.jira_client.get_cloud_id", return_value=JIRA_CLOUD_ID)
	@patch("working_time.issue_utils.JiraClient.get_issue_summary", return_value="Fix login")
	def test_timesheet_uses_issue_tracker_of_log(self, get_issue_summary, get_cloud_id):
		freelancer_time = self.get_freelancer_time().insert()
		frappe.db.set_value("Project", self.project, "issue_tracker", NEW_TRACKER)

		freelancer_time.create_timesheets()

		timesheet = frappe.get_last_doc("Timesheet", filters={"freelancer_time": freelancer_time.name})
		self.assertEqual(timesheet.time_logs[0].issue_url, f"https://{OLD_TRACKER}/browse/ABC-1")
		self.assertEqual(timesheet.time_logs[0].description, "Fix login (ABC-1)")
		get_issue_summary.assert_called_once_with("ABC-1")
		get_cloud_id.assert_called_once_with(OLD_TRACKER)

	@responses.activate
	def test_jira_title_comes_from_api_gateway(self):
		# An API token with scopes does not work on the site URL.
		tenant_info_url = f"https://{OLD_TRACKER}/_edge/tenant_info"
		issue_url = f"https://api.atlassian.com/ex/jira/{JIRA_CLOUD_ID}/rest/api/2/issue/ABC-1"
		responses.get(tenant_info_url, json={"cloudId": JIRA_CLOUD_ID})
		responses.get(issue_url, json={"fields": {"summary": "Fix login"}})

		self.assertEqual(get_issue_title(OLD_TRACKER, "ABC-1"), "Fix login")
		self.assertEqual(get_issue_title(OLD_TRACKER, "ABC-1"), "Fix login")

		# The second lookup uses the cached cloud ID.
		responses.assert_call_count(tenant_info_url, 1)
		responses.assert_call_count(f"{issue_url}?fields=summary", 2)

	@responses.activate
	def test_cloud_id_lookup_failure_is_a_validation_error(self):
		responses.get(f"https://{OLD_TRACKER}/_edge/tenant_info", status=404)

		self.assertRaises(frappe.ValidationError, get_issue_title, OLD_TRACKER, "ABC-1")

	@responses.activate
	@patch("working_time.jira_client.get_cloud_id", return_value=JIRA_CLOUD_ID)
	def test_issue_key_must_be_a_jira_key(self, get_cloud_id):
		other_site = "../../../../../other-cloud-id/rest/api/2/issue/ABC-1"
		for key in (other_site, "ABC-1/../ABC-2", "ABC-1?expand=names", "ABC"):
			self.assertRaises(frappe.ValidationError, get_issue_title, OLD_TRACKER, key)

		self.assertEqual(len(responses.calls), 0)

	@responses.activate
	@patch("working_time.jira_client.get_cloud_id", return_value=JIRA_CLOUD_ID)
	def test_issue_key_can_be_a_numeric_jira_id(self, get_cloud_id):
		responses.get(
			f"https://api.atlassian.com/ex/jira/{JIRA_CLOUD_ID}/rest/api/2/issue/10001",
			json={"fields": {"summary": "Fix login"}},
		)

		self.assertEqual(get_issue_title(OLD_TRACKER, "10001"), "Fix login")


class IntegrationTestGitHubIssueTracker(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.get_doc({"doctype": "Issue Tracker", "type": "GitHub", "site_url": GITHUB_TRACKER}).insert()

		cls.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
		settings = frappe.get_single("Working Time Settings")
		settings.github_app_id = GITHUB_APP_ID
		# A browser removes the line breaks when the key is pasted into a password field.
		settings.github_private_key = (
			cls.private_key.private_bytes(
				serialization.Encoding.PEM,
				serialization.PrivateFormat.PKCS8,
				serialization.NoEncryption(),
			)
			.decode()
			.replace("\n", "")
		)
		settings.save()

	def setUp(self):
		super().setUp()
		frappe.cache.delete_value("working_time:github_installation_token:example-org")

	def fake_github(self, method, url, headers, timeout, params):
		path = url.removeprefix("https://api.github.com")
		token = headers["Authorization"].removeprefix("Bearer ")
		if path == "/repos/example-org/example-repo/installation":
			claims = jwt.decode(token, self.private_key.public_key(), algorithms=["RS256"])
			self.assertEqual(claims["iss"], GITHUB_APP_ID)
			body = {"id": 42}
		elif path == "/app/installations/42/access_tokens":
			self.assertEqual(method, "POST")
			body = {"token": "installation-token"}
		elif path == "/repos/example-org/example-repo/issues/123":
			self.assertEqual(token, "installation-token")
			body = {"title": "Fix login"}

		return MagicMock(json=MagicMock(return_value=body))

	def test_site_url_must_be_a_repository(self):
		tracker = frappe.get_doc(
			{"doctype": "Issue Tracker", "type": "GitHub", "site_url": "https://github.com/example-org"}
		)
		self.assertRaises(frappe.ValidationError, tracker.insert)

	def test_issue_key_must_be_a_number(self):
		with patch("working_time.github_client.requests.request", side_effect=self.fake_github) as request:
			for key in ("../../other-repo/issues/1", "0", "#123", "12a"):
				self.assertRaises(frappe.ValidationError, get_issue_title, GITHUB_TRACKER, key)

		request.assert_not_called()

	def test_get_issue_url(self):
		self.assertEqual(get_issue_url(GITHUB_TRACKER, "123"), f"https://{GITHUB_TRACKER}/issues/123")

	def test_timesheet_gets_title_and_url_from_github(self):
		project = frappe.get_doc(
			{
				"doctype": "Project",
				"project_name": frappe.generate_hash(length=10),
				"company": COMPANY,
				"issue_tracker": GITHUB_TRACKER,
			}
		).insert()
		freelancer_time = frappe.get_doc(
			{
				"doctype": "Freelancer Time",
				"from_date": DATE,
				"to_date": DATE,
				"time_logs": [
					{"date": DATE, "project": project.name, "duration": 3600, "issue_key": "123"},
				],
			}
		).insert()

		with patch("working_time.github_client.requests.request", side_effect=self.fake_github) as request:
			freelancer_time.create_timesheets()
			get_issue_title(GITHUB_TRACKER, "123")

		timesheet = frappe.get_last_doc("Timesheet", filters={"freelancer_time": freelancer_time.name})
		self.assertEqual(timesheet.time_logs[0].issue_url, f"https://{GITHUB_TRACKER}/issues/123")
		self.assertEqual(timesheet.time_logs[0].description, "Fix login (123)")
		# The second lookup uses the cached installation token.
		requested_paths = [call.args[1] for call in request.call_args_list]
		self.assertEqual(
			requested_paths.count("https://api.github.com/app/installations/42/access_tokens"), 1
		)
