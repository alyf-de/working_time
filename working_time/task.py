# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

import frappe

from working_time import github_client
from working_time.issue_utils import get_github_repository


@frappe.whitelist()
def get_github_links(task: str) -> list[dict]:
	"""Return the GitHub issues and pull requests that mention the task."""
	frappe.has_permission("Task", "read", task, throw=True)

	project = frappe.db.get_value("Task", task, "project")
	code_repository = get_code_repository(project) if project else None
	if not code_repository:
		return []

	return github_client.search_issues(get_github_repository(code_repository), task)


def get_code_repository(project: str) -> str | None:
	"""Return the `code_repository` of the project.

	If it is empty, return the `issue_tracker`, if that is on GitHub.
	"""
	code_repository, issue_tracker = frappe.db.get_value(
		"Project", project, ["code_repository", "issue_tracker"]
	)
	if code_repository:
		return code_repository

	if issue_tracker and frappe.db.get_value("Issue Tracker", issue_tracker, "type") == "GitHub":
		return issue_tracker

	return None
