Timetracking and Attendance in ERPNext, integrated with Jira and GitHub

## Documentation

User documentation lives under [`working_time/docs/`](working_time/docs). [Compendium](https://github.com/alyf-de/compendium) shows these files in Desk at `/desk/docs` when that app is installed.

You can also read the Markdown files in this repository:

- [Overview](working_time/docs/en/working_time/index.md)
- [Setup](working_time/docs/en/working_time/setup.md)
- [Issue Trackers](working_time/docs/en/working_time/issue-trackers.md)
- [Record Working Time](working_time/docs/en/working_time/record-working-time.md)
- [Billable Time](working_time/docs/en/working_time/billable-time.md)
- [Working Time Policy](working_time/docs/en/working_time/working-time-policy.md)
- [Expected Working Time and Flexitime](working_time/docs/en/working_time/expected-working-time.md)
- [Freelancer Time](working_time/docs/en/working_time/freelancer-time.md)
- [For Developers](working_time/docs/en/working_time/developers.md)

## Installation

```bash
bench get-app https://github.com/alyf-de/working_time --branch version-16
bench --site your-site install-app working_time
```

Use the branch that matches the major version of ERPNext, for example `version-15` or `version-16`.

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
