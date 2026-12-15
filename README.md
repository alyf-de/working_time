Timetracking and Attendance in ERPNext, integrated with Jira and GitHub

## Who is this for?

Companies that use ERPNext for time tracking and billing, with optional Atlassian Jira and GitHub integration.

## Features

- Allows logging of miscellaneous time, project time, breaks and paid breaks
- Allows to set a percentage of working time as billable time in a Working Time Log
- Rounds billable time to 5 minutes
- Lets you set a **Task** or an _Issue Key_ on a time log, not both
- Sets **Timesheet Detail** _Description_ from **Task** _Subject_ and the task name (`Subject (TASK-00001)`), or from the issue title and _Issue Key_ (`Summary (PROJ-123)`)
- Creates ERPNext **Timesheets**
- Creates ERPNext **Attendances**
- Report of actual vs. expected working time per Employee
- Sends email reminders to employees for submitting their draft working time entries
    - If a draft working time entry is older than 3 days, and
    - on the last working day of the month
- **Working Time Policy** enforcement per employee, including:
    - Maximum productive time per day
    - Mandatory break requirements based on productive time thresholds
    - Minimum rest time between days
    - Blocked weekdays
    - Holiday blocking (based on the employee's holiday list)

## Setup

- Install this app

   ```bash
   bench get-app https://github.com/alyf-de/working_time
   bench install-app working_time
   ```

- Create an **Issue Tracker** with _Type_ "Jira", enter your _Site URL_, _Username_ and a non-scoped _API Token_
  (scoped API tokens are not supported)
- Or create an **Issue Tracker** with _Type_ "GitHub" and the _Site URL_ of one repository, for example "github.com/owner/repo". See [GitHub](#github).
- Enable _Ignore Employee Time Overlap_ and _Ignore User Time Overlap_ in **Projects Settings**
- Open or create an ERPNext **Project**
    - Link it to your **Issue Tracker**
    - Set the _Billing Rate per Hour_
- Create **Activity Cost** records for your **Employees** (_Activity Type_: "Default")
- Create your first **Working Time**
    - Add a time log with description,
    - Add a time log and mark it as a break,
    - Add a time log and link it to a _Project_ and a **Task** or an _Issue Key_
- Submit your **Working Time**

## Time Fields

**Working Time** separates productive time, break time and paid time:

- _Productive Time_ (`productive_time`) is the total duration of logs that are not marked as breaks.
- _Break Time_ (`break_time`) is the total duration of logs marked as breaks, including paid breaks.
- _Paid Break Time_ (`paid_break_time`) is the total duration of break logs where _Paid_ (`is_paid_break`) is enabled.
- _Paid Working Time_ (`working_time`) is the paid total: _Productive Time_ plus _Paid Break Time_. Number cards, stats and reports use this field as the paid working time total.
- _Project Time_ (`project_time`) and _Billable Time_ (`billable_time`) are calculated from non-break project logs.

In a **Working Time Log**, mark _Break_ (`is_break`) for any physical break. Regular working logs are paid by default and should not be marked as breaks. Regular breaks are unpaid by default. Use _Paid_ (`is_paid_break`) only for exceptional break rows that should count toward paid working time, such as mandatory but passive travel time.

**Working Time Policy** restrictions use _Productive Time_ for maximum time and threshold checks, while mandatory break requirements use _Break Time_. This means paid breaks count as paid time, but do not increase productive time for policy restrictions.

German users may refer to [this article](https://www.kanzlei-chevalier.de/blog/dienstreise-als-arbeitszeit) for more information.

## Expected Working Time

The report _Expected and Actual Working Time_, the number cards and the month-end reminder use the expected working time of each day:

- If an employment contract covers the day, the contract gives the working time. A day with no working time in the contract is not a working day.
- Without a contract, Monday to Friday are working days with the _Daily Working Hours_ of the report.
- Holidays of the employee's holiday list and days of leave (**Attendance** with status "On Leave") are not working days. A half day of leave halves the expected working time.
- If the **Leave Type** has _Deduct from Flexitime_ (`deduct_from_flexitime`), a day or half day of this leave keeps the full expected working time. Thus, the leave reduces the flexitime balance. The day is still not a working day, so the report does not mark it as _Not Plausible_.

This app does not have employment contracts. Another app can give them with the hook `working_time_per_day`. The hook is a function `(employee: str, from_date: date, to_date: date) -> dict[date, float]` that returns the working time in seconds for each date that a contract covers. If more than one app sets the hook, the last one is used. [ERPNext Germany](https://github.com/alyf-de/erpnext_germany) sets it from its **Employment Contract**.

## Flexitime

The report _Expected and Actual Working Time_ shows the flexitime balance of the employee in the summary: _Opening Balance_, _Change_ and _Closing Balance_, in hours and minutes.

- The balance starts at the last submitted **Flexitime Correction** before _From Date_. For each day after it, the report adds the difference between the actual and the expected working time.
- A **Flexitime Correction** sets the balance at the end of its _Date_. Use it for the opening balance at go-live, an overtime payout or a yearly settlement. Each employee can have one submitted correction per date.
- The balance needs an employment contract on each day after the correction. The report does not use _Daily Working Hours_ for the balance.
- If there is no correction or no contract, the report shows a hint instead of the balance.

To let employees take a day off against their overtime, create a **Leave Type** with _Deduct from Flexitime_.

## Notes on Time Logs

Each **Working Time Log** _Note_ is either **internal** or **external**:

| Type | Format | Used for |
|------|--------|----------|
| **Internal** | plain text | internal documentation only |
| **External** | starts with `+`, at least 3 characters after `+` | customer-facing invoice text |

A time log can have a _Task_ or an _Issue Key_, not both.

On save, billable rows without a _Task_ or _Issue Key_ must include an external note with at least 3 characters after `+`.

### Short rules

**No note required when any of the following applies:**

- the row is a break
- a _Task_ is set
- an _Issue Key_ is set

**External note required when:**

- the row has a _Project_ and _Billable_ is greater than `0%`
- no _Task_ and no _Issue Key_

### Decision flow

```mermaid
flowchart TD
    A[Working Time Log row] --> B{Break?}
    B -->|yes| OK[No note required]
    B -->|no| C{Task or Issue Key set?}
    C -->|yes| OK
    C -->|no| D{Billable > 0% and Project set?}
    D -->|no| OK
    D -->|yes| E{External note +... with 3+ chars?}
    E -->|yes| OK
    E -->|no| FAIL[Reject: add Task, Issue Key, or external note]
```

### Examples

| Scenario | Result |
|----------|--------|
| `100%`, no _Task_/_Key_, note = `Fixed bug` | Rejected - internal note does not count for billing |
| `100%`, no _Task_/_Key_, note = `+Fixed bug` | OK - external note satisfies billable rule |
| `100%`, no _Task_/_Key_, note = `+ab` | Rejected - external note needs 3+ characters after `+` |
| `100%`, _Task_ set, no note | OK - _Task_ satisfies billable rule |
| `100%`, _Task_ and _Key_ set | Rejected - use a _Task_ or a _Key_, not both |

## Billable Time Logs

Billable rows (_Project_ set and _Billable_ greater than `0%`) must include at least one billing reference:

- a _Task_, or
- an _Issue Key_, or
- an external _Note_ (starting with `+`)

Set a _Task_ or an _Issue Key_, not both.

On submit, **Timesheet Detail** _Description_ uses **Task** _Subject_ and the task name if a _Task_ is set (`Subject (TASK-00001)`; if _Subject_ is empty, only the task name). Otherwise it uses the issue title and _Issue Key_ (`Summary (PROJ-123)`). If the row also has an external _Note_, the note is appended to the description.

On save, a row with an _Issue Key_ gets the _Issue Tracker_ of its **Project**. The row keeps this value, also when the **Project** changes to another **Issue Tracker** later. Thus, old keys continue to refer to the old tracker, also in amended documents. When you change the _Project_ of a row, the form clears its _Issue Tracker_.

For an **Issue Tracker** with _Type_ "GitHub", the _Issue Key_ is the number of an issue or pull request, for example "123".

Rows with only an internal note are rejected on billable rows. Billable time is rounded to 5-minute increments when **Timesheets** are created on submit.

## GitHub

One private GitHub App gives access to all repositories of your organization:

1. Create a private GitHub App in your organization. Give it read-only access to _Issues_, _Pull requests_ and _Metadata_. A webhook is not necessary.
2. Install the app in your organization with "All repositories".
3. Generate a private key for the app.
4. In **Working Time Settings**, enter the _GitHub App ID_ and paste the content of the private key file into _GitHub Private Key_.

A private GitHub App can only be installed on the account that owns it. Thus, repositories of other organizations are not supported.

## Further Reading

Want to add pretty time logs to your invoice? Check out our [print formats](https://github.com/alyf-de/erpnext_druckformate).

## License

ERPNext extension "Working Time": Timetracking and Attendance in ERPNext, integrated with Jira.
Copyright (C) 2024 ALYF GmbH and contributors

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
