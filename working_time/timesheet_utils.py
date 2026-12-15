# Copyright (c) 2023, ALYF GmbH and contributors
# For license information, please see license.txt

import frappe

from working_time.issue_utils import get_issue_title


def get_task_description(task: str) -> str:
	subject = frappe.db.get_value("Task", task, "subject")

	return f"{subject} ({task})" if subject else task


def get_description(*, task=None, issue_tracker=None, key=None, note=None):
	if task:
		description = get_task_description(task)
	elif key and issue_tracker:
		description = f"{get_issue_title(issue_tracker, key)} ({key})"
	elif key:
		description = key
	else:
		description = note or "-"

	if (task or key) and note:
		description += f":\n\n{note}"

	return description.strip()
