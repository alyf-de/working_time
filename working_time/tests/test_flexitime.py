# Copyright (c) 2026, ALYF GmbH and Contributors
"""The report "Expected and Actual Working Time" shows a flexitime balance that starts at a **Flexitime Correction**."""

from datetime import date, timedelta

import frappe
from frappe.tests import IntegrationTestCase

from working_time.working_time.report.expected_and_actual_working_time.expected_and_actual_working_time import (
	execute,
)

HOUR = 60 * 60
COMPANY = "_Test Company"
FULL_TIME = "working_time.tests.test_flexitime.full_time"
CONTRACT_FROM_TUESDAY = "working_time.tests.test_flexitime.contract_from_tuesday"

OPENING_CORRECTION = date(2026, 3, 6)  # Friday
MONDAY = date(2026, 3, 9)
NORMAL_LEAVE = date(2026, 3, 10)
DEDUCTING_LEAVE = date(2026, 3, 11)
DEDUCTING_HALF_DAY = date(2026, 3, 12)
HOLIDAY = date(2026, 3, 13)
CORRECTION_IN_RANGE = date(2026, 3, 16)  # Monday
TUESDAY_AFTER_CORRECTION = date(2026, 3, 17)
WEDNESDAY_AFTER_CORRECTION = date(2026, 3, 18)


def full_time(employee: str, from_date: date, to_date: date) -> dict[date, float]:
	"""A contract on all dates: eight hours from Monday to Friday."""
	working_time_per_day = {}
	for offset in range((to_date - from_date).days + 1):
		current_date = from_date + timedelta(days=offset)
		working_time_per_day[current_date] = 8 * HOUR if current_date.isoweekday() <= 5 else 0

	return working_time_per_day


def contract_from_tuesday(employee: str, from_date: date, to_date: date) -> dict[date, float]:
	"""A contract that starts on `NORMAL_LEAVE`, so the days before it have none."""
	return {day: time for day, time in full_time(employee, from_date, to_date).items() if day >= NORMAL_LEAVE}


