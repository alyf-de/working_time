# Copyright (c) 2023, ALYF GmbH and contributors
# For license information, please see license.txt

import re

import frappe
from frappe import _
from frappe.model.document import Document


class IssueTracker(Document):
	def validate(self):
		if self.type == "GitHub" and not re.fullmatch(r"github\.com/[^/]+/[^/]+", self.site_url):
			frappe.throw(
				_("For GitHub, the Site URL must have the format {0}.").format(
					frappe.bold("github.com/owner/repo")
				)
			)
