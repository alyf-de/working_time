# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

"""Look up issues in the tracker of a time log.

To support a new tracker, add an option to the `type` field of
**Issue Tracker** and one branch to each function below.
"""

import frappe
from frappe import _

from working_time import github_client
from working_time.jira_client import JiraClient


def get_issue_url(issue_tracker: str | None, key: str | None) -> str | None:
	if not issue_tracker or not key:
		return None

	tracker_type = frappe.db.get_value("Issue Tracker", issue_tracker, "type")
	if tracker_type == "Jira":
		return f"https://{issue_tracker}/browse/{key}"
	if tracker_type == "GitHub":
		# GitHub redirects this URL to the pull request, if the number is one.
		return f"https://{issue_tracker}/issues/{key}"

	throw_unsupported_type(tracker_type)


def get_issue_title(issue_tracker: str, key: str) -> str:
	tracker = frappe.get_doc("Issue Tracker", issue_tracker)
	if tracker.type == "Jira":
		return JiraClient(tracker).get_issue_summary(key)
	if tracker.type == "GitHub":
		return github_client.get_issue_title(get_github_repository(tracker.name), key)

	throw_unsupported_type(tracker.type)


def throw_unsupported_type(tracker_type: str | None):
	frappe.throw(_("Issue Tracker type {0} is not supported.").format(frappe.bold(tracker_type)))


def get_github_repository(issue_tracker: str) -> str:
	"""Return "owner/repo" for an Issue Tracker named "github.com/owner/repo"."""
	return issue_tracker.removeprefix("github.com/")
