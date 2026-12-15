# Copyright (c) 2026, ALYF GmbH and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class FlexitimeCorrection(Document):
	def before_submit(self):
		existing = frappe.db.exists(
			"Flexitime Correction",
			{"employee": self.employee, "date": self.date, "docstatus": 1, "name": ("!=", self.name)},
		)
		if existing:
			frappe.throw(
				_("Flexitime Correction {0} already sets the balance of {1} on {2}.").format(
					existing, self.employee_name or self.employee, frappe.format(self.date, "Date")
				)
			)
