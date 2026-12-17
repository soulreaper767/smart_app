app_name = "smart_app"
app_title = "Smart App"
app_publisher = "Smart Chem"
app_description = "Inquiry management and trading workflow automation, built on ERPNext v16."
app_email = "admin@smartchem.local"
app_license = "mit"
app_version = "0.2.0"

# Fixtures
# ------------------
# Roles are hand-authored fixtures so they exist as soon as the app's
# DocTypes (which reference them in their permissions table) are synced.
fixtures = [
	{
		"doctype": "Role",
		"filters": [
			[
				"name",
				"in",
				[
					"Inquiry Manager",
					"Inquiry Officer",
					"Marketer",
					"Inquiry User",
					"Commercial Manager",
					"Commercial Officer",
					"Logistic Manager",
					"Logistic Officer",
				],
			]
		],
	}
]

# Installation
# ------------------
after_install = "smart_app.install.after_install"
after_migrate = "smart_app.install.after_migrate"

# DocType Class Overrides
# ------------------
# Request for Quotation's own on_submit unconditionally emails every
# supplier -- see overrides.py for why that needed a real subclass rather
# than a doc_event (the behaviour is inside the core on_submit method
# itself, not something that runs before/after it).
override_doctype_class = {
	"Request for Quotation": "smart_app.smart_app.overrides.CustomRequestForQuotation",
}

# Permissions
# ------------------
# Commercial Manager/Officer only ever have a reason to see a *submitted*
# Inquiry -- restricted at the doctype level (list view, reports, kanban,
# search, direct URL access), not just via the Number Card filters.
permission_query_conditions = {
	"Inquiry": "smart_app.smart_app.doctype.inquiry.inquiry.get_permission_query_conditions",
}
has_permission = {
	"Inquiry": "smart_app.smart_app.doctype.inquiry.inquiry.has_permission",
}

# Document Events
# ------------------
doc_events = {
	"Employee": {
		"on_update": [
			"smart_app.smart_app.utils.auto_assign_marketer_role",
		],
	},
	"Marketer": {
		"on_update": [
			"smart_app.smart_app.utils.sync_marketer_user_permission",
		],
	},
	"User": {
		"validate": [
			"smart_app.smart_app.utils.sync_inquiry_user_role",
			"smart_app.smart_app.utils.sync_module_profile",
		],
		"on_update": [
			"smart_app.smart_app.utils.sync_marketer_user_permission_for_user",
			"smart_app.smart_app.utils.sync_commercial_officer_user_permission",
		],
	},
	"Quotation": {
		# before_validate, not validate -- AccountsController.validate()
		# calls validate_currency() itself (confirmed against erpnext's own
		# source), and Frappe dispatches doc_events["validate"] hooks only
		# AFTER the controller's own validate() returns (frappe.model.
		# document.Document.hook's own compose(): `fn(self, ...)` -- the
		# controller method -- runs first, hooks run after). A "validate"
		# hook here would always be one step too late to stop
		# validate_currency() from already having thrown. before_validate
		# runs as its own, earlier, complete dispatch (run_method calls
		# "before_validate" fully, then "validate" -- see Document._validate),
		# so this is the one hook point that actually runs early enough.
		"before_validate": "smart_app.smart_app.utils.force_trade_currency_quotation",
		"after_insert": "smart_app.smart_app.utils.update_inquiry_on_quotation_created",
		"on_submit": "smart_app.smart_app.utils.sync_item_prices_from_quotation",
	},
	"Request for Quotation": {
		"on_submit": "smart_app.smart_app.utils.update_inquiry_on_rfq_submit",
	},
	"Supplier Quotation": {
		"on_submit": "smart_app.smart_app.utils.sync_item_prices_from_supplier_quotation",
		# BRD "Inquiry to Supplier Quotation Enhancements" (Dec 12 2026):
		# Customer/HS Code/Manufacturer mandatory-field enforcement -- see
		# validate_supplier_quotation_trading_fields's own docstring.
		"validate": "smart_app.smart_app.utils.validate_supplier_quotation_trading_fields",
	},
	"Purchase Order": {
		# before_validate -- see the identical reasoning on Quotation above.
		"before_validate": "smart_app.smart_app.utils.force_trade_currency_purchase_order",
	},
	"Supplier Comparative Statement": {
		"on_submit": "smart_app.smart_app.utils.advance_inquiry_on_comparative_statement_submit",
	},
	"Item": {
		"validate": [
			"smart_app.smart_app.utils.enforce_single_preferred_supplier",
			"smart_app.smart_app.utils.ensure_item_default_warehouse",
		],
	},
	"Customer": {
		"after_insert": "smart_app.smart_app.utils.create_default_price_list_for_customer",
	},
	"Supplier": {
		"after_insert": "smart_app.smart_app.utils.create_default_price_list_for_supplier",
		"validate": "smart_app.smart_app.utils.ensure_supplier_bank_details",
	},
	"Sales Order": {
		"validate": "smart_app.smart_app.utils.set_inquiry_from_quotation",
	},
	"Sales Invoice": {
		"validate": "smart_app.smart_app.utils.set_inquiry_from_sales_order",
		# Defensive fallback only -- the one real path a Commission
		# Invoice's Sales Invoice ever gets paid through (Payment Entry
		# reconciliation) does NOT fire this; see close_indents_on_full_
		# payment's own docstring (utils.py) and the Payment Entry hook
		# below, which is what actually matters.
		"on_update": "smart_app.smart_app.utils.close_indents_on_sales_invoice_update",
	},
	"Payment Entry": {
		"on_submit": "smart_app.smart_app.utils.close_indents_on_full_payment",
	},
}

# Scheduled Tasks
# ------------------
# Overdue commission reminders (see Commission Invoice's own 48-hour SWIFT-
# copy payment terms) -- the same email the manual "Send Reminder" button
# sends, automatically, once a day, for anything actually overdue.
scheduler_events = {
	"daily": [
		"smart_app.smart_app.utils.send_overdue_commission_reminders",
	],
}
