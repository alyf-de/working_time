# Copyright (c) 2026, ALYF GmbH and Contributors
"""Another app can give the working time of each day through the hook `working_time_per_day`."""

from datetime import date, timedelta
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase, freeze_time

from working_time.expected_working_time import get_expected_working_time
from working_time.reminders import send_month_end_reminders
from working_time.working_time.report.expected_and_actual_working_time.expected_and_actual_working_time import (
	execute,
)

HOUR = 60 * 60
EMPLOYEE_EMAIL = "wt.expected.time@example.com"
MONDAY = date(2026, 3, 2)
CONTRACT_START = date(2026, 3, 3)  # Tuesday
WEDNESDAY = date(2026, 3, 4)
FRIDAY = date(2026, 3, 6)
SATURDAY = date(2026, 3, 7)

FOUR_DAY_WEEK = "working_time.tests.test_expected_working_time.four_day_week"
NO_CONTRACT = "working_time.tests.test_expected_working_time.no_contract"


def four_day_week(employee: str, from_date: date, to_date: date) -> dict[date, float]:
	"""A contract from `CONTRACT_START`: six hours from Monday to Thursday, Friday to Sunday off."""
	working_time_per_day = {}
	for offset in range((to_date - from_date).days + 1):
		current_date = from_date + timedelta(days=offset)
		if current_date >= CONTRACT_START:
			working_time_per_day[current_date] = 6 * HOUR if current_date.isoweekday() <= 4 else 0

	return working_time_per_day


def no_contract(employee: str, from_date: date, to_date: date) -> dict[date, float]:
	return {}


class IntegrationTestExpectedWorkingTime(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.employee = (
			frappe.get_doc(
				{
					"doctype": "Employee",
					"first_name": "Working Time Expected Time Test",
					"gender": "Female",
					"date_of_birth": "1990-01-01",
					"date_of_joining": "2020-01-01",
					"company": "_Test Company",
					"company_email": EMPLOYEE_EMAIL,
					"prefered_contact_email": "Company Email",
					"status": "Active",
				}
			)
			.insert()
			.name
		)

	def test_monday_to_friday_without_contract(self):
		with self.patch_hooks({"working_time_per_day": []}):
			days = get_expected_working_time(self.employee, MONDAY, SATURDAY, 8)

		self.assertTrue(days[FRIDAY].is_working_day)
		self.assertEqual(days[FRIDAY].expected_working_time, 8 * HOUR)
		self.assertFalse(days[SATURDAY].is_working_day)
		self.assertEqual(days[SATURDAY].expected_working_time, 0)

	def test_contract_gives_working_time(self):
		with self.patch_hooks({"working_time_per_day": [FOUR_DAY_WEEK]}):
			days = get_expected_working_time(self.employee, MONDAY, SATURDAY, 8)

		# Monday is before the contract
		self.assertEqual(days[MONDAY].expected_working_time, 8 * HOUR)
		self.assertEqual(days[WEDNESDAY].expected_working_time, 6 * HOUR)
		self.assertFalse(days[FRIDAY].is_working_day)
		self.assertEqual(days[FRIDAY].expected_working_time, 0)

	def test_last_hook_wins(self):
		with self.patch_hooks({"working_time_per_day": [FOUR_DAY_WEEK, NO_CONTRACT]}):
			days = get_expected_working_time(self.employee, MONDAY, SATURDAY, 8)

		self.assertTrue(days[FRIDAY].is_working_day)

	def test_leave_on_contract_day(self):
		leave_date = date(2026, 3, 10)  # Tuesday
		frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.employee,
				"attendance_date": leave_date,
				"status": "On Leave",
				"company": "_Test Company",
			}
		).submit()

		with self.patch_hooks({"working_time_per_day": [FOUR_DAY_WEEK]}):
			days = get_expected_working_time(self.employee, leave_date, leave_date, 8)

		self.assertTrue(days[leave_date].on_leave)
		self.assertFalse(days[leave_date].is_working_day)
		self.assertEqual(days[leave_date].expected_working_time, 0)

	def test_report_flags_missing_time_on_working_days_only(self):
		with self.patch_hooks({"working_time_per_day": [FOUR_DAY_WEEK]}):
			rows = execute(
				{
					"employee": self.employee,
					"from_date": WEDNESDAY,
					"to_date": FRIDAY,
					"daily_working_hours": 8,
				}
			)[1]

		not_plausible_by_date = {row[0]: row[7] for row in rows}
		self.assertEqual(not_plausible_by_date[WEDNESDAY], 1)
		self.assertEqual(not_plausible_by_date[FRIDAY], 0)

	def test_month_end_reminder_comes_on_last_contract_day(self):
		# Friday, 31 July 2026 is a day off in the contract
		with (
			self.patch_hooks({"working_time_per_day": [FOUR_DAY_WEEK]}),
			freeze_time("2026-07-30 12:00", is_utc=True),
			patch("frappe.sendmail") as sendmail,
		):
			send_month_end_reminders()

		recipients = [call.kwargs["recipients"] for call in sendmail.call_args_list]
		self.assertIn(EMPLOYEE_EMAIL, recipients)
