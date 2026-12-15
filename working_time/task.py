# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

import frappe

from working_time import github_client
from working_time.issue_utils import get_github_repository


@frappe.whitelist()
def get_github_links(task: str) -> list[dict]:
	"""Return the GitHub issues and pull requests that mention the task.

	The repository is the `code_repository` of the task's project.
	"""
	frappe.has_permission("Task", "read", task, throw=True)

	project = frappe.db.get_value("Task", task, "project")
	code_repository = frappe.db.get_value("Project", project, "code_repository") if project else None
	if not code_repository:
		return []

	return github_client.search_issues(get_github_repository(code_repository), task)
