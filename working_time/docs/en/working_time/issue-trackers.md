---
title: Issue Trackers
order: 15
roles:
  - System Manager
---

An **Issue Tracker** lets employees log time on issues. The app uses it to get the title and the URL of each issue for the **Timesheet**. Two types are available: "Jira" and "GitHub".

Each **Project** links to one **Issue Tracker** in its _Issue Tracker_ field. See [Setup](setup.md#project).

## Jira

1. Create an **Issue Tracker**.
2. Set _Type_ to "Jira".
3. Enter the _Site URL_, for example `your-domain.atlassian.net`.
4. Enter the _Username_ and an _API Token_ of a Jira user who can read the issues.
5. Save.

> [!WARNING]
> Use an API token without scopes. Scoped API tokens do not work.

The _Issue Key_ of a time log is the key of the Jira issue, for example `PROJ-123`.

## GitHub

One **Issue Tracker** of type "GitHub" is one repository. The _Issue Key_ of a time log is the number of an issue or a pull request, for example `123`.

One private GitHub App gives access to all repositories of your organization. The app only reads the titles of issues and pull requests. It does not sign in users and does not receive webhooks.

### 1. Create the app

In GitHub, open the settings of your organization and go to _Developer settings_ → _GitHub Apps_ → _New GitHub App_. Fill in the form as follows. Do not change settings that are not in the table.

| Setting | Value |
| --- | --- |
| _GitHub App name_ | Required. Any name that is unique on GitHub, for example "Example Corp Working Time". |
| _Description_ | Optional. |
| _Homepage URL_ | Required by GitHub, but not used. Enter the URL of your site, for example "https://erp.example.com". |
| _Identifying and authorizing users_ | Not necessary. Leave _Callback URL_ empty. Leave all checkboxes in this section unchecked. |
| _Post installation_ | Not necessary. Leave _Setup URL_ empty and _Redirect on update_ unchecked. |
| _Webhook_ | Not necessary. **Uncheck _Active_**. Then _Webhook URL_ and _Secret_ are not required. |
| _Repository permissions_ | _Issues_: "Read-only"<br>_Pull requests_: "Read-only"<br>_Metadata_: "Read-only" (GitHub selects it automatically) |
| _Organization permissions_ | None |
| _Account permissions_ | None |
| _Where can this GitHub App be installed?_ | "Only on this account" |

Click _Create GitHub App_.

### 2. Get the App ID and the private key

1. On the page _General_ of the app, copy the _App ID_. Do not use the _Client ID_ or a client secret.
2. Go to _Private keys_ at the end of the same page and click _Generate a private key_. Your browser downloads a `.pem` file.

### 3. Install the app

1. Go to _Install App_ in the sidebar of the app.
2. Click _Install_ next to your organization.
3. Select "All repositories". Then new repositories are included automatically.

### 4. Configure Working Time

1. Open **Working Time Settings**.
2. Enter the _App ID_ in _GitHub App ID_.
3. Open the `.pem` file in a text editor and paste all of its content into _GitHub Private Key_, including the lines `-----BEGIN` and `-----END`.
4. Save.
5. For each repository, create an **Issue Tracker** with _Type_ "GitHub" and _Site URL_ "github.com/owner/repo".

### Limits

A private GitHub App can only be installed on the account that owns it. Thus, repositories of other organizations are not supported.
