import frappe


def execute():
	"""Rename the DocType before the model sync, so that the sync keeps its records."""
	if frappe.db.exists("DocType", "Jira Site"):
		frappe.rename_doc("DocType", "Jira Site", "Issue Tracker", force=True)
