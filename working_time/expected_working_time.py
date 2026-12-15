# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt
from datetime import date, timedelta

import frappe
from hrms.utils.holiday_list import get_holiday_dates_between_range


def get_expected_working_time(
	employee: str, from_date: date, to_date: date, hours_per_day: float = 0
) -> dict[date, frappe._dict]:
	"""Return the expected working time in seconds for each date, with the reasons for it.

	Another app can give the working time of each date with the hook `working_time_per_day`
	(for example from an employment contract). On dates that it does not cover, Monday to Friday
	are working days with `hours_per_day`. Holidays and leave have no expected working time.
	A half day of leave halves it. Leave of a type with "Deduct from Flexitime" keeps the
	scheduled time, so that it reduces the flexitime balance.
	"""
	contract_time = get_contract_working_time(employee, from_date, to_date)
	holidays = set(
		get_holiday_dates_between_range(employee, from_date, to_date, raise_exception_for_holiday_list=False)
	)
	attendance_by_date = {
		attendance.attendance_date: attendance
		for attendance in frappe.get_all(
			"Attendance",
			filters={
				"employee": employee,
				"attendance_date": ("between", (from_date, to_date)),
				"docstatus": 1,
			},
			fields=["attendance_date", "status", "leave_type"],
		)
	}
	deducting_leave_types = set(
		frappe.get_all("Leave Type", filters={"deduct_from_flexitime": 1}, pluck="name")
	)

	days = {}
	for offset in range((to_date - from_date).days + 1):
		current_date = from_date + timedelta(days=offset)
		attendance = attendance_by_date.get(current_date)
		on_leave = bool(attendance and attendance.status == "On Leave")
		half_day = bool(attendance and attendance.status == "Half Day" and attendance.leave_type)
		deducts_from_flexitime = bool(attendance and attendance.leave_type in deducting_leave_types)
		is_holiday = current_date in holidays
		has_contract = current_date in contract_time

		if has_contract:
			scheduled_time = contract_time[current_date]
			is_scheduled = scheduled_time > 0
		else:
			is_scheduled = current_date.isoweekday() <= 5
			scheduled_time = hours_per_day * 60 * 60 if is_scheduled else 0

		if is_holiday:
			expected_working_time = 0
		elif deducts_from_flexitime:
			expected_working_time = scheduled_time
		elif on_leave:
			expected_working_time = 0
		elif half_day:
			expected_working_time = scheduled_time / 2
		else:
			expected_working_time = scheduled_time

		days[current_date] = frappe._dict(
			on_leave=on_leave,
			is_holiday=is_holiday,
			has_contract=has_contract,
			is_working_day=is_scheduled and not on_leave and not is_holiday,
			expected_working_time=expected_working_time,
		)

	return days


def get_contract_working_time(employee: str, from_date: date, to_date: date) -> dict[date, float]:
	"""Return the working time in seconds for each date that the last `working_time_per_day` hook covers."""
	hooks = frappe.get_hooks("working_time_per_day")
	if not hooks:
		return {}

	return frappe.get_attr(hooks[-1])(employee, from_date, to_date)
