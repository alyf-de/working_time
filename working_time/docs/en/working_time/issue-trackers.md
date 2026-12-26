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
4. In _Username_, enter the email address of a Jira user who can read the issues.
5. In _API Token_, enter an API token with scopes of this user. See below.
6. Save.

To create the API token, open the [API tokens](https://id.atlassian.com/manage-profile/security/api-tokens) of the Atlassian account and click _Create API token with scopes_. Select the app "Jira" and the scope `read:jira-work`.

> [!TIP]
> An API token without scopes also works. But it has the full access of the user, so use an API token with scopes.

The app only supports Jira Cloud, because it sends all requests to the API gateway of Atlassian.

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

### GitHub links on a Task

A **Task** can show the GitHub issues and pull requests that mention its name, for example "TASK-2026-00123".

1. Create an **Issue Tracker** of type "GitHub" for the repository. See the steps above.
2. In the **Project**, select this **Issue Tracker** in _Code Repository_.

_Code Repository_ is separate from _Issue Tracker_, because a project can have its issues in Jira and its code on GitHub. If _Code Repository_ is empty and _Issue Tracker_ is a GitHub repository, the **Task** uses _Issue Tracker_. Thus, if the issues and the code are in the same GitHub repository, you can leave _Code Repository_ empty.

When you open the **Task**, the app searches the repository for the task name. It shows each result with its title and its state: "Open", "Merged" or "Closed".

GitHub searches the title and the description of issues and pull requests. It does not search branch names. Thus, put the task name in the title or the description of the pull request.

The app keeps each search result for five minutes. Thus, a new pull request can take up to five minutes to show on the **Task**. GitHub allows 30 searches per minute for the GitHub App.

### Limits

A private GitHub App can only be installed on the account that owns it. Thus, repositories of other organizations are not supported.
