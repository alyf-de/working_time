---
title: Freelancer Time
order: 60
roles:
  - Freelancer
  - System Manager
---

Freelancers are not employees. They record their time in a **Freelancer Time** for a period, for example a week or a month. On submit, the app creates **Timesheets** for billing, but no **Attendance**.

## Setup

A **System Manager** does these steps for each freelancer:

1. Create a **User** for the freelancer and give it the role **Freelancer**.
2. Create a **Freelancer Rate** with the _User_, the hourly _Rate_ and the _From Date_.

When the rate changes, create a new **Freelancer Rate** with a new _From Date_. The app uses the rate with the latest _From Date_ on or before the date of each time log.

## Record time

1. Create a **Freelancer Time**.
2. Enter the _From Date_ and the _To Date_ of the period.
3. Add a row to _Time Logs_ for each piece of work.
4. Save and submit.

Each row has these fields:

| Field | Use |
| --- | --- |
| _Date_ | The day of the work. It must be in the period. |
| _Project_ | The **Project** you work on |
| _Task_ | A **Task** of the project |
| _Issue Key_ | The key of an issue in the issue tracker of the project |
| _Duration_ | The time you worked |
| _Note_ | A note about the work. Start it with `+` to show it on the invoice. |

Each row needs a _Task_, an _Issue Key_ or an external _Note_. Set a _Task_ or an _Issue Key_, not both. The notes follow the same rules as in [Billable Time](billable-time.md#notes).

## Timesheets

On submit, the app creates one draft **Timesheet** for each row with a project. All time is billable:

- The app rounds the duration up to the next 5 minutes.
- _Billing Rate_: the _Billing Rate per Hour_ of the **Project**.
- _Costing Rate_: the **Freelancer Rate** of the user who created the **Freelancer Time**.

The description follows the same rules as for employees, see [Billable Time](billable-time.md#timesheets).

When you cancel a **Freelancer Time**, the app deletes its draft **Timesheets**.