class IntegrationTestFlexitime(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.employee = (
			frappe.get_doc(
				{
					"doctype": "Employee",
					"first_name": "Working Time Flexitime Test",
					"gender": "Female",
					"date_of_birth": "1990-01-01",
					"date_of_joining": "2020-01-01",
					"company": COMPANY,
					"status": "Active",
				}
			)
			.insert()
			.name
		)

		holiday_list = frappe.get_doc(
			{
				"doctype": "Holiday List",
				"holiday_list_name": "_Test Working Time Flexitime Holidays",
				"from_date": "2026-01-01",
				"to_date": "2026-12-31",
				"holidays": [{"holiday_date": HOLIDAY, "description": "Test Holiday"}],
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "Holiday List Assignment",
				"applicable_for": "Employee",
				"assigned_to": cls.employee,
				"holiday_list": holiday_list.name,
				"from_date": "2026-01-01",
			}
		).submit()

		normal_leave_type = create_leave_type("_Test Working Time Normal Leave", deduct_from_flexitime=0)
		deducting_leave_type = create_leave_type(
			"_Test Working Time Flexitime Leave", deduct_from_flexitime=1
		)

		create_attendance(cls.employee, NORMAL_LEAVE, "On Leave", normal_leave_type)
		create_attendance(cls.employee, DEDUCTING_LEAVE, "On Leave", deducting_leave_type)
		create_attendance(cls.employee, DEDUCTING_HALF_DAY, "Half Day", deducting_leave_type)

		create_working_time(cls.employee, MONDAY, "08:00:00", "17:00:00")  # one hour more
		create_working_time(cls.employee, DEDUCTING_HALF_DAY, "08:00:00", "12:00:00")
		create_working_time(cls.employee, TUESDAY_AFTER_CORRECTION, "08:00:00", "16:00:00")

		create_correction(cls.employee, OPENING_CORRECTION, 10)
		create_correction(cls.employee, CORRECTION_IN_RANGE, 5)

	def run_report(self, from_date: date, to_date: date, contract: str = FULL_TIME):
		with self.patch_hooks({"working_time_per_day": [contract]}):
			_columns, data, message, _chart, summary = execute(
				{
					"employee": self.employee,
					"from_date": from_date,
					"to_date": to_date,
					"daily_working_hours": 8,
				}
			)

		balance = {item["label"]: item["value"] for item in summary} if summary else None
		return data, message, balance

	def test_expected_working_time_per_day(self):
		data, _message, _balance = self.run_report(MONDAY, HOLIDAY)
		expected_hours_by_date = {row[0]: row[4] / HOUR for row in data}

		self.assertEqual(
			expected_hours_by_date,
			{
				MONDAY: 8,
				NORMAL_LEAVE: 0,
				DEDUCTING_LEAVE: 8,
				DEDUCTING_HALF_DAY: 8,
				HOLIDAY: 0,
			},
		)

	def test_deducting_leave_is_not_a_working_day(self):
		data, _message, _balance = self.run_report(DEDUCTING_LEAVE, DEDUCTING_LEAVE)
		not_plausible = data[0][7]

		self.assertEqual(not_plausible, 0)

	def test_balance_from_correction_before_range(self):
		# +1 (Monday), 0 (normal leave), -8 (deducting leave), -4 (deducting half day), 0 (holiday)
		_data, message, balance = self.run_report(MONDAY, HOLIDAY)

		self.assertIsNone(message)
		self.assertEqual(
			balance,
			{
				"Opening Balance (Hours)": 10,
				"Change (Hours)": -11,
				"Closing Balance (Hours)": -1,
			},
		)

	def test_correction_in_range_sets_balance(self):
		# -1 (weekend gives 0), correction sets 5, 0 (Tuesday), -8 (Wednesday)
		_data, message, balance = self.run_report(CORRECTION_IN_RANGE, WEDNESDAY_AFTER_CORRECTION)

		self.assertIsNone(message)
		self.assertEqual(
			balance,
			{
				"Opening Balance (Hours)": -1,
				"Change (Hours)": -2,
				"Closing Balance (Hours)": -3,
			},
		)

	def test_no_balance_without_correction(self):
		_data, message, balance = self.run_report(date(2026, 3, 2), OPENING_CORRECTION)

		self.assertIsNone(balance)
		self.assertIn("create a Flexitime Correction", message)

	def test_no_balance_without_contract(self):
		_data, message, balance = self.run_report(MONDAY, HOLIDAY, contract=CONTRACT_FROM_TUESDAY)

		self.assertIsNone(balance)
		self.assertIn("No employment contract", message)

	def test_one_correction_per_employee_and_date(self):
		duplicate = frappe.get_doc(
			{
				"doctype": "Flexitime Correction",
				"employee": self.employee,
				"date": OPENING_CORRECTION,
				"balance": 0,
				"reason": "Duplicate",
			}
		).insert()

		self.assertRaises(frappe.ValidationError, duplicate.submit)


def create_leave_type(name: str, deduct_from_flexitime: int) -> str:
	return (
		frappe.get_doc(
			{
				"doctype": "Leave Type",
				"leave_type_name": name,
				"deduct_from_flexitime": deduct_from_flexitime,
			}
		)
		.insert()
		.name
	)


def create_attendance(employee: str, attendance_date: date, status: str, leave_type: str) -> None:
	frappe.get_doc(
		{
			"doctype": "Attendance",
			"employee": employee,
			"attendance_date": attendance_date,
			"status": status,
			"leave_type": leave_type,
			"company": COMPANY,
		}
	).submit()


def create_working_time(employee: str, working_date: date, from_time: str, to_time: str) -> None:
	frappe.get_doc(
		{
			"doctype": "Working Time",
			"employee": employee,
			"date": working_date,
			"time_logs": [{"from_time": from_time, "to_time": to_time, "note": "Test"}],
		}
	).submit()


def create_correction(employee: str, correction_date: date, balance: float) -> None:
	frappe.get_doc(
		{
			"doctype": "Flexitime Correction",
			"employee": employee,
			"date": correction_date,
			"balance": balance,
			"reason": "Test",
		}
	).submit()
