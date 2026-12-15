---
title: Record Working Time
order: 20
roles:
  - Employee
  - HR User
  - HR Manager
  - System Manager
---

Make one **Working Time** for each day that you work.

## Create a Working Time

1. Open the **Working Time** list and click **Add Working Time**. The form fills _Employee_ with your own employee and _Date_ with today.
2. Add a row to _Time Logs_ when you start to work. The row gets the current time as _From_.
3. Add a new row each time your activity changes, for example when you start a break. The new row starts when the row before ends.
4. In the last row, enter the _To_ time when you stop working.
5. Save.

On save, each row ends when the next row starts. You enter _To_ only in the last row. The app calculates the _Duration_ of each row.

The form shows your average daily working time, break time and billable ratio of this month and the last month.

## Time logs

Each row in _Time Logs_ is a **Working Time Log**. Use these fields:

| Field | Use |
| --- | --- |
| _Project_ | The **Project** you work on. Leave it empty for time without a project. |
| _Task_ | A **Task** of the project |
| _Issue Key_ | The key of an issue in the issue tracker of the project, for example `PROJ-123` in Jira or `123` in GitHub |
| _Billable_ | Percentage of the duration that the customer pays for, see [Billable Time](billable-time.md) |
| _Note_ | A note about the work. Start it with `+` to show it on the invoice. |
| _Break_ | Mark the row as a break. |
| _Paid_ | Count the break as paid working time. |

Set a _Task_ or an _Issue Key_, not both. The task must belong to the project of the row.

When you select a _Project_, the row gets the _Default Key_ of the project, if the row has no task and no key. The row also gets the _Billable_ value "0%" for a project with the _Project Type_ "Internal", and "100%" for all other projects.

## Breaks

Mark _Break_ for each physical break. A break is unpaid by default.

Mark _Paid_ only for an exceptional break that counts as paid working time. An example is mandatory travel time in which you do not work.

## Time fields

**Working Time** shows these totals:

- _Productive Time_ (`productive_time`) is the total duration of the rows that are not breaks.
- _Break Time_ (`break_time`) is the total duration of all breaks, including paid breaks.
- _Paid Break Time_ (`paid_break_time`) is the total duration of the paid breaks.
- _Paid Working Time_ (`working_time`) is _Productive Time_ plus _Paid Break Time_. Number cards, stats and reports use this total.
- _Project Time_ (`project_time`) is the total duration of the rows with a project that are not breaks.
- _Billable Time_ (`billable_time`) is the billable part of _Project Time_.

German users can read [this article](https://www.kanzlei-chevalier.de/blog/dienstreise-als-arbeitszeit) about travel time as working time.

## Submit

Submit the **Working Time** at the end of the day. On submit, the app does these steps:

- It creates draft **Timesheets** for the rows with a project. See [Billable Time](billable-time.md).
- It creates and submits an **Attendance** for the day. The status is "Present" if _Paid Working Time_ is more than 3 hours, 44 minutes and 15 seconds. Else the status is "Half Day". If an **Attendance** for the day exists, the app links it to the **Working Time** and does not change it.

If the employee has a **Working Time Policy**, the app checks it on save. See [Working Time Policy](working-time-policy.md).

## Cancel

When you cancel a **Working Time**, the app deletes its draft **Timesheets** and cancels its **Attendance**.

## Reminders

The app sends email reminders to the _Preferred Email_ of the employee:

- Each day, for each draft **Working Time** that is 3 or more days old. If the employee has no _Preferred Email_, this reminder goes to the _User ID_.
- On the last working day of the month, to each active employee.

A reply to a reminder goes to the employee in _Reports to_.
