---
title: Setup
order: 10
roles:
  - System Manager
---

## What the installation does

When you install the app, it does these steps:

- It adds custom fields to **Project**, **Task**, **Timesheet**, **Timesheet Detail**, **Attendance**, **Employee** and **Leave Type**.
- It creates the **Activity Type** "Default". All **Timesheets** from this app use it.
- On a new site, it enables _Ignore Employee Time Overlap_ and _Ignore User Time Overlap_ in **Projects Settings**. On an existing site, it does not change these settings.

## Projects Settings

Enable _Ignore Employee Time Overlap_ and _Ignore User Time Overlap_ in **Projects Settings**. Each **Timesheet** from this app starts at midnight of its date. Thus, two **Timesheets** of the same day overlap.

## Issue Tracker

Do this step only if your employees log time on issues in Jira or GitHub. See [Issue Trackers](issue-trackers.md).

## Project

Open or create each **Project** that employees log time on, and set these fields:

| Field | Use |
| --- | --- |
| _Billing Rate per Hour_ (`billing_rate`) | Billing rate of the **Timesheets** |
| _Billing Rate per Day_ (`billing_rate_per_day`) | Billing rate for a whole day project, see [Billable Time](billable-time.md#whole-day-project) |
| _Issue Tracker_ (`issue_tracker`) | Tracker of the issue keys in this project |
| _Default Key_ (`default_key`) | Issue key that the time log gets when you select this project |
| _Code Repository_ (`code_repository`) | GitHub repository of the code. Each **Task** of this project shows the issues and pull requests that mention it. If it is empty, a GitHub _Issue Tracker_ is used. See [Issue Trackers](issue-trackers.md#github-links-on-a-task). |

If the _Project Type_ is "Internal", a new time log for this project gets the _Billable_ value "0%".

## Employee

For each **Employee** who records working time:

1. Set the _User ID_. The app uses it to fill the employee in a new **Working Time**.
2. Set the _Preferred Email_. The reminders go to this address.
3. Optional: set the _Reports to_ employee. Replies to the reminders go to this person.
4. Optional: select a _Working Time Policy_. See [Working Time Policy](working-time-policy.md).
5. Create an **Activity Cost** with the _Activity Type_ "Default" and the _Costing Rate_ of the employee.

The employee also needs the role **Employee** to create a **Working Time**.

## Freelancers

For each freelancer, see [Freelancer Time](freelancer-time.md#setup).

## Access

The apps screen shows **Working Time** to all users who have access to the module **Working Time**.
