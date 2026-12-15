---
title: Expected Working Time and Flexitime
order: 50
roles:
  - Employee
  - Employee Self Service
  - HR User
  - HR Manager
  - System Manager
---

The report _Expected and Actual Working Time_ compares the _Paid Working Time_ of an employee with the expected working time, day by day. It uses only submitted **Working Time**.

## Expected and Actual Working Time

1. Open the report _Expected and Actual Working Time_. It shows your own employee and the last 30 days.
2. Optional: select another _Employee_, _From Date_ and _To Date_.
3. Optional: change _Daily Working Hours_. The report uses this value only for days without an employment contract.

The report shows one row for each day:

| Column | Meaning |
| --- | --- |
| _On Leave_ | The employee has an **Attendance** with the status "On Leave". |
| _Is Holiday_ | The day is a holiday of the employee. |
| _Expected Working Time_ | The working time the employee must do on this day. |
| _Actual Working Time_ | The _Paid Working Time_ of the submitted **Working Time**. |
| _Difference_ | _Actual Working Time_ minus _Expected Working Time_. |
| _Not Plausible_ | The day is a working day, but there is no submitted **Working Time**. |

## Expected working time of a day

The report, the number cards and the month-end reminder use the same rules:

- If an employment contract covers the day, the contract gives the working time. A day with no working time in the contract is not a working day.
- Without a contract, Monday to Friday are working days with the _Daily Working Hours_ of the report.
- Holidays in the holiday list of the employee are not working days.
- Days of leave (**Attendance** with the status "On Leave") are not working days. A half day of leave halves the expected working time.

This app has no employment contracts. Another app can supply them, see [For Developers](developers.md). For example, [ERPNext Germany](https://github.com/alyf-de/erpnext_germany) supplies them from its **Employment Contract**.

## Flexitime balance

The summary of the report shows the flexitime balance of the employee in hours and minutes: _Opening Balance_, _Change_ and _Closing Balance_.

The balance starts at the last submitted **Flexitime Correction** before _From Date_. For each day after it, the report adds the difference between the actual and the expected working time.

The balance needs an employment contract on each day after the correction. The report does not use _Daily Working Hours_ for the balance. If there is no correction or no contract, the report shows a hint instead of the balance.

## Flexitime Correction

A **Flexitime Correction** sets the balance of an employee at the end of its _Date_. Use it for these cases:

- the opening balance at go-live
- a payout of overtime
- a yearly settlement

1. Create a **Flexitime Correction**.
2. Select the _Employee_ and the _Date_.
3. Enter the _Balance (Hours)_. Enter a negative value for missing hours.
4. Optional: enter a _Reason_.
5. Submit.

Each employee can have one submitted correction for each date. An **HR User** or **HR Manager** can create corrections. An **Employee** can read them.

## Leave against overtime

To let employees take a day off against their overtime:

1. Create a **Leave Type**.
2. Enable _Deduct from Flexitime_.

A day of this leave keeps the full expected working time. Thus, the leave reduces the flexitime balance. A half day of this leave also keeps the full expected working time. The day is still not a working day, so the report does not mark it as _Not Plausible_.
