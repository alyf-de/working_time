# Copyright (c) 2023, ALYF GmbH and contributors
# For license information, please see license.txt


import json
import re

import frappe
import requests
from frappe import _
from requests.auth import HTTPBasicAuth

# An API token with scopes only works on this gateway, not on the site URL.
API_GATEWAY_URL = "https://api.atlassian.com/ex/jira"


class JiraClient:
<<<<<<< HEAD
	def __init__(self, jira_site: str) -> None:
		jira_site = frappe.get_doc("Jira Site", jira_site)

		self.url = f"https://{jira_site.name}"
=======
	def __init__(self, issue_tracker: Document) -> None:
		self.url = f"{API_GATEWAY_URL}/{get_cloud_id(issue_tracker.name)}"
>>>>>>> fdef73a (feat: support Jira API tokens with scopes (#58))
		self.session = requests.Session()
		self.session.auth = HTTPBasicAuth(jira_site.username, jira_site.get_password(fieldname="api_token"))
		self.session.headers = {"Accept": "application/json"}

	def get(self, url: str, params=None):
		response = self.session.get(url, params=params)

		try:
			response.raise_for_status()
		except requests.HTTPError:
			error_text = json.loads(response.text)
			error_message = (
				error_text.get("errorMessage")
				# The gateway reports its own errors, e.g. a wrong token, as "message".
				or error_text.get("message")
				or (error_text.get("errorMessages") or [None])[0]
				or "Something went wrong."
			)

			frappe.throw(f"{url}: {_(error_message)}")

		return response.json()

	def get_issue_summary(self, key: str) -> str:
		# The cloud ID is a part of the URL path, so a key like
		# "../../<other cloud ID>/..." must not reach the URL.
		# Jira accepts a key like "ABC-123" or a numeric issue ID.
		if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*-[0-9]+|[0-9]+", key):
			frappe.throw(_("The issue key {0} is not a Jira issue key.").format(frappe.bold(key)))

		url = f"{self.url}/rest/api/2/issue/{key}"
		params = {
			"fields": "summary",
		}

		return self.get(url, params=params).get("fields").get("summary")


def get_cloud_id(site_url: str) -> str:
	"""Return the cloud ID of a Jira site. It never changes, so it is cached."""
	cache_key = f"working_time:jira_cloud_id:{site_url}"
	cloud_id = frappe.cache.get_value(cache_key)
	if cloud_id:
		return cloud_id

	try:
		response = requests.get(f"https://{site_url}/_edge/tenant_info", timeout=10)
		response.raise_for_status()
		cloud_id = response.json()["cloudId"]
	except requests.RequestException:
		frappe.throw(
			_("Could not get the cloud ID of {0}. Make sure that it is a Jira Cloud site.").format(
				frappe.bold(site_url)
			)
		)

	frappe.cache.set_value(cache_key, cloud_id)
	return cloud_id
