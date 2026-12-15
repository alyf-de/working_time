---
title: Billable Time
order: 30
roles:
  - Employee
  - HR User
  - HR Manager
  - Projects Manager
  - System Manager
---

A time log with a _Project_ and a _Billable_ value more than "0%" is billable. The _Billable_ value sets the part of the duration that the customer pays for. For example, 1 hour with "50%" gives 30 minutes of billable time.

## Notes

Each _Note_ of a time log is internal or external:

| Type | Format | Used for |
| --- | --- | --- |
| Internal | Plain text | Internal documentation only |
| External | Starts with `+`, followed by 3 or more characters | Text on the customer invoice |

## Billing reference

Each billable row needs one of these billing references:

- a _Task_
- an _Issue Key_
- an external _Note_

An internal note is not a billing reference. Breaks do not need a billing reference.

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

| Row | Result |
| --- | --- |
| "100%", no task or key, note `Fixed bug` | Rejected: an internal note is not a billing reference |
| "100%", no task or key, note `+Fixed bug` | OK |
| "100%", no task or key, note `+ab` | Rejected: the external note needs 3 or more characters after `+` |
| "100%", task, no note | OK |
| "100%", task and key | Rejected: set a task or a key, not both |

## Issue Tracker of a row

On save, a row with an _Issue Key_ gets the _Issue Tracker_ of its **Project**. The row keeps this value, also when the **Project** changes to another **Issue Tracker** later. Thus, old keys continue to refer to the old tracker, also in amended documents.

When you change the _Project_ of a row, the form clears its _Issue Tracker_. If the project has no **Issue Tracker**, the app shows a warning. The key then does not link to an issue.

## Timesheets

On submit, the app creates one draft **Timesheet** for each combination of project, task, issue key and issue tracker. The **Timesheet** gets these values:

- _Hrs_ and _Billing Hours_: the totals of the rows. The app rounds the duration and the billable time of each row up to the next 5 minutes.
- _Billing Rate_: the _Billing Rate per Hour_ of the **Project**.
- _Costing Rate_: the _Costing Rate_ of the employee in the **Activity Cost** with the _Activity Type_ "Default".
- _Issue URL_: the link to the issue, if the row has an issue key.
- _Note_: the internal notes of the rows.

The _Description_ of the **Timesheet Detail** comes from the first available source:

1. The **Task**: its _Subject_ and its name, for example `Subject (TASK-00001)`. If the task has no subject, only its name.
2. The issue: its title and its key, for example `Summary (PROJ-123)` for Jira or `Title (123)` for GitHub.
3. The external note.

If the row has a task or a key and an external note, the app adds the note to the description.

## Whole day project

Use _Whole Day Project_ when a customer pays a fixed rate for each day, independent of the hours.

1. Set the _Billing Rate per Day_ of the **Project**.
2. In the **Working Time**, select the project in _Whole Day Project_.
3. Add one or more time logs for this project.

On submit, the app merges all time logs of this project into one **Timesheet** with 8 billing hours. The billing rate is the _Billing Rate per Day_ divided by 8. If the project has no _Billing Rate per Day_, the app uses the _Billing Rate per Hour_. The description has one line for each task, issue key or external note.

You cannot submit the **Working Time** if it has no time log for the whole day project.
