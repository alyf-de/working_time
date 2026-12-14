# Copyright (c) 2024, ALYF GmbH and contributors
# For license information, please see license.txt
from typing import TYPE_CHECKING

import frappe
from babel.dates import format_date
from frappe import _
from frappe.utils.data import flt, getdate

from working_time.expected_working_time import get_expected_working_time

if TYPE_CHECKING:
	from erpnext.setup.doctype.employee.employee import Employee


def execute(filters):
	employee = filters.get("employee")
	from_date = getdate(filters.get("from_date"))
	to_date = getdate(filters.get("to_date"))
	daily_working_hours = flt(filters.get("daily_working_hours"))

	# check permissions
	employee_doc: Employee = frappe.get_doc("Employee", employee)
	frappe.has_permission("Employee", "read", employee_doc, throw=True)
	frappe.has_permission("Working Time", "read", throw=True)

	if employee_doc.date_of_joining:
		from_date = max(from_date, employee_doc.date_of_joining)

	if employee_doc.relieving_date:
		to_date = min(to_date, employee_doc.relieving_date)

	return get_columns(), list(get_data(employee, from_date, to_date, daily_working_hours, "working_time"))


def get_columns():
	return [
		{"fieldname": "date", "label": _("Date"), "fieldtype": "Date", "width": 100},
		{
			"fieldname": "weekday",
			"label": _("Weekday"),
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "on_leave",
			"label": _("On Leave"),
			"fieldtype": "Check",
			"width": 100,
		},
		{
			"fieldname": "is_holiday",
			"label": _("Is Holiday"),
			"fieldtype": "Check",
			"width": 100,
		},
		{
			"fieldname": "expected_working_time",
			"label": _("Expected Working Time"),
			"fieldtype": "Duration",
			"width": 200,
			"hide_days": 1,
			"hide_seconds": 1,
		},
		{
			"fieldname": "actual_working_time",
			"label": _("Actual Working Time"),
			"fieldtype": "Duration",
			"width": 200,
			"hide_days": 1,
			"hide_seconds": 1,
		},
		{
			"fieldname": "difference",
			"label": _("Difference"),
			"fieldtype": "Duration",
			"width": 100,
			"hide_days": 1,
			"hide_seconds": 1,
		},
		{
			"fieldname": "not_plausible",
			"label": _("Not Plausible"),
			"fieldtype": "Check",
			"width": 150,
		},
	]


def get_data(employee, from_date, to_date, daily_working_hours, fieldname):
	expected_days = get_expected_working_time(employee, from_date, to_date, daily_working_hours)
	for current_date, day in expected_days.items():
		actual_working_time = (
			frappe.get_list(
				"Working Time",
				filters={"employee": employee, "date": current_date, "docstatus": 1},
				fields=[{"SUM": fieldname, "as": "total"}],
				as_list=True,
			)[0][0]
			or 0
		)

		weekday = format_date(current_date, format="EEE", locale=frappe.local.lang)

		yield (
			current_date,
			weekday,
			int(day.on_leave),
			int(day.is_holiday),
			day.expected_working_time,
			actual_working_time,
			actual_working_time - day.expected_working_time,
			int(day.is_working_day and not actual_working_time),
		)
