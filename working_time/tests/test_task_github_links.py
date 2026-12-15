# Copyright (c) 2026, ALYF GmbH and Contributors
"""A **Task** shows the GitHub issues and pull requests that mention its name."""

from unittest.mock import MagicMock, patch

import frappe
from frappe.tests import IntegrationTestCase

from working_time.task import get_github_links

COMPANY = "_Test Company 1"
REPOSITORY = "github.com/example-org/task-links"


class IntegrationTestTaskGitHubLinks(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.get_doc({"doctype": "Issue Tracker", "type": "GitHub", "site_url": REPOSITORY}).insert()
		cls.project = frappe.get_doc(
			{
				"doctype": "Project",
				"project_name": frappe.generate_hash(length=10),
				"company": COMPANY,
				"code_repository": REPOSITORY,
			}
		).insert()
		cls.task = frappe.get_doc({"doctype": "Task", "subject": "Fix login", "project": cls.project.name}).insert()

	def setUp(self):
		super().setUp()
		frappe.cache.delete_value(f"working_time:github_search:example-org/task-links:{self.task.name}")

	def fake_search(self, method, url, headers, timeout, params):
		self.assertEqual(url, "https://api.github.com/search/issues")
		self.assertEqual(params["q"], f'repo:example-org/task-links "{self.task.name}"')
		items = [
			{"title": "Login fails", "html_url": "https://github.com/i/1", "state": "open"},
			{
				"title": "Fix login",
				"html_url": "https://github.com/p/2",
				"state": "closed",
				"pull_request": {"merged_at": "2026-12-15T12:00:00Z"},
			},
			{
				"title": "Try another fix",
				"html_url": "https://github.com/p/3",
				"state": "closed",
				"pull_request": {"merged_at": None},
			},
		]
		return MagicMock(json=MagicMock(return_value={"items": items}))

	@patch("working_time.github_client.get_installation_token", return_value="installation-token")
	def test_links_with_state_from_search(self, get_installation_token):
		with patch("working_time.github_client.requests.request", side_effect=self.fake_search) as request:
			links = get_github_links(self.task.name)
			# The second lookup uses the cached search result.
			get_github_links(self.task.name)

		self.assertEqual(
			links,
			[
				{"title": "Login fails", "url": "https://github.com/i/1", "state": "open"},
				{"title": "Fix login", "url": "https://github.com/p/2", "state": "merged"},
				{"title": "Try another fix", "url": "https://github.com/p/3", "state": "closed"},
			],
		)
		request.assert_called_once()
		get_installation_token.assert_called_once_with("example-org/task-links")

	def get_task(self, **project_fields) -> str:
		project = frappe.get_doc(
			{
				"doctype": "Project",
				"project_name": frappe.generate_hash(length=10),
				"company": COMPANY,
				**project_fields,
			}
		).insert()
		return frappe.get_doc({"doctype": "Task", "subject": "Other", "project": project.name}).insert().name

	@patch("working_time.github_client.search_issues", return_value=[])
	def test_falls_back_to_github_issue_tracker(self, search_issues):
		task = self.get_task(issue_tracker=REPOSITORY)

		get_github_links(task)

		search_issues.assert_called_once_with("example-org/task-links", task)

	@patch("working_time.github_client.search_issues")
	def test_no_links_without_github_repository(self, search_issues):
		jira_tracker = frappe.get_doc(
			{
				"doctype": "Issue Tracker",
				"type": "Jira",
				"site_url": "task-links.atlassian.net",
				"username": "bot",
				"api_token": "secret",
			}
		).insert()

		self.assertEqual(get_github_links(self.get_task()), [])
		self.assertEqual(get_github_links(self.get_task(issue_tracker=jira_tracker.name)), [])
		search_issues.assert_not_called()

	def test_needs_read_permission_on_task(self):
		frappe.set_user("Guest")
		self.addCleanup(frappe.set_user, "Administrator")

		with patch("working_time.github_client.requests.request") as request:
			self.assertRaises(frappe.PermissionError, get_github_links, self.task.name)

		request.assert_not_called()
