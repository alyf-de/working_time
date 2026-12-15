import frappe
from frappe.model.utils.rename_field import rename_field

from working_time.install import make_custom_fields


def execute():
	frappe.db.set_value("Issue Tracker", {"type": ("is", "not set")}, "type", "Jira", update_modified=False)

	make_custom_fields()
	rename_custom_field("Project", "jira_site", "issue_tracker")
	rename_custom_field("Timesheet Detail", "jira_issue_url", "issue_url")
	frappe.delete_doc_if_exists("Custom Field", "Project-jira_section")
	frappe.delete_doc_if_exists("Custom Field", "Timesheet Detail-jira_section")

	set_issue_tracker_from_project("Working Time Log", "key")
	set_issue_tracker_from_project("Freelancer Time Log", "issue_key")


def rename_custom_field(doctype: str, old_fieldname: str, new_fieldname: str):
	"""Copy the values to the new custom field, then delete the old one."""
	rename_field(doctype, old_fieldname, new_fieldname)
	frappe.delete_doc_if_exists("Custom Field", f"{doctype}-{old_fieldname}")


def set_issue_tracker_from_project(log_doctype: str, key_fieldname: str):
	projects = frappe.get_all(
		"Project", filters={"issue_tracker": ("is", "set")}, fields=["name", "issue_tracker"]
	)
	for project in projects:
		frappe.db.set_value(
			log_doctype,
			{"project": project.name, key_fieldname: ("is", "set"), "issue_tracker": ("is", "not set")},
			"issue_tracker",
			project.issue_tracker,
			update_modified=False,
		)
