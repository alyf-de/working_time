# Copyright (c) 2023, ALYF GmbH and Contributors
# See license.txt

from unittest.mock import patch

import frappe
import responses
from frappe.tests.utils import FrappeTestCase

from working_time.jira_utils import get_jira_issue_summary

JIRA_SITE = "jira-site.example.com"
JIRA_CLOUD_ID = "11111111-2222-3333-4444-555555555555"


class TestJiraSite(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.get_doc(
			{
				"doctype": "Jira Site",
				"site_url": JIRA_SITE,
				"username": "bot",
				"api_token": "secret",
			}
		).insert()

	def setUp(self):
		super().setUp()
		frappe.cache.delete_value(f"working_time:jira_cloud_id:{JIRA_SITE}")

	@responses.activate
	def test_jira_title_comes_from_api_gateway(self):
		# An API token with scopes does not work on the site URL.
		tenant_info_url = f"https://{JIRA_SITE}/_edge/tenant_info"
		issue_url = f"https://api.atlassian.com/ex/jira/{JIRA_CLOUD_ID}/rest/api/2/issue/ABC-1"
		responses.get(tenant_info_url, json={"cloudId": JIRA_CLOUD_ID})
		responses.get(issue_url, json={"fields": {"summary": "Fix login"}})

		self.assertEqual(get_jira_issue_summary(JIRA_SITE, "ABC-1"), "Fix login (ABC-1)")
		self.assertEqual(get_jira_issue_summary(JIRA_SITE, "ABC-1"), "Fix login (ABC-1)")

		# The second lookup uses the cached cloud ID.
		responses.assert_call_count(tenant_info_url, 1)
		responses.assert_call_count(f"{issue_url}?fields=summary", 2)

	@responses.activate
	def test_cloud_id_lookup_failure_is_a_validation_error(self):
		responses.get(f"https://{JIRA_SITE}/_edge/tenant_info", status=404)

		self.assertRaises(frappe.ValidationError, get_jira_issue_summary, JIRA_SITE, "ABC-1")

	@responses.activate
	@patch("working_time.jira_client.get_cloud_id", return_value=JIRA_CLOUD_ID)
	def test_issue_key_must_be_a_jira_key(self, get_cloud_id):
		other_site = "../../../../../other-cloud-id/rest/api/2/issue/ABC-1"
		for key in (other_site, "ABC-1/../ABC-2", "ABC-1?expand=names", "ABC"):
			self.assertRaises(frappe.ValidationError, get_jira_issue_summary, JIRA_SITE, key)

		self.assertEqual(len(responses.calls), 0)

	@responses.activate
	@patch("working_time.jira_client.get_cloud_id", return_value=JIRA_CLOUD_ID)
	def test_issue_key_can_be_a_numeric_jira_id(self, get_cloud_id):
		responses.get(
			f"https://api.atlassian.com/ex/jira/{JIRA_CLOUD_ID}/rest/api/2/issue/10001",
			json={"fields": {"summary": "Fix login"}},
		)

		self.assertEqual(get_jira_issue_summary(JIRA_SITE, "10001"), "Fix login (10001)")
