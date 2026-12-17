# Copyright (c) 2026, Smart Chem and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CustomerItemManufacturer(Document):
	def validate(self):
		self.enforce_no_duplicate()

	def enforce_no_duplicate(self):
		"""FR-21: the same (Item, Customer, Manufacturer) combination must
		exist at most once -- otherwise the manufacturer picker on Supplier
		Quotation (get_manufacturers_for_item_customer, utils.py) would offer
		the same name twice for no reason."""
		duplicate = frappe.db.exists(
			"Customer Item Manufacturer",
			{
				"item": self.item,
				"customer": self.customer,
				"manufacturer": self.manufacturer,
				"name": ["!=", self.name],
			},
		)
		if duplicate:
			frappe.throw(
				_(
					"{0} is already linked to Item {1} and Customer {2} (record {3}). "
					"Duplicate Item/Customer/Manufacturer combinations are not allowed."
				).format(self.manufacturer, self.item, self.customer, duplicate)
			)
