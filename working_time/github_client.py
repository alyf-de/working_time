# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

"""Read issues from GitHub as a GitHub App.

One private GitHub App, installed on the organization with "All
repositories", gives read access to all repositories of the organization.
**Working Time Settings** holds the App ID and the private key.
"""

import re
import time

import frappe
import jwt
import requests
from frappe import _

API_URL = "https://api.github.com"
HEADERS = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}

# An installation access token is valid for one hour.
TOKEN_CACHE_SECONDS = 50 * 60


def get_issue_title(repository: str, number: str) -> str:
	"""Return the title of an issue or pull request in "owner/repo"."""
	# The token can read all repositories of the owner, so a key like
	# "../other-repo/issues/1" must not reach the URL.
	if not re.fullmatch(r"[1-9][0-9]*", number):
		frappe.throw(_("The issue key {0} is not a GitHub issue number.").format(frappe.bold(number)))

	issue = request("GET", f"/repos/{repository}/issues/{number}", get_installation_token(repository))
	return issue["title"]


def get_installation_token(repository: str) -> str:
	"""Return an installation access token for the owner of the repository.

	The app has one installation per owner, so the token is cached per owner.
	"""
	owner = repository.split("/")[0]
	cache_key = f"working_time:github_installation_token:{owner}"
	token = frappe.cache.get_value(cache_key)
	if token:
		return token

	app_jwt = get_app_jwt()
	installation = request("GET", f"/repos/{repository}/installation", app_jwt)
	access_token = request("POST", f"/app/installations/{installation['id']}/access_tokens", app_jwt)
	token = access_token["token"]
	frappe.cache.set_value(cache_key, token, expires_in_sec=TOKEN_CACHE_SECONDS)
	return token


def get_app_jwt() -> str:
	settings = frappe.get_single("Working Time Settings")
	if not settings.github_app_id:
		frappe.throw(_("Please set the GitHub App ID in {0}.").format(frappe.bold(_("Working Time Settings"))))

	now = int(time.time())
	payload = {
		# Allow for a clock difference to GitHub.
		"iat": now - 60,
		"exp": now + 9 * 60,
		"iss": settings.github_app_id,
	}
	return jwt.encode(payload, settings.get_password("github_private_key"), algorithm="RS256")


def request(method: str, path: str, token: str) -> dict:
	response = requests.request(
		method, f"{API_URL}{path}", headers={**HEADERS, "Authorization": f"Bearer {token}"}, timeout=10
	)

	try:
		response.raise_for_status()
	except requests.HTTPError:
		message = response.json().get("message") or _("Something went wrong.")
		frappe.throw(f"GitHub {path}: {message}")

	return response.json()
