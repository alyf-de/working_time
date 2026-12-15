# Copyright (c) 2024, ALYF GmbH and contributors
# For license information, please see license.txt
from datetime import date, timedelta
from typing import TYPE_CHECKING

import frappe
from babel.dates import format_date
from frappe import _
from frappe.utils.data import flt, format_duration, getdate

from working_time.expected_working_time import get_expected_working_time

if TYPE_CHECKING:
	from erpnext.setup.doctype.employee.employee import Employee

HOUR = 60 * 60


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

	# The balance starts after the last correction, so we need the days from there on
	opening_correction = get_opening_correction(employee, from_date)
	calculation_start = opening_correction.date + timedelta(days=1) if opening_correction else from_date
	expected_days = get_expected_working_time(employee, calculation_start, to_date, daily_working_hours)
	actual_by_date = get_actual_working_time(employee, calculation_start, to_date, "working_time")

	data = list(get_data(expected_days, actual_by_date, from_date))
	message, report_summary = get_balance_summary(
		employee, opening_correction, expected_days, actual_by_date, from_date, to_date
	)

	return get_columns(), data, message, None, report_summary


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


def get_data(expected_days: dict, actual_by_date: dict, from_date: date):
	for current_date, day in expected_days.items():
		if current_date < from_date:
			continue

		actual_working_time = actual_by_date.get(current_date, 0)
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


def get_actual_working_time(
	employee: str, from_date: date, to_date: date, fieldname: str
) -> dict[date, float]:
	"""Return the total of `fieldname` of submitted **Working Time** for each date."""
	return dict(
		frappe.get_list(
			"Working Time",
			filters={"employee": employee, "date": ("between", (from_date, to_date)), "docstatus": 1},
			fields=["date", {"SUM": fieldname, "as": "total"}],
			group_by="date",
			as_list=True,
		)
	)


def get_opening_correction(employee: str, from_date: date):
	"""Return the last submitted **Flexitime Correction** before `from_date`.

	`execute` checks the permission to read the employee, so we don't check it again here.
	"""
	corrections = frappe.get_all(
		"Flexitime Correction",
		filters={"employee": employee, "date": ("<", from_date), "docstatus": 1},
		fields=["date", "balance"],
		order_by="date desc",
		limit=1,
	)
	return corrections[0] if corrections else None


def get_balance_summary(
	employee: str,
	opening_correction,
	expected_days: dict,
	actual_by_date: dict,
	from_date: date,
	to_date: date,
):
	"""Return a hint and the report summary with opening balance, change and closing balance.

	The balance starts at the last correction before `from_date` and adds the daily differences.
	A correction in the range sets the balance at the end of its date.
	"""
	if not opening_correction:
		return (
			_(
				"To see the flexitime balance, create a Flexitime Correction with the balance at a date before the From Date."
			),
			None,
		)

	missing_contract_date = next(
		(day for day, values in expected_days.items() if not values.has_contract), None
	)
	if missing_contract_date:
		return (
			_(
				"No employment contract covers {0}. The flexitime balance needs a contract on each day after the last Flexitime Correction."
			).format(frappe.format(missing_contract_date, "Date")),
			None,
		)

	balance_by_date = dict(
		frappe.get_all(
			"Flexitime Correction",
			filters=[
				["employee", "=", employee],
				["date", ">", opening_correction.date],
				["date", "<=", to_date],
				["docstatus", "=", 1],
			],
			fields=["date", "balance"],
			as_list=True,
		)
	)

	balance = opening_correction.balance * HOUR
	opening_balance = balance
	for current_date, day in expected_days.items():
		if current_date == from_date:
			opening_balance = balance

		balance += actual_by_date.get(current_date, 0) - day.expected_working_time
		if current_date in balance_by_date:
			balance = balance_by_date[current_date] * HOUR

	return None, [
		get_summary_item(_("Opening Balance", context="Flexitime"), opening_balance),
		get_summary_item(_("Change", context="Flexitime"), balance - opening_balance),
		get_summary_item(_("Closing Balance", context="Flexitime"), balance),
	]


def get_summary_item(label: str, seconds: float) -> dict:
	"""Return a summary item that shows the duration in hours and minutes, like "-12h 30m".

	The report summary formats a "Duration" without the options `hide_days` and `hide_seconds`,
	so we format it here.
	"""
	seconds_in_full_minutes = round(seconds / 60) * 60
	return {
		"label": label,
		"value": format_duration(seconds_in_full_minutes, hide_days=True) or "0m",
		"datatype": "Data",
		"indicator": "Green" if seconds_in_full_minutes >= 0 else "Red",
	}
