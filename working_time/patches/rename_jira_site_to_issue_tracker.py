import frappe
from frappe.utils.password import Auth


def execute():
	"""Rename the DocType before the model sync, so that the sync keeps its records."""
	if frappe.db.exists("DocType", "Jira Site"):
		frappe.rename_doc("DocType", "Jira Site", "Issue Tracker", force=True)

	# `rename_doc` does not move the passwords of the records, such as the API tokens.
	frappe.qb.update(Auth).set(Auth.doctype, "Issue Tracker").where(Auth.doctype == "Jira Site").run()
