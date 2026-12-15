---
title: Working Time Policy
order: 40
roles:
  - Employee
  - HR User
  - HR Manager
  - System Manager
---

A **Working Time Policy** sets rules for the **Working Time** of an employee. The app checks the rules each time the employee saves a **Working Time**. If a rule fails, the app shows an error and does not save.

## Assign a policy

1. Create a **Working Time Policy**. Only a **System Manager** can do this.
2. Set the rules that you need. Leave the other fields empty.
3. Open the **Employee** and select the policy in _Working Time Policy_.

An employee without a policy has no rules.

## Rules

| Field | Rule |
| --- | --- |
| _Max Productive Time Per Day_ | _Productive Time_ must not be more than this value. |
| _Mandatory Breaks_ | For each row: if _Productive Time_ is equal to or more than _Work Threshold_, _Break Time_ must be equal to or more than _Required Break Minutes_. |
| _Min Rest Between Days_ | The time from the end of the previous **Working Time** to the start of this one must be equal to or more than this value. |
| _Blocked Days_ | The date must not be on one of these weekdays. |
| _Block holidays_ | The date must not be a holiday in the _Holiday List_ of the employee. Weekly offs are not blocked. |

The rules for maximum time and mandatory breaks use _Productive Time_. Thus, paid breaks count as paid time, but do not increase the productive time. The break rule uses _Break Time_, which includes paid breaks.

## Rest between days

The app compares the _From_ time of the first row with the last _To_ time of the previous **Working Time** of the employee. The previous **Working Time** can be a draft or submitted, but not cancelled.

## Example

For the German working time law, a policy can look like this:

- _Max Productive Time Per Day_: 10 hours
- _Mandatory Breaks_:
    - _Work Threshold_ 6 hours, _Required Break Minutes_ 30 minutes
    - _Work Threshold_ 9 hours, _Required Break Minutes_ 45 minutes
- _Min Rest Between Days_: 11 hours
- _Blocked Days_: Sunday
- _Block holidays_: enabled
