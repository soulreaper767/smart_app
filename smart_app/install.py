# Copyright (c) 2026, Smart Chem and contributors
# For license information, please see license.txt

"""
Everything needed to make Smart App feel like a native, fully independent
ERPNext workspace is set up here, idempotently, so it can run both on
`after_install` and on every `after_migrate` (self-healing on upgrades).
"""

import json

import frappe

MODULE = "Smart App"

STATUSES = ["Open", "Quotation", "Replied", "Converted", "Lost", "Closed"]

CHART_NAMES = [
	"Inquiries by Status",
	"Inquiries by Marketer",
	"Inquiries by Category",
]

CARD_NAMES = [
	"Open Inquiries",
	"Converted Inquiries",
	"Lost Inquiries",
]

COMMERCIAL_CARD_NAMES = [
	"Submitted Inquiries",
	"Unassigned Inquiries",
	"Assigned Inquiries",
	"Total Suppliers",
	"Open Indents",
	"Outstanding Commission",
	"Pending Comparative Statements",
	"Open Purchase Orders",
]

# Commercial-side Dashboard Charts (not Inquiry-based, so built separately from
# CHART_NAMES / setup_dashboard_charts).
COMMERCIAL_CHART_NAMES = [
	"Suppliers by Country",
	"Indents by Status",
	"Purchase Orders by Status",
	"Commission Invoices by Status",
]

# Logistics-side Number Cards / Dashboard Charts -- Shipment (Stage E), same
# split from COMMERCIAL_CARD_NAMES/COMMERCIAL_CHART_NAMES as the Logistics
# team itself is split from Commercial.
LOGISTICS_CARD_NAMES = [
	"Unassigned Shipments",
	"Open Shipments",
]

LOGISTICS_CHART_NAMES = [
	"Shipments by Status",
]

SHIPMENT_STATUSES = ["Pending Assignment", "Assigned", "In Progress", "Arrived", "Completed"]

COMMERCIAL_STATUSES = [
	"Unassigned",
	"Assigned",
	"RFQ Created",
	"RFQ Sent",
	"Comparative Statement Completed",
	"Quotation Created",
	"Quotation Approved",
	"Shared to Marketer",
]

WORKFLOW_ACTIONS = [
	"Send for Quotation",
	"Mark as Replied",
	"Mark as Lost",
	"Convert",
	"Close",
	"Reopen",
]

MODULE_PROFILE_NAME = "Inquiry Team"

# Only these known ERPNext/HRMS/Webshop/Payments *business* modules are
# hidden for the restricted sidebar. Deliberately a blocklist, not "every
# module except Smart App" — this app has no way to know every module a
# given site has (including ones from apps it's never heard of), and a
# blocklist means an unrecognised module defaults to STAYING VISIBLE rather
# than being silently hidden.
#
# NOTE: on ERPNext v15 the Home workspace's own module is "Setup" (verified
# against a live site), not one of Frappe's core Desk/Core modules as you'd
# expect — so "Setup" must NEVER be in this list, or Home disappears along
# with it. The unavoidable tradeoff: ERP Settings/ERPNext Settings (also
# module "Setup") stay visible in the sidebar too, since Frappe blocks by
# module, not by individual workspace. That's a cosmetic leak, not a real
# access leak — actual permission on those settings doctypes is untouched.
BUSINESS_MODULES_TO_HIDE = [
	"Accounts",
	"Buying",
	"Selling",
	"Stock",
	"CRM",
	"Support",
	"Projects",
	"Assets",
	"Manufacturing",
	"Quality Management",
	"Maintenance",
	"Subcontracting",
	"Bulk Transaction",
	"Loan Management",
	"Regional",
	"HR",
	"Payroll",
	"Recruitment",
	"Performance",
	"Webshop",
	"Payments",
]

SHORTCUTS = [
	{"label": "New Inquiry", "type": "DocType", "link_to": "Inquiry", "doc_view": "New", "color": "#3B82F6"},
	{"label": "Inquiry List", "type": "DocType", "link_to": "Inquiry", "doc_view": "List", "color": "#3B82F6"},
	{
		"label": "Inquiry Kanban",
		"type": "DocType",
		"link_to": "Inquiry",
		"doc_view": "Kanban",
		"kanban_board": "Inquiry Status Board",
		"color": "#22C55E",
	},
	{"label": "Inquiry Report", "type": "DocType", "link_to": "Inquiry", "doc_view": "Report Builder", "color": "#22C55E"},
	{"label": "Inquiry Dashboard", "type": "Dashboard", "link_to": "Inquiry Dashboard", "color": "#F97316"},
	{"label": "Marketer Performance", "type": "Report", "link_to": "Marketer Performance", "color": "#F97316"},
	{"label": "Inquiry Status Summary", "type": "Report", "link_to": "Inquiry Status Summary", "color": "#F97316"},
	{"label": "Customers", "type": "DocType", "link_to": "Customer", "doc_view": "List", "color": "#A855F7"},
	{
		"label": "Inquiry Workflow",
		"type": "URL",
		"url": "/app/workflow/Inquiry Workflow",
		"color": "#A855F7",
	},
	{
		"label": "Mode of Shipment",
		"type": "DocType",
		"link_to": "Inquiry Shipment Mode",
		"doc_view": "List",
		"color": "#94A3B8",
	},
	{
		"label": "Mode of Payment",
		"type": "DocType",
		"link_to": "Inquiry Payment Mode",
		"doc_view": "List",
		"color": "#94A3B8",
	},
	{
		"label": "Incoterms",
		"type": "DocType",
		"link_to": "Inquiry Incoterm",
		"doc_view": "List",
		"color": "#94A3B8",
	},
	{
		"label": "Inquiry Category",
		"type": "DocType",
		"link_to": "Inquiry Category",
		"doc_view": "List",
		"color": "#94A3B8",
	},
]

COMMERCIAL_SHORTCUTS = [
	{
		"label": "Commercial Pipeline",
		"type": "DocType",
		"link_to": "Inquiry",
		"doc_view": "Kanban",
		"kanban_board": "Commercial Pipeline",
		"color": "#3B82F6",
	},
	{
		"label": "Commercial Assignment Overview",
		"type": "Report",
		"link_to": "Commercial Assignment Overview",
		"color": "#3B82F6",
	},
	{"label": "Suppliers", "type": "DocType", "link_to": "Supplier", "doc_view": "List", "color": "#22C55E"},
	{"label": "Quotations", "type": "DocType", "link_to": "Quotation", "doc_view": "List", "color": "#22C55E"},
	{
		"label": "Requests for Quotation",
		"type": "DocType",
		"link_to": "Request for Quotation",
		"doc_view": "List",
		"color": "#22C55E",
	},
	{
		"label": "Supplier Quotations",
		"type": "DocType",
		"link_to": "Supplier Quotation",
		"doc_view": "List",
		"color": "#22C55E",
	},
	{
		"label": "Supplier Comparative Statements",
		"type": "DocType",
		"link_to": "Supplier Comparative Statement",
		"doc_view": "List",
		"color": "#22C55E",
	},
	{
		"label": "Customer Item Manufacturers",
		"type": "DocType",
		"link_to": "Customer Item Manufacturer",
		"doc_view": "List",
		"color": "#22C55E",
	},
	{"label": "Purchase Orders", "type": "DocType", "link_to": "Purchase Order", "doc_view": "List", "color": "#A855F7"},
	{"label": "Sales Orders", "type": "DocType", "link_to": "Sales Order", "doc_view": "List", "color": "#A855F7"},
	{
		"label": "Sales Invoices",
		"type": "DocType",
		"link_to": "Sales Invoice",
		"doc_view": "List",
		"color": "#A855F7",
	},
	{"label": "Indents", "type": "DocType", "link_to": "Indent", "doc_view": "List", "color": "#A855F7"},
	{
		"label": "Commission Invoices",
		"type": "DocType",
		"link_to": "Commission Invoice",
		"doc_view": "List",
		"color": "#EAB308",
	},
	{
		"label": "Indent Register",
		"type": "Report",
		"link_to": "Indent Register",
		"color": "#F97316",
	},
	{
		"label": "Commission Register",
		"type": "Report",
		"link_to": "Commission Register",
		"color": "#F97316",
	},
	{
		"label": "Commercial Dashboard",
		"type": "Dashboard",
		"link_to": "Commercial Dashboard",
		"color": "#F97316",
	},
	{
		"label": "Item Purchase History",
		"type": "Report",
		"link_to": "Item-wise Purchase History",
		"color": "#F97316",
	},
	{
		"label": "Supplier Quotation Comparison",
		"type": "Report",
		"link_to": "Supplier Quotation Comparison",
		"color": "#F97316",
	},
]

# Logistics team (Logistic Manager / Logistic Officer): Stage E of the
# trading desk process (see shipment.py) -- picks up a submitted Indent's
# Shipment, assigns a region/officer, and tracks BC/LC/TT through to the
# payment swift. Separate section from COMMERCIAL_SHORTCUTS since it's a
# distinct downstream team (same split as Commercial itself from Inquiry).
LOGISTICS_SHORTCUTS = [
	{
		"label": "Shipments",
		"type": "DocType",
		"link_to": "Shipment",
		"doc_view": "Kanban",
		"kanban_board": "Shipment Status Board",
		"color": "#0EA5E9",
	},
	{
		"label": "Shipment List",
		"type": "DocType",
		"link_to": "Shipment",
		"doc_view": "List",
		"color": "#0EA5E9",
	},
	{
		"label": "Shipment Regions",
		"type": "DocType",
		"link_to": "Shipment Region",
		"doc_view": "List",
		"color": "#94A3B8",
	},
	{
		"label": "Logistics Dashboard",
		"type": "Dashboard",
		"link_to": "Logistics Dashboard",
		"color": "#F97316",
	},
]


def after_install():
	setup()


def after_migrate():
	setup()


def setup():
	run_step(cleanup_retired_artifacts, "cleanup of retired estimated_value chart/card")
	run_step(ensure_roles, "roles")
	run_step(grant_master_data_access, "customer/item/employee access")
	run_step(grant_commercial_access, "commercial team access")
	run_step(grant_logistics_access, "logistics team access")
	run_step(seed_master_data, "master data")
	run_step(setup_indent_masters, "indent trade term master data")
	run_step(setup_shipment_masters, "shipment region master data")
	run_step(setup_supplier_bank_fields, "supplier bank detail fields (for Indent)")
	run_step(setup_customer_marketer_field, "customer marketer field")
	run_step(setup_commission_billing_field, "commission billing field (customer represents supplier)")
	run_step(setup_commission_income_item, "commission income item (for the auto-generated Sales Invoice)")
	run_step(setup_usd_trade_accounts, "US$ Debtors/Creditors accounts (Quotation/PO/Indent forced to USD)")
	run_step(setup_workflow, "workflow")
	run_step(setup_kanban_board, "kanban board")
	run_step(setup_shipment_kanban, "shipment kanban board")
	run_step(setup_dashboard_charts, "dashboard charts")
	run_step(setup_commercial_charts, "commercial dashboard charts (suppliers, indents)")
	run_step(setup_logistics_charts, "logistics dashboard charts (shipments)")
	run_step(setup_number_cards, "number cards")
	run_step(setup_commercial_overview, "commercial overview (cards + kanban + report)")
	run_step(setup_logistics_overview, "logistics overview (cards)")
	run_step(setup_dashboard, "dashboard")
	run_step(setup_commercial_dashboard, "commercial dashboard")
	run_step(setup_logistics_dashboard, "logistics dashboard")
	run_step(setup_reports, "reports")
	run_step(setup_print_format, "print format")
	run_step(setup_inquiry_comments_print_format, "inquiry print format (with comments)")
	run_step(setup_indent_print_format, "indent print format")
	run_step(setup_letter_head, "corporate letterhead (default, all print formats)")
	run_step(setup_workspace, "workspace")
	run_step(hide_manufacturing_workspace, "hide Manufacturing workspace from desk sidebar")
	run_step(add_home_workspace_shortcut, "home workspace shortcut")
	run_step(grant_inquiry_manager_workflow_access, "inquiry manager workflow access")
	run_step(setup_module_profile, "restricted module profile")
	run_step(setup_quotation_integration, "quotation get-items-from + create-rfq integration")
	run_step(
		setup_supplier_quotation_trading_fields,
		"supplier quotation customer/hs code/manufacturer fields (BRD Dec 2026)",
	)
	run_step(setup_supplier_quotation_print_format, "supplier quotation print format (BRD Dec 2026)")
	run_step(setup_sales_pipeline_integration, "sales order/invoice get-items-from + create-indent integration")
	run_step(setup_item_master_columns, "item master columns (UOM/pharmacopeia/grade)")
	run_step(setup_item_variant_dropdowns, "pharmacopeia/grade as editable dropdowns everywhere")
	run_step(setup_item_supplier_customization, "multi-supplier management on Item (type/preferred)")
	run_step(setup_test_users, "test users")
	run_step(backfill_test_user_roles, "backfill test user roles")
	run_step(backfill_commercial_manager_inquiry_user_role, "backfill Inquiry User role for Commercial Manager")
	run_step(backfill_commercial_status, "backfill blank/stuck commercial_status on existing Inquiries")
	run_step(backfill_comparative_status, "backfill blank comparative_status on existing Comparative Statements")
	run_step(
		backfill_commission_invoice_indent_value,
		"backfill blank indent_value on existing Commission Invoices (never set until 2026-11-13)",
	)
	run_step(backfill_commission_status, "backfill blank commission_status on existing Commission Invoices")
	run_step(backfill_indent_status, "backfill blank/stuck indent_status on existing Indents")
	run_step(backfill_party_price_lists, "backfill default Price Lists for existing Customers/Suppliers")
	run_step(backfill_item_default_warehouse, "backfill default warehouse on existing stock Items")
	run_step(backfill_supplier_bank_details, "backfill supplier bank details (for Indent)")
	run_step(backfill_convert_inquiry_marketer_to_marketer_doctype, "convert Inquiry.marketer from Employee to Marketer")
	run_step(backfill_cleanup_stale_employee_marketer_permissions, "cleanup stale Employee-based marketer User Permissions")
	run_step(backfill_rfq_quotation_links, "backfill quotation link on existing Requests for Quotation")
	run_step(setup_email_branding, "email footer branding")
	run_step(setup_email_templates, "RFQ email template")

	frappe.db.commit()
	frappe.clear_cache()


def run_step(fn, label):
	try:
		fn()
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title=f"Smart App setup: {label} failed")
		print(f"[smart_app] WARNING: could not set up {label} automatically. See Error Log for details.")


# ---------------------------------------------------------------------------
# Roles
# ---------------------------------------------------------------------------


def ensure_roles():
	# "Inquiry User" is an internal umbrella role (auto-synced onto any user who
	# holds Inquiry Manager / Inquiry Officer / Marketer, see utils.py) used only
	# to satisfy the Inquiry Workflow's mandatory single-role "allow_edit" slot
	# for the active states — it carries no DocType permissions of its own.
	#
	# Commercial Manager / Commercial Officer are a separate, downstream team:
	# they only ever see Inquiries once submitted (see Inquiry's permissions
	# and utils.sync_commercial_officer_user_permission), so they're
	# deliberately NOT part of the Inquiry-role set above.
	#
	# Logistic Manager / Logistic Officer are a third, further-downstream
	# team: Stage E of the trading desk process (see shipment.py) -- they
	# only ever see an Indent once it's submitted (read-only, see its own
	# doctype permissions), and own the Shipment record from there.
	for role in (
		"Inquiry Manager",
		"Inquiry Officer",
		"Marketer",
		"Inquiry User",
		"Commercial Manager",
		"Commercial Officer",
		"Logistic Manager",
		"Logistic Officer",
	):
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(
				ignore_permissions=True
			)


# ---------------------------------------------------------------------------
# Access to Customer / Item / Employee for whoever creates Inquiries
# ---------------------------------------------------------------------------


def grant_master_data_access():
	"""None of Inquiry Officer / Marketer / Inquiry Manager have any
	permission on the core doctypes Inquiry links to out of the box, which
	makes those Link fields unusable (Frappe blocks Link search/select
	without at least `select` on the target doctype, and some client-side
	lookups need full `read`). Audited against every Link field on Inquiry:
	inquiry_source (Customer), items.item (Item), marketer (Employee),
	inquiry_officer (User), company (Company), currency (Currency),
	referred_party_country (Country), plus contact_person/customer_address
	(Contact/Address, Permission Level 1 — Inquiry Manager only, matching
	who can even see those fields on the form).

	Grants are least-privilege per role, with one deliberate exception:
	  - Customer: select+read+create so a Customer can be found or quick-
	    created right from the Inquiry form (Inquiry Manager also gets write,
	    for corrections).
	  - Item: select+read+create for all three — Inquiry is frequently about
	    a brand-new product (see the NPD category), so frontline staff need
	    to be able to add a new Item inline, not just select existing ones.
	  - Employee: select+read+create+write for all three, matching the
	    standard "+ Create a New Employee" quick-create in the Marketer link
	    field's own dropdown, the same experience every other Link field in
	    this app has. This does expose standard Employee fields (not
	    Employee-sensitive payroll/salary data, which lives in separate
	    doctypes this app is never granted), which is a wider surface than
	    the original select-only design — accepted deliberately so the
	    create-a-Marketer flow matches core ERPNext's own UX instead of a
	    bespoke dialog. Whenever an Employee gets a `user_id` linked by
	    someone holding an Inquiry role, `auto_assign_marketer_role` (Employee
	    on_update, in utils.py) automatically grants that user the Marketer
	    role, since linking a user from this app's context only makes sense
	    if they're meant to become a Marketer.
	  - Company / Currency / Country / User: select+read for everyone who
	    can create an Inquiry — these are plain reference data, no
	    create/write needed.
	  - Contact / Address: Inquiry Manager only, matching the Permission
	    Level 1 restriction that already hides those fields from Inquiry
	    Officer/Marketer on the form itself -- full select+read+write+
	    create, not read-only, since Inquiry Manager also needs to actually
	    manage the underlying Contact/Address records (from a Customer's
	    own form, or their list views directly), not just see them on an
	    Inquiry. Read-only here was a real bug, not a deliberate
	    restriction: it meant nobody except System Manager could ever
	    create an Address/Contact at all, site-wide.
	"""
	for role in ("Inquiry Officer", "Marketer", "Inquiry Manager"):
		_grant_custom_docperm("Employee", role, select=1, read=1, create=1, write=1)
		_grant_custom_docperm("Company", role, select=1, read=1)
		_grant_custom_docperm("Currency", role, select=1, read=1)
		_grant_custom_docperm("Country", role, select=1, read=1)
		_grant_custom_docperm("User", role, select=1, read=1)

	for role in ("Inquiry Officer", "Marketer"):
		_grant_custom_docperm("Customer", role, select=1, read=1, create=1)
		_grant_custom_docperm("Item", role, select=1, read=1, create=1)

	_grant_custom_docperm("Customer", "Inquiry Manager", select=1, read=1, write=1, create=1)
	_grant_custom_docperm("Item", "Inquiry Manager", select=1, read=1, create=1)
	# write+create, not just select+read -- Permission Level 1 on Inquiry
	# only controls whether Inquiry Manager can see/edit contact_person/
	# customer_address *on the Inquiry form itself*; it has nothing to do
	# with managing the underlying Contact/Address doctypes directly (e.g.
	# from a Customer's own form, or the Address/Contact list view), which
	# was never granted at all -- a real "list is empty, New is blocked"
	# bug, not a deliberate restriction like the Officer/Marketer one
	# below.
	_grant_custom_docperm("Contact", "Inquiry Manager", select=1, read=1, write=1, create=1)
	_grant_custom_docperm("Address", "Inquiry Manager", select=1, read=1, write=1, create=1)


# ---------------------------------------------------------------------------
# Commercial team (Commercial Manager / Commercial Officer): they take a
# submitted Inquiry, generate a Quotation from it, then a Request for
# Quotation to the suppliers of its items -- or, in parallel, a Sales Order
# and Sales Invoice straight to the customer, followed by an Indent (see
# setup_sales_pipeline_integration below). None of the core doctypes either
# flow touches (Quotation, Request for Quotation, Sales Order, Sales
# Invoice, Supplier, Supplier Quotation, plus Item/Company/Currency/
# Customer/Contact which they all need) are granted to any role in this app
# by default.
# ---------------------------------------------------------------------------


def grant_commercial_access():
	reference_data = (
		"Item",
		"Company",
		"Currency",
		"Customer",
		"UOM",
		"Sales Taxes and Charges Template",
		"Purchase Taxes and Charges Template",
		"Terms and Conditions",
		"User",  # Commercial Manager needs this to search for a Commercial Officer to assign
		# Every one of these is read internally by BuyingController/
		# SellingController's own set_missing_values/get_party_details
		# (core ERPNext) the moment a Purchase Order/Sales Order is built or
		# saved -- e.g. Warehouse via the Item's default warehouse, Cost
		# Center/Mode of Payment/Payment Terms Template via Company
		# defaults. None of these were ever granted before, so a Commercial
		# Officer with otherwise-correct Purchase Order/Sales Order rights
		# could still hit a permission error on one of these as a side
		# effect of a core method they never call directly.
		"Warehouse",
		"Cost Center",
		"Mode of Payment",
		"Payment Terms Template",
		"Shipping Rule",
	)
	for role in ("Commercial Officer", "Commercial Manager"):
		for doctype in reference_data:
			_grant_custom_docperm(doctype, role, select=1, read=1)

		# create+write, not just select+read -- sourcing routinely turns up
		# a supplier not yet on file, and neither role could add one before
		# this (both were select+read only), a real bottleneck for a
		# trading business whose whole buying pipeline runs on this list.
		_grant_custom_docperm("Supplier", role, select=1, read=1, write=1, create=1, print=1, export=1, report=1)

		# create+write, not just select+read -- every new Customer/Supplier
		# needs a Contact/Address attached, and neither role could ever add
		# one before this (both were select+read only, grouped in with
		# genuinely static reference data like Currency/UOM above, which
		# this isn't). This was the actual cause of "CRM > Address" looking
		# empty with no way to add one: nobody except System Manager/
		# Inquiry Manager had create rights on Address at all.
		_grant_custom_docperm("Contact", role, select=1, read=1, write=1, create=1, print=1, export=1, report=1)
		_grant_custom_docperm("Address", role, select=1, read=1, write=1, create=1, print=1, export=1, report=1)

		# Multi-price management (see ensure_default_price_list /
		# sync_item_prices_from_* in utils.py): the automatic sync itself
		# runs with ignore_permissions=True, but the Commercial team still
		# needs to browse/adjust the auto-maintained Price Lists and Item
		# Prices directly from the desk.
		for doctype in ("Price List", "Item Price"):
			_grant_custom_docperm(
				doctype, role, select=1, read=1, write=1, create=1, report=1, export=1,
			)

		# Commercial Officer generates and submits these; Commercial Manager
		# gets everything Officer does PLUS cancel/amend/delete, for
		# oversight -- correcting a wrongly-raised document is a Manager-
		# level action, matching the tiered create-vs-correct split Indent's
		# own doctype permissions already use (its JSON grants Commercial
		# Manager amend+cancel+delete, Officer only amend+create+submit).
		# Sales Order / Sales Invoice are the parallel direct-sale pipeline
		# (Inquiry -> Quotation -> Sales Order -> Sales Invoice) this same
		# team runs alongside the buying side (paperwork only -- see the
		# module docstring above setup_sales_pipeline_integration for why
		# this app's own revenue never comes from here). Payment Entry is
		# for Commission Invoice's own "Create > Payment"/"Write Off"
		# actions -- the automatic ones run with ignore_permissions=True,
		# but a Commercial Officer/Manager finishing one by hand (or
		# recording any other payment) needs real create/write here.
		# Purchase Order and Supplier Comparative Statement are both part of
		# the buying pipeline's own "Create" automation (Quotation -> RFQ ->
		# Comparative Statement -> Purchase Order/Indent, see
		# supplier_comparative_statement.py) -- full create/write/submit,
		# not just select+read, since the Commercial team is the one who
		# actually raises and submits both from those buttons. Supplier
		# Quotation needs submit=1 too: a Commercial Officer can log a
		# phone/email supplier reply manually instead of via the RFQ portal,
		# and _get_rfq_quotation_rates (supplier_comparative_statement.py)
		# only ever reads docstatus=1 rows -- create-but-can't-submit would
		# mean that manually-logged reply never reaches the Comparative
		# Statement at all.
		perms = dict(
			select=1, read=1, write=1, create=1, submit=1, print=1, email=1, report=1, export=1,
		)
		if role == "Commercial Manager":
			perms.update(cancel=1, amend=1, delete=1)
		for doctype in (
			"Quotation",
			"Request for Quotation",
			"Sales Order",
			"Sales Invoice",
			"Payment Entry",
			"Purchase Order",
			"Supplier Comparative Statement",
			"Supplier Quotation",
		):
			_grant_custom_docperm(doctype, role, **perms)

	_grant_core_report_access()


def _grant_core_report_access():
	"""Item-wise Purchase History and Supplier Quotation Comparison are core
	ERPNext reports ("see the last buying — supplier, when, at what rate"
	and "a comparative statement when replies are received against an RFQ")
	-- both already exist, so just extend their own `roles` restriction
	list rather than rebuilding either report from scratch."""
	for report_name in ("Item-wise Purchase History", "Supplier Quotation Comparison"):
		if not frappe.db.exists("Report", report_name):
			continue
		report = frappe.get_doc("Report", report_name)
		existing_roles = {r.role for r in report.get("roles")}
		changed = False
		for role in ("Commercial Officer", "Commercial Manager"):
			if role not in existing_roles:
				report.append("roles", {"role": role})
				changed = True
		if changed:
			report.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Logistic Manager / Logistic Officer: Stage E of the trading desk process
# (see shipment.py) -- region assignment, BC/LC/TT, Form 5, shipment plan/
# documents, Airway Bill, DRAP NOC, DHL arrival, payment swift. Shipment and
# Shipment Region are this app's own doctypes, so their actual role
# permissions are baked straight into their own doctype JSON (same
# convention as Indent/Commission Invoice); the only thing granted here is
# access to a core reference doctype this app doesn't own.
# ---------------------------------------------------------------------------


def grant_logistics_access():
	# Logistic Manager needs to search Users by role when assigning a
	# Logistic Officer (see get_logistic_officers/assign_logistic_officer,
	# shipment.py) -- the custom link-query function alone isn't enough;
	# Commercial Manager needed the same explicit grant for the identical
	# reason (assign_commercial_officer).
	_grant_custom_docperm("User", "Logistic Manager", select=1, read=1)


# ---------------------------------------------------------------------------
# Retired artifacts: estimated_value/currency were removed from Inquiry, so
# the chart/card built on them are cleaned up too. Safe to run every
# migrate — becomes a no-op once cleaned up on a given site.
# ---------------------------------------------------------------------------


def cleanup_retired_artifacts():
	retired_chart = "Estimated Value Trend"
	retired_card = "Open Pipeline Value"

	if frappe.db.exists("Dashboard", "Inquiry Dashboard"):
		dashboard = frappe.get_doc("Dashboard", "Inquiry Dashboard")
		changed = False

		charts = [c for c in dashboard.get("charts") if c.chart != retired_chart]
		if len(charts) != len(dashboard.get("charts")):
			dashboard.set("charts", charts)
			changed = True

		cards = [c for c in dashboard.get("cards") if c.card != retired_card]
		if len(cards) != len(dashboard.get("cards")):
			dashboard.set("cards", cards)
			changed = True

		if changed:
			dashboard.save(ignore_permissions=True)

	if frappe.db.exists("Workspace", "Smart App"):
		workspace = frappe.get_doc("Workspace", "Smart App")
		changed = False

		charts = [c for c in workspace.get("charts") if c.chart_name != retired_chart]
		if len(charts) != len(workspace.get("charts")):
			workspace.set("charts", charts)
			changed = True

		cards = [c for c in workspace.get("number_cards") if c.number_card_name != retired_card]
		if len(cards) != len(workspace.get("number_cards")):
			workspace.set("number_cards", cards)
			changed = True

		content = json.loads(workspace.content or "[]")
		new_content = [
			b
			for b in content
			if not (b.get("type") == "chart" and b.get("data", {}).get("chart_name") == retired_chart)
			and not (
				b.get("type") == "number_card" and b.get("data", {}).get("number_card_name") == retired_card
			)
		]
		if len(new_content) != len(content):
			workspace.content = json.dumps(new_content)
			changed = True

		if changed:
			workspace.save(ignore_permissions=True)

	if frappe.db.exists("Dashboard Chart", retired_chart):
		frappe.delete_doc("Dashboard Chart", retired_chart, ignore_permissions=True, force=True)
	if frappe.db.exists("Number Card", retired_card):
		frappe.delete_doc("Number Card", retired_card, ignore_permissions=True, force=True)


# ---------------------------------------------------------------------------
# Master data (all editable by Inquiry Manager from their respective lists)
# ---------------------------------------------------------------------------


def seed_master_data():
	_seed("Inquiry Shipment Mode", "mode_name", ["By Air", "By Sea"])
	_seed(
		"Inquiry Payment Mode",
		"mode_name",
		[
			"LC",
			"TT",
			"BC",
			"DA - 15 Days",
			"DA - 30 Days",
			"DA - 45 Days",
			"DA - 60 Days",
			"DA - 90 Days",
			"DA - Above 90 Days",
			# Also used by Indent's own "Payment Terms" field (see
			# setup_indent_masters) -- Indent's sample template quotes
			# "DP AT SIGHT", which this list didn't otherwise carry.
			"DP AT SIGHT",
			"LC AT SIGHT",
		],
	)
	_seed("Inquiry Category", "category_name", ["NPD - New Product Development", "Commercial"])

	incoterms = {
		"EXW": "Ex Works",
		"FOB": "Free On Board",
		"CIF": "Cost, Insurance and Freight",
		"CFR": "Cost and Freight",
		"CNF": "Cost and Freight (C&F)",
		"DDP": "Delivered Duty Paid",
		# Also used by Indent's own "Incoterm" field (see
		# setup_indent_masters) -- Indent's sample template quotes "CPT".
		"CPT": "Carriage Paid To",
	}
	for code, description in incoterms.items():
		if not frappe.db.exists("Inquiry Incoterm", code):
			frappe.get_doc(
				{"doctype": "Inquiry Incoterm", "incoterm_code": code, "description": description}
			).insert(ignore_permissions=True)


def _seed(doctype, fieldname, values):
	for value in values:
		if not frappe.db.exists(doctype, value):
			frappe.get_doc({"doctype": doctype, fieldname: value}).insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Indent Trade Term: one manager-editable master list backing five of
# Indent's own "Terms & Conditions" grid fields (Port of Loading,
# Destination, Origin, Packing, Lead Time -- each just scoped to its own
# term_type via a Link query, see indent.js), the same way Inquiry Shipment
# Mode / Payment Mode / Incoterm / Category already back Inquiry's own
# dropdowns. Payment Terms and Incoterm reuse those existing master lists
# directly instead (see the "DP AT SIGHT" / "CPT" additions in
# seed_master_data) rather than duplicating them here.
# ---------------------------------------------------------------------------

INDENT_TRADE_TERM_SEED = {
	"Port of Loading": ["Any Chinese Airport", "Any Chinese Seaport"],
	"Destination": ["Lahore Airport, Pakistan", "Karachi Port, Pakistan"],
	"Origin": ["China", "India", "Pakistan"],
	"Packing": ["Export Standard"],
	"Lead Time": ["1-2 Weeks", "3-4 Weeks", "5-6 Weeks", "7-8 Weeks"],
}


def setup_indent_masters():
	if not frappe.db.exists("DocType", "Indent Trade Term"):
		return
	for term_type, values in INDENT_TRADE_TERM_SEED.items():
		for value in values:
			if not frappe.db.exists("Indent Trade Term", {"term_type": term_type, "value": value}):
				frappe.get_doc(
					{"doctype": "Indent Trade Term", "term_type": term_type, "value": value}
				).insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Shipment Region: the manager-editable master list backing Shipment's own
# `region` field (step 12, "assignment of region wise shipments") -- same
# shape as Indent Trade Term above, edited by Logistic Manager from its own
# list view rather than a fixed Select, so a new sourcing region doesn't
# need a code change.
# ---------------------------------------------------------------------------

SHIPMENT_REGION_SEED = ["China", "Far East", "South Asia", "Middle East", "Europe", "Americas"]


def setup_shipment_masters():
	if not frappe.db.exists("DocType", "Shipment Region"):
		return
	for region_name in SHIPMENT_REGION_SEED:
		if not frappe.db.exists("Shipment Region", region_name):
			frappe.get_doc({"doctype": "Shipment Region", "region_name": region_name}).insert(
				ignore_permissions=True
			)


# ---------------------------------------------------------------------------
# Workflow
# ---------------------------------------------------------------------------


def setup_workflow():
	"""Reconciles states/transitions on every run (not just create-once), so
	a correction here (like the allow_edit unification below) self-heals on
	an already-created Workflow instead of being stuck with whatever was set
	the first time this ran."""
	_ensure_workflow_masters()

	# Status changes are Inquiry Manager (+ System Manager, implicitly, via
	# the Administrator/System Manager bypass) only -- see inquiry_status's
	# own permlevel 2 in inquiry.json, which backs this up at the field
	# level too (an Inquiry Officer/Marketer clicking a transition that
	# somehow still fired would have the change silently reverted on save,
	# per Frappe's own reset_values_if_no_permlevel_access -- but keeping
	# the transitions themselves manager_only means they never see a button
	# that wouldn't work in the first place). Every transition uses the
	# same role for this reason -- there's no longer an "all_roles" tier.
	manager_only = ["Inquiry Manager"]

	# Every state uses the same "Inquiry User" umbrella role (auto-synced
	# onto anyone holding Inquiry Officer/Marketer/Inquiry Manager, and onto
	# Commercial Manager too -- see sync_inquiry_user_role in utils.py).
	# States used to lock down Converted/Lost/Closed to Inquiry Manager only,
	# but allow_edit applies to the WHOLE document, not just inquiry_status --
	# that blocked Commercial Manager from ever setting commercial_officer
	# once an Inquiry reached one of those statuses, which matters more than
	# the extra strictness was worth. DocPerm-level and Permission Level 1/2
	# restrictions still apply regardless of workflow state.
	edit_role_by_state = {state: "Inquiry User" for state in STATUSES}

	transitions = [
		("Open", "Send for Quotation", "Quotation", manager_only),
		("Open", "Mark as Replied", "Replied", manager_only),
		("Quotation", "Mark as Replied", "Replied", manager_only),
		("Open", "Mark as Lost", "Lost", manager_only),
		("Quotation", "Mark as Lost", "Lost", manager_only),
		("Replied", "Mark as Lost", "Lost", manager_only),
		("Replied", "Convert", "Converted", manager_only),
		("Converted", "Close", "Closed", manager_only),
		("Lost", "Close", "Closed", manager_only),
		("Closed", "Reopen", "Open", manager_only),
	]

	if frappe.db.exists("Workflow", "Inquiry Workflow"):
		workflow = frappe.get_doc("Workflow", "Inquiry Workflow")
	else:
		workflow = frappe.new_doc("Workflow")
		workflow.workflow_name = "Inquiry Workflow"
		workflow.document_type = "Inquiry"
		workflow.workflow_state_field = "inquiry_status"
		workflow.is_active = 1
		workflow.send_email_alert = 0

	changed = workflow.is_new()

	states_by_name = {s.state: s for s in workflow.get("states")}
	for state in STATUSES:
		if state in states_by_name:
			row = states_by_name[state]
			if row.allow_edit != edit_role_by_state[state] or row.doc_status != "0":
				row.allow_edit = edit_role_by_state[state]
				row.doc_status = "0"
				changed = True
		else:
			workflow.append("states", {"state": state, "doc_status": "0", "allow_edit": edit_role_by_state[state]})
			changed = True

	# Rebuilt from `transitions` on every run (not just added-to) -- a
	# purely additive reconcile would have left Inquiry Officer/Marketer's
	# old transition rows in place forever once they were narrowed to
	# manager_only above, since nothing would ever have removed them.
	wanted_transitions = {
		(from_state, action, next_state, role)
		for from_state, action, next_state, roles in transitions
		for role in roles
	}
	existing_transitions = {
		(t.state, t.action, t.next_state, t.allowed) for t in workflow.get("transitions")
	}
	if wanted_transitions != existing_transitions:
		workflow.set("transitions", [])
		for from_state, action, next_state, role in sorted(wanted_transitions):
			workflow.append(
				"transitions",
				{
					"state": from_state,
					"action": action,
					"next_state": next_state,
					"allowed": role,
					"allow_self_approval": 1,
				},
			)
		changed = True

	if workflow.is_new():
		workflow.insert(ignore_permissions=True)
	elif changed:
		workflow.save(ignore_permissions=True)


def _ensure_workflow_masters():
	"""Workflow Document State.state / Workflow Transition.action(+state+next_state)
	are Links to Workflow State / Workflow Action Master respectively, and must
	exist before the Workflow document referencing them can be saved."""
	for state in STATUSES:
		if not frappe.db.exists("Workflow State", state):
			frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": state}).insert(
				ignore_permissions=True
			)
	for action in WORKFLOW_ACTIONS:
		if not frappe.db.exists("Workflow Action Master", action):
			frappe.get_doc(
				{"doctype": "Workflow Action Master", "workflow_action_name": action}
			).insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Kanban Board
# ---------------------------------------------------------------------------


def setup_kanban_board():
	if frappe.db.exists("Kanban Board", "Inquiry Status Board"):
		return

	board = frappe.new_doc("Kanban Board")
	board.kanban_board_name = "Inquiry Status Board"
	board.reference_doctype = "Inquiry"
	board.field_name = "inquiry_status"
	for status in STATUSES:
		board.append("columns", {"column_name": status})
	board.insert(ignore_permissions=True)


def setup_shipment_kanban():
	if not frappe.db.exists("DocType", "Shipment") or frappe.db.exists(
		"Kanban Board", "Shipment Status Board"
	):
		return

	board = frappe.new_doc("Kanban Board")
	board.kanban_board_name = "Shipment Status Board"
	board.reference_doctype = "Shipment"
	board.field_name = "shipment_status"
	for status in SHIPMENT_STATUSES:
		board.append("columns", {"column_name": status})
	board.insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Dashboard Charts
# ---------------------------------------------------------------------------


def setup_dashboard_charts():
	charts = [
		{
			"chart_name": "Inquiries by Status",
			"chart_type": "Group By",
			"group_by_type": "Count",
			"group_by_based_on": "inquiry_status",
			"type": "Donut",
		},
		{
			"chart_name": "Inquiries by Marketer",
			"chart_type": "Group By",
			"group_by_type": "Count",
			"group_by_based_on": "marketer",
			"type": "Bar",
		},
		{
			"chart_name": "Inquiries by Category",
			"chart_type": "Group By",
			"group_by_type": "Count",
			"group_by_based_on": "category",
			"type": "Pie",
		},
	]
	for c in charts:
		if frappe.db.exists("Dashboard Chart", c["chart_name"]):
			continue
		chart = frappe.new_doc("Dashboard Chart")
		chart.chart_name = c["chart_name"]
		chart.chart_type = c["chart_type"]
		chart.document_type = "Inquiry"
		chart.based_on = "inquiry_date"
		chart.value_based_on = c.get("value_based_on")
		chart.group_by_type = c.get("group_by_type")
		chart.group_by_based_on = c.get("group_by_based_on")
		chart.type = c["type"]
		chart.timeseries = c.get("timeseries", 0)
		chart.time_interval = c.get("time_interval", "Yearly")
		chart.timespan = c.get("timespan", "Last Year")
		chart.filters_json = "[]"
		chart.is_public = 1
		chart.module = MODULE
		chart.insert(ignore_permissions=True)


def setup_commercial_charts():
	"""Commercial-side charts: a breakdown of the supplier master (see
	smart_app.supplier_import) by country, plus a status-breakdown donut for
	every buying/revenue doctype the Commercial team works (Indent,
	Purchase Order, Commission Invoice). Kept separate from
	setup_dashboard_charts because none of these are Inquiry-based (no
	`based_on` date field), so they'd need special-casing in that loop."""
	if not frappe.db.exists("DocType", "Supplier"):
		return

	# Real bug, found 2026-12-01: this used to be `if ...: return` --
	# a whole-function early exit the moment "Suppliers by Country" alone
	# existed, on the false assumption that meant every chart below it
	# had already been created too. In practice "Suppliers by Country" is
	# the one that always succeeds first, so from the very next migrate
	# after that, this guard short-circuited the function before the
	# Indent/Purchase Order/Commission Invoice charts below were ever
	# even attempted -- regardless of whether THEY existed yet. Scoped to
	# just this one chart now, matching the other three below.
	if not frappe.db.exists("Dashboard Chart", "Suppliers by Country"):
		try:
			chart = frappe.new_doc("Dashboard Chart")
			chart.chart_name = "Suppliers by Country"
			chart.chart_type = "Group By"
			chart.document_type = "Supplier"
			chart.group_by_type = "Count"
			chart.group_by_based_on = "country"
			chart.type = "Donut"
			chart.filters_json = json.dumps([["Supplier", "disabled", "=", 0]])
			chart.is_public = 1
			chart.module = MODULE
			chart.insert(ignore_permissions=True)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="setup_commercial_charts: Suppliers by Country")

	# Each of the three charts below is wrapped in its own try/except --
	# confirmed live (2026-11-30) that a single chart's insert() failing
	# (e.g. a stale frappe.db.exists("DocType", ...) read mid-migrate,
	# since this whole function runs inside one long migrate transaction,
	# not a fresh request) aborted the rest of this function outright, so
	# every chart declared AFTER the failing one silently never even got
	# attempted on every subsequent migrate too -- the one failure, once
	# it happened on a fresh/restored site, was permanent. Each chart is
	# now independent: one failing is logged and skipped, never blocks
	# its siblings, and self-heals the moment the real cause clears.
	if not frappe.db.exists("Dashboard Chart", "Indents by Status"):
		try:
			indent_chart = frappe.new_doc("Dashboard Chart")
			indent_chart.chart_name = "Indents by Status"
			indent_chart.chart_type = "Group By"
			indent_chart.document_type = "Indent"
			indent_chart.group_by_type = "Count"
			indent_chart.group_by_based_on = "indent_status"
			indent_chart.type = "Donut"
			indent_chart.filters_json = json.dumps([["Indent", "docstatus", "!=", 2]])
			indent_chart.is_public = 1
			indent_chart.module = MODULE
			indent_chart.insert(ignore_permissions=True)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="setup_commercial_charts: Indents by Status")

	# Purchase Order is core ERPNext, not this app's own doctype, but the
	# Commercial team now raises these directly from the Comparative
	# Statement gate on Quotation (see supplier_comparative_statement.py) --
	# worth the same at-a-glance status breakdown Indent gets above.
	if frappe.db.exists("DocType", "Purchase Order") and not frappe.db.exists(
		"Dashboard Chart", "Purchase Orders by Status"
	):
		try:
			po_chart = frappe.new_doc("Dashboard Chart")
			po_chart.chart_name = "Purchase Orders by Status"
			po_chart.chart_type = "Group By"
			po_chart.document_type = "Purchase Order"
			po_chart.group_by_type = "Count"
			po_chart.group_by_based_on = "status"
			po_chart.type = "Donut"
			po_chart.filters_json = json.dumps([["Purchase Order", "docstatus", "!=", 2]])
			po_chart.is_public = 1
			po_chart.module = MODULE
			po_chart.insert(ignore_permissions=True)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="setup_commercial_charts: Purchase Orders by Status")

	# This app's own real revenue doctype -- Outstanding Commission (the
	# number card above) is the total still owed; this is the same data
	# broken down by where each one actually is in its own lifecycle.
	if not frappe.db.exists("Dashboard Chart", "Commission Invoices by Status"):
		try:
			ci_chart = frappe.new_doc("Dashboard Chart")
			ci_chart.chart_name = "Commission Invoices by Status"
			ci_chart.chart_type = "Group By"
			ci_chart.document_type = "Commission Invoice"
			ci_chart.group_by_type = "Count"
			ci_chart.group_by_based_on = "commission_status"
			ci_chart.type = "Donut"
			ci_chart.filters_json = json.dumps([["Commission Invoice", "docstatus", "!=", 2]])
			ci_chart.is_public = 1
			ci_chart.module = MODULE
			ci_chart.insert(ignore_permissions=True)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="setup_commercial_charts: Commission Invoices by Status")


def setup_logistics_charts():
	"""Logistics-side counterpart to setup_commercial_charts -- a single
	status-breakdown donut for Shipment (Stage E), same shape as Indent/
	Purchase Order/Commission Invoice's own charts above."""
	if not frappe.db.exists("DocType", "Shipment") or frappe.db.exists(
		"Dashboard Chart", "Shipments by Status"
	):
		return
	chart = frappe.new_doc("Dashboard Chart")
	chart.chart_name = "Shipments by Status"
	chart.chart_type = "Group By"
	chart.document_type = "Shipment"
	chart.group_by_type = "Count"
	chart.group_by_based_on = "shipment_status"
	chart.type = "Donut"
	chart.filters_json = json.dumps([["Shipment", "docstatus", "!=", 2]])
	chart.is_public = 1
	chart.module = MODULE
	chart.insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Number Cards (KPIs)
# ---------------------------------------------------------------------------


def setup_number_cards():
	cards = [
		{
			"label": "Open Inquiries",
			"function": "Count",
			"filters_json": [["Inquiry", "inquiry_status", "=", "Open"]],
		},
		{
			"label": "Converted Inquiries",
			"function": "Count",
			"filters_json": [["Inquiry", "inquiry_status", "=", "Converted"]],
		},
		{
			"label": "Lost Inquiries",
			"function": "Count",
			"filters_json": [["Inquiry", "inquiry_status", "=", "Lost"]],
		},
	]
	for c in cards:
		_create_number_card(c["label"], c["function"], c["filters_json"])


def _create_number_card(label, function, filters, aggregate_function_based_on=None, document_type="Inquiry"):
	if frappe.db.exists("Number Card", label):
		return
	card = frappe.new_doc("Number Card")
	card.label = label
	card.document_type = document_type
	card.type = "Document Type"
	card.function = function
	card.aggregate_function_based_on = aggregate_function_based_on
	card.filters_json = json.dumps(filters)
	card.is_public = 1
	card.show_percentage_stats = 1
	card.stats_time_interval = "Monthly"
	card.module = MODULE
	card.insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Commercial overview: how a Commercial Manager sees total/assigned/
# unassigned submitted Inquiries, and tracks each one through the Quotation
# / RFQ pipeline.
# ---------------------------------------------------------------------------


def setup_commercial_overview():
	_create_number_card(
		"Submitted Inquiries", "Count", [["Inquiry", "docstatus", "=", 1]]
	)
	_create_number_card(
		"Unassigned Inquiries",
		"Count",
		[["Inquiry", "docstatus", "=", 1], ["Inquiry", "commercial_officer", "is", "not set"]],
	)
	_create_number_card(
		"Assigned Inquiries",
		"Count",
		[["Inquiry", "docstatus", "=", 1], ["Inquiry", "commercial_officer", "is", "set"]],
	)
	# The supplier master the Commercial team sends RFQs to (see
	# smart_app.supplier_import) -- surfaced here so its size is visible
	# alongside the pipeline it feeds.
	if frappe.db.exists("DocType", "Supplier"):
		_create_number_card(
			"Total Suppliers", "Count", [["Supplier", "disabled", "=", 0]], document_type="Supplier"
		)
	# Submitted Indents not yet Closed -- the Commercial team's own
	# "still waiting on payment" queue.
	if frappe.db.exists("DocType", "Indent"):
		_create_number_card(
			"Open Indents",
			"Count",
			[["Indent", "docstatus", "=", 1], ["Indent", "indent_status", "!=", "Closed"]],
			document_type="Indent",
		)
	# Total commission still uncollected across every submitted, not-yet-
	# Received/Written-Off Commission Invoice -- this app's own real
	# revenue still outstanding, at a glance.
	if frappe.db.exists("DocType", "Commission Invoice"):
		_create_number_card(
			"Outstanding Commission",
			"Sum",
			[
				["Commission Invoice", "docstatus", "=", 1],
				["Commission Invoice", "commission_status", "not in", ["Received", "Written Off"]],
			],
			aggregate_function_based_on="outstanding_amount",
			document_type="Commission Invoice",
		)
	# Draft Comparative Statements still waiting on a winning Supplier
	# selection per item -- the queue blocking Quotation's own "Create >
	# Purchase Order"/"Create > Indent" buttons (see
	# supplier_comparative_statement.py) from being usable yet.
	if frappe.db.exists("DocType", "Supplier Comparative Statement"):
		_create_number_card(
			"Pending Comparative Statements",
			"Count",
			[["Supplier Comparative Statement", "docstatus", "=", 0]],
			document_type="Supplier Comparative Statement",
		)
	# Submitted Purchase Orders not yet fully received/billed -- the
	# buying-side counterpart to Open Indents above.
	if frappe.db.exists("DocType", "Purchase Order"):
		_create_number_card(
			"Open Purchase Orders",
			"Count",
			[
				["Purchase Order", "docstatus", "=", 1],
				["Purchase Order", "status", "not in", ["Completed", "Closed"]],
			],
			document_type="Purchase Order",
		)

	# Only submitted Inquiries belong on this board -- otherwise every draft
	# (still "Unassigned" by default before it's even handed to Commercial)
	# would clutter it too.
	commercial_pipeline_filters = json.dumps([["Inquiry", "docstatus", "=", 1]])
	if frappe.db.exists("Kanban Board", "Commercial Pipeline"):
		board = frappe.get_doc("Kanban Board", "Commercial Pipeline")
		changed = False
		if board.filters != commercial_pipeline_filters:
			board.filters = commercial_pipeline_filters
			changed = True
		# COMMERCIAL_STATUSES was reordered and extended (2026-10-30
		# correction: RFQ now comes before Quotation, plus three new
		# stages) -- a board created under the old 5-column list needs the
		# new columns added too, not just a filters update. Only ever
		# *adds* missing columns, never removes one -- an existing column
		# might still have real cards on it.
		existing_columns = {c.column_name for c in board.get("columns") or []}
		for status in COMMERCIAL_STATUSES:
			if status not in existing_columns:
				board.append("columns", {"column_name": status})
				changed = True
		if changed:
			board.save(ignore_permissions=True)
	else:
		board = frappe.new_doc("Kanban Board")
		board.kanban_board_name = "Commercial Pipeline"
		board.reference_doctype = "Inquiry"
		board.field_name = "commercial_status"
		board.filters = commercial_pipeline_filters
		for status in COMMERCIAL_STATUSES:
			board.append("columns", {"column_name": status})
		board.insert(ignore_permissions=True)

	_create_query_report(
		"Commercial Assignment Overview",
		"""
		select
			i.name as "Inquiry:Link/Inquiry:130",
			i.customer_name as "Customer:Data:180",
			i.category as "Category:Link/Inquiry Category:150",
			ifnull(i.commercial_officer, '') as "Commercial Officer:Link/User:200",
			i.commercial_status as "Commercial Status:Data:150",
			i.inquiry_date as "Inquiry Date:Date:110"
		from `tabInquiry` i
		where i.docstatus = 1
		order by i.commercial_officer is null desc, i.inquiry_date desc
		""".strip(),
		roles=("Commercial Manager", "Commercial Officer", "System Manager"),
	)


def setup_logistics_overview():
	"""Logistics-side counterpart to setup_commercial_overview -- the two
	KPIs a Logistic Manager actually needs at a glance: how many Shipments
	are still waiting on a region/officer, and how many are open at all."""
	if not frappe.db.exists("DocType", "Shipment"):
		return
	_create_number_card(
		"Unassigned Shipments",
		"Count",
		[["Shipment", "logistic_officer", "is", "not set"]],
		document_type="Shipment",
	)
	_create_number_card(
		"Open Shipments",
		"Count",
		[["Shipment", "shipment_status", "!=", "Completed"]],
		document_type="Shipment",
	)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------


def setup_dashboard():
	if frappe.db.exists("Dashboard", "Inquiry Dashboard"):
		return

	dashboard = frappe.new_doc("Dashboard")
	dashboard.dashboard_name = "Inquiry Dashboard"
	dashboard.module = MODULE
	dashboard.is_default = 0
	for chart in CHART_NAMES:
		dashboard.append("charts", {"chart": chart})
	for card in CARD_NAMES:
		dashboard.append("cards", {"card": card})
	dashboard.insert(ignore_permissions=True)


def setup_commercial_dashboard():
	"""A Commercial-team counterpart to the Inquiry Dashboard: every KPI in
	COMMERCIAL_CARD_NAMES (submitted/assigned/unassigned Inquiries, supplier
	count, open Indents, outstanding commission, pending Comparative
	Statements, open Purchase Orders) and every chart in
	COMMERCIAL_CHART_NAMES, on one page linked from the workspace's
	Commercial Team section."""
	if frappe.db.exists("Dashboard", "Commercial Dashboard"):
		return

	dashboard = frappe.new_doc("Dashboard")
	dashboard.dashboard_name = "Commercial Dashboard"
	dashboard.module = MODULE
	dashboard.is_default = 0
	for chart in COMMERCIAL_CHART_NAMES:
		if frappe.db.exists("Dashboard Chart", chart):
			dashboard.append("charts", {"chart": chart})
	for card in COMMERCIAL_CARD_NAMES:
		if frappe.db.exists("Number Card", card):
			dashboard.append("cards", {"card": card})
	dashboard.insert(ignore_permissions=True)


def setup_logistics_dashboard():
	"""A Logistics-team counterpart to the Commercial Dashboard: every KPI
	in LOGISTICS_CARD_NAMES and every chart in LOGISTICS_CHART_NAMES, on one
	page linked from the workspace's Logistics Team section."""
	if frappe.db.exists("Dashboard", "Logistics Dashboard"):
		return

	dashboard = frappe.new_doc("Dashboard")
	dashboard.dashboard_name = "Logistics Dashboard"
	dashboard.module = MODULE
	dashboard.is_default = 0
	for chart in LOGISTICS_CHART_NAMES:
		if frappe.db.exists("Dashboard Chart", chart):
			dashboard.append("charts", {"chart": chart})
	for card in LOGISTICS_CARD_NAMES:
		if frappe.db.exists("Number Card", card):
			dashboard.append("cards", {"card": card})
	dashboard.insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def setup_reports():
	_create_query_report(
		"Marketer Performance",
		"""
		select
			e.employee_name as "Marketer:Data:220",
			count(i.name) as "Total Inquiries:Int:130",
			sum(case when i.inquiry_status = 'Converted' then 1 else 0 end) as "Converted:Int:110",
			sum(case when i.inquiry_status = 'Lost' then 1 else 0 end) as "Lost:Int:100",
			sum(case when i.inquiry_status not in ('Converted', 'Lost', 'Closed') then 1 else 0 end) as "In Progress:Int:120"
		from `tabInquiry` i
		left join `tabEmployee` e on e.name = i.marketer
		group by i.marketer
		order by count(i.name) desc
		""".strip(),
	)

	_create_query_report(
		"Inquiry Status Summary",
		"""
		select
			i.inquiry_status as "Status:Data:130",
			ic.category_name as "Category:Data:220",
			count(i.name) as "Total Inquiries:Int:130"
		from `tabInquiry` i
		left join `tabInquiry Category` ic on ic.name = i.category
		group by i.inquiry_status, i.category
		order by field(i.inquiry_status, 'Open', 'Quotation', 'Replied', 'Converted', 'Lost', 'Closed')
		""".strip(),
	)

	_create_query_report(
		"Indent Register",
		"""
		select
			ind.name as "Indent No:Link/Indent:130",
			ind.indent_date as "Date:Date:100",
			ind.customer_name as "Buyer:Data:200",
			ind.supplier_name as "Seller:Data:200",
			ind.currency as "Currency:Link/Currency:90",
			ind.total_amount as "Total Value:Currency/currency:130",
			ind.indent_status as "Status:Data:110"
		from `tabIndent` ind
		where ind.docstatus != 2
		order by ind.indent_date desc
		""".strip(),
		roles=("Commercial Manager", "Commercial Officer", "System Manager"),
		ref_doctype="Indent",
	)

	_create_query_report(
		"Commission Register",
		"""
		select
			ci.name as "Commission Invoice:Link/Commission Invoice:150",
			ci.posting_date as "Date:Date:100",
			ci.indent as "Indent:Link/Indent:130",
			ci.supplier_name as "Supplier:Data:180",
			ci.currency as "Currency:Link/Currency:90",
			ci.gross_commission as "Gross:Currency/currency:110",
			ci.discount_amount as "Discount:Currency/currency:100",
			ci.net_commission as "Net Commission:Currency/currency:120",
			ci.outstanding_amount as "Outstanding:Currency/currency:120",
			ci.due_date as "Due Date:Date:100",
			ci.commission_status as "Status:Data:110"
		from `tabCommission Invoice` ci
		where ci.docstatus != 2
		order by ci.posting_date desc
		""".strip(),
		roles=("Commercial Manager", "Commercial Officer", "System Manager"),
		ref_doctype="Commission Invoice",
	)


def _create_query_report(
	name,
	query,
	roles=("Inquiry Manager", "Inquiry Officer", "Marketer", "System Manager"),
	ref_doctype="Inquiry",
):
	"""Reconciles the query/roles on every run, not just on first create, so
	an updated SQL definition (e.g. dropping a removed field) self-heals on
	the next migrate instead of leaving the stale version in place."""
	if frappe.db.exists("Report", name):
		report = frappe.get_doc("Report", name)
	else:
		report = frappe.new_doc("Report")
		report.report_name = name
		report.ref_doctype = ref_doctype
		report.report_type = "Query Report"
		report.is_standard = "No"
		report.module = MODULE

	changed = report.is_new() or report.query != query
	report.query = query

	existing_roles = {r.role for r in report.get("roles")}
	for role in roles:
		if role not in existing_roles:
			report.append("roles", {"role": role})
			changed = True

	if report.is_new():
		report.insert(ignore_permissions=True)
	elif changed:
		report.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Commercial pipeline integration on core doctypes: Quotation's own
# "Get Items From" > Inquiry (only Inquiries assigned to the current
# Commercial Officer are offered), a "Create Request for Quotation" button
# that aggregates every supplier of every item in the Quotation (Item's own
# "Supplier Items" table — an Item commonly has several, trader and
# manufacturer alike, and all of them are pulled in), plus traceability
# fields back to the source Inquiry. Both Quotation and Request for
# Quotation are core ERPNext doctypes, so this is done non-invasively via
# Custom Fields and a Client Script rather than editing ERPNext's own files.
# ---------------------------------------------------------------------------

QUOTATION_CLIENT_SCRIPT_JS = """
frappe.ui.form.on("Quotation", {
	refresh: function (frm) {
		// The Quotation is built from a submitted Supplier Comparative
		// Statement now, never directly from an Inquiry -- corrected
		// pipeline (Inquiry Manager correction, 2026-10-30): "After
		// comparison of prices he will prepare the Quotation." Deliberately
		// a plain Link prompt + explicit frm.set_value/clear_table/add_child,
		// same pattern RFQ_CLIENT_SCRIPT_JS uses for its own "Get Items
		// From > Inquiry" -- not erpnext.utils.map_current_doc, which is
		// built around picking rows, not cloning one whole source
		// document's data onto a blank one.
		if (frm.is_new() && frappe.model.can_read("Supplier Comparative Statement")) {
			frm.add_custom_button(
				__("Supplier Comparative Statement"),
				function () {
					frappe.prompt(
						[
							{
								fieldname: "comparative_statement",
								label: __("Supplier Comparative Statement"),
								fieldtype: "Link",
								options: "Supplier Comparative Statement",
								reqd: 1,
								get_query: function () {
									return {
										query:
											"smart_app.smart_app.doctype.supplier_comparative_statement.supplier_comparative_statement.get_comparative_statements_for_quotation",
									};
								},
							},
						],
						function (values) {
							frappe.call({
								method:
									"smart_app.smart_app.doctype.supplier_comparative_statement.supplier_comparative_statement.get_quotation_data_from_comparative_statement",
								args: { comparative_statement_name: values.comparative_statement },
								freeze: true,
								freeze_message: __("Fetching items..."),
								callback: function (r) {
									if (!r.message) return;
									const data = r.message;

									frm.set_value("quotation_to", data.quotation_to);
									frm.set_value("party_name", data.party_name);
									frm.set_value("company", data.company);
									frm.set_value("inquiry", data.inquiry);
									frm.set_value("comparative_statement", data.comparative_statement);

									frm.clear_table("items");
									(data.items || []).forEach(function (row) {
										frm.add_child("items", row);
									});

									frm.refresh_fields();
									frm.dirty();
								},
							});
						},
						__("Get Items From Supplier Comparative Statement"),
						__("Fetch")
					);
				},
				__("Get Items From"),
				"btn-default"
			);
		}

		// Approve, then share with the Marketer -- the last two steps of
		// the corrected pipeline, both Commercial Manager only (except
		// sharing, which a Commercial Officer can also do once it's
		// already approved -- see share_quotation_with_marketer).
		if (frm.doc.docstatus === 1 && frm.doc.quotation_approval_status === "Pending Approval") {
			if (frappe.user_roles.includes("Commercial Manager") || frappe.user_roles.includes("System Manager")) {
				frm.add_custom_button(__("Approve"), function () {
					frappe.confirm(__("Approve this Quotation?"), function () {
						frappe.call({
							method: "smart_app.smart_app.doctype.inquiry.inquiry.approve_quotation",
							args: { quotation_name: frm.doc.name },
							freeze: true,
							freeze_message: __("Approving..."),
							callback: function () {
								frm.reload_doc();
							},
						});
					});
				}).addClass("btn-primary");
			}
		}

		if (
			frm.doc.docstatus === 1 &&
			frm.doc.quotation_approval_status === "Approved" &&
			!frm.doc.shared_with_marketer
		) {
			frm.add_custom_button(__("Share with Marketer"), function () {
				frappe.call({
					method: "smart_app.smart_app.doctype.inquiry.inquiry.share_quotation_with_marketer",
					args: { quotation_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Sharing..."),
					callback: function () {
						frm.reload_doc();
					},
				});
			}).addClass("btn-primary");
		}

		// Purchase Order and Indent both require an Approved Quotation
		// (_require_approved_quotation, supplier_comparative_statement.py)
		// on top of the submitted Supplier Comparative Statement gate
		// they've always had -- its winning per-item Supplier selection is
		// what both documents source their items/rates/Supplier from,
		// grouped identically (one PO/Indent per distinct winning
		// Supplier), so the two buttons below always read the exact same
		// underlying data. The buttons themselves are always shown once
		// the Quotation is submitted, so they're discoverable -- clicking
		// one before approval, or before the Comparative Statement is
		// submitted, surfaces a clear error explaining what's still
		// needed, rather than hiding the option entirely.
		//
		// Indent is deliberately sourced from Quotation, not Sales Order/
		// Sales Invoice -- this app's revenue is the commission on the
		// Indent (see Commission Invoice), never the trade's own full
		// value, so Indent doesn't wait on whatever happens downstream.
		if (frm.doc.docstatus === 1) {
			if (frappe.model.can_create("Purchase Order")) {
				frm.add_custom_button(__("Purchase Order"), function () {
					frappe.call({
						method: "smart_app.smart_app.doctype.supplier_comparative_statement.supplier_comparative_statement.create_purchase_orders_from_quotation",
						args: { quotation_name: frm.doc.name },
						freeze: true,
						freeze_message: __("Preparing Purchase Order..."),
						callback: function (r) {
							if (!r.message) return;
							if (r.message.length === 1) {
								frappe.set_route("Form", "Purchase Order", r.message[0]);
							} else {
								frappe.set_route("List", "Purchase Order", { name: ["in", r.message] });
							}
						},
					});
				}, __("Create"));
			}

			if (frappe.model.can_create("Indent")) {
				frm.add_custom_button(__("Indent"), function () {
					frappe.call({
						method: "smart_app.smart_app.doctype.supplier_comparative_statement.supplier_comparative_statement.create_indents_from_quotation",
						args: { quotation_name: frm.doc.name },
						freeze: true,
						freeze_message: __("Preparing Indent..."),
						callback: function (r) {
							if (!r.message) return;
							if (r.message.length === 1) {
								frappe.set_route("Form", "Indent", r.message[0]);
							} else {
								frappe.set_route("List", "Indent", { name: ["in", r.message] });
							}
						},
					});
				}, __("Create"));
			}
		}
	},
});
""".strip()

# The draft RFQ that create_request_for_quotation (inquiry.py) builds already
# carries every item and every supplier of every item, plus the corporate
# email_template wired in via set_data_for_supplier -- all a Commercial
# Officer needs to do is delete any supplier rows they don't want (plain
# grid-row delete, already available on any draft with write access) and
# send it. Submitting an RFQ already triggers ERPNext's own
# send_to_supplier() from its on_submit -- so "Submit & Send to Suppliers"
# is one action, not submit-then-hunt-for-the-separate-native-button.
RFQ_CLIENT_SCRIPT_JS = """
frappe.ui.form.on("Request for Quotation", {
	refresh: function (frm) {
		// The reverse direction of the "Request for Quotation" button on a
		// submitted, assigned Inquiry (inquiry.js) -- that one builds a new
		// RFQ directly; this one lets someone start from a blank RFQ and
		// pull items/suppliers from an existing Inquiry instead, so the two
		// doctypes are connected both ways. Corrected pipeline (Inquiry
		// Manager correction, 2026-10-30): the RFQ is built from the
		// Inquiry directly now, never from a Quotation (there isn't one
		// yet at this point). Deliberately a plain Link prompt (filtered
		// server-side to Inquiries assigned to the current user, unless
		// they're a Commercial Manager/System Manager) + explicit
		// frm.set_value/clear_table/add_child, not erpnext.utils.
		// map_current_doc -- that mechanism's MultiSelectDialog + generic
		// mapper pipeline is built around picking one-or-more *rows* to
		// pull into an existing table, not cloning one whole source
		// document's data onto a blank one, and didn't suit this direction
		// well.
		if (frm.is_new() && frappe.model.can_read("Inquiry")) {
			frm.add_custom_button(
				__("Inquiry"),
				function () {
					frappe.prompt(
						[
							{
								fieldname: "inquiry",
								label: __("Inquiry"),
								fieldtype: "Link",
								options: "Inquiry",
								reqd: 1,
								get_query: function () {
									return {
										filters: { docstatus: 1, commercial_officer: ["is", "set"] },
									};
								},
							},
						],
						function (values) {
							frappe.call({
								method: "smart_app.smart_app.doctype.inquiry.inquiry.get_request_for_quotation_data",
								args: { inquiry_name: values.inquiry },
								freeze: true,
								freeze_message: __("Fetching items and suppliers..."),
								callback: function (r) {
									if (!r.message) return;
									const data = r.message;

									frm.set_value("company", data.company);
									frm.set_value("transaction_date", data.transaction_date);
									frm.set_value("inquiry", data.inquiry);
									frm.set_value("customer", data.customer);
									frm.set_value("email_template", data.email_template);
									frm.set_value("message_for_supplier", data.message_for_supplier);
									frm.set_value("mfs_html", data.mfs_html);
									frm.set_value("use_html", data.use_html);
									frm.set_value("subject", data.subject);

									frm.clear_table("items");
									(data.items || []).forEach(function (row) {
										frm.add_child("items", row);
									});

									frm.clear_table("suppliers");
									(data.suppliers || []).forEach(function (row) {
										frm.add_child("suppliers", row);
									});

									frm.refresh_fields();
									frm.dirty();
								},
							});
						},
						__("Get Items From Inquiry"),
						__("Fetch")
					);
				},
				__("Get Items From"),
				"btn-default"
			);
		}

		if (!frm.is_new() && frm.doc.docstatus === 0 && frm.doc.suppliers && frm.doc.suppliers.length) {
			frm.add_custom_button(__("Submit & Send to Suppliers"), function () {
				frappe.confirm(
					__("This will submit the RFQ and email every supplier listed below. Continue?"),
					function () {
						// send_email_on_submit is a hidden Custom Field (see
						// setup_quotation_integration) -- ticking it here means
						// it's part of this one save+submit request, so
						// CustomRequestForQuotation.on_submit (overrides.py)
						// knows to actually email suppliers. The native
						// "Submit" toolbar button never touches this field, so
						// it stays unchecked and just submits, no email.
						frm.set_value("send_email_on_submit", 1);
						frm.savesubmit();
					}
				);
			}).addClass("btn-primary");
		}

		// Once sent, suppliers reply with Supplier Quotations against this
		// RFQ -- a Comparative Statement is where those rates actually get
		// compared and a winner picked per item (see
		// supplier_comparative_statement.py). Available as soon as the RFQ
		// is submitted; it doesn't need every supplier to have replied yet
		// (see refresh_rates for pulling in later replies).
		if (
			!frm.is_new() &&
			frm.doc.docstatus === 1 &&
			frappe.model.can_create("Supplier Comparative Statement")
		) {
			frm.add_custom_button(__("Supplier Comparative Statement"), function () {
				frappe.call({
					method:
						"smart_app.smart_app.doctype.supplier_comparative_statement.supplier_comparative_statement.create_comparative_statement_from_rfq",
					args: { rfq_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Preparing Comparative Statement..."),
					callback: function (r) {
						if (r.message) {
							frappe.set_route("Form", "Supplier Comparative Statement", r.message);
						}
					},
				});
			}, __("Create"));
		}
	},
});

// Grid-row handler for the Items table's own `supplier` column (Custom
// Field, setup_quotation_integration) -- picking/changing a Supplier
// directly on a row, for an Item that doesn't have one on file yet,
// writes it back onto that Item's own Supplier Items table AND adds it
// to this RFQ's own Suppliers table in one action, so a large Inquiry
// with many never-before-sourced items doesn't need a separate trip to
// every Item form first (2026-11-01 correction).
frappe.ui.form.on("Request for Quotation Item", {
	supplier: function (frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (!row.supplier || !row.item_code) return;

		frappe.call({
			method: "smart_app.smart_app.doctype.inquiry.inquiry.attach_supplier_to_item",
			args: { item_code: row.item_code, supplier: row.supplier },
			freeze: true,
			freeze_message: __("Linking Supplier..."),
			callback: function (r) {
				if (!r.message) return;

				const already_on_rfq = (frm.doc.suppliers || []).some(function (s) {
					return s.supplier === row.supplier;
				});
				if (!already_on_rfq) {
					frm.add_child("suppliers", {
						supplier: row.supplier,
						contact: r.message.contact,
						email_id: r.message.email_id,
						send_email: r.message.email_id ? 1 : 0,
					});
					frm.refresh_field("suppliers");
					frm.dirty();
				}

				if (r.message.added_to_item) {
					frappe.show_alert({
						message: __("Added {0} as a Supplier for Item {1} too.", [row.supplier, row.item_code]),
						indicator: "green",
					});
				}
			},
		});
	},
});
""".strip()


def setup_quotation_integration():
	if frappe.db.exists("DocType", "Purchase Order"):
		# Always US$ (force_trade_currency_purchase_order, utils.py) --
		# same 2026-10-30 correction as Quotation's own currency below.
		_set_property_setter("Purchase Order", "currency", "read_only", "1", "Check")

	if frappe.db.exists("DocType", "Quotation"):
		# Always US$ (force_trade_currency_quotation, utils.py) -- 2026-10-30
		# correction: "Quotation, PO and Indents will be in US$ instead
		# PKR." Read-only so the form doesn't show an editable field that
		# gets silently overwritten back to USD on every save.
		_set_property_setter("Quotation", "currency", "read_only", "1", "Check")
		_add_custom_field("Quotation", "inquiry", "Inquiry", "Inquiry", insert_after="party_name")
		# Traces this Quotation back to the Supplier Comparative Statement
		# it was built from (create_quotation_from_comparative_statement,
		# supplier_comparative_statement.py) -- the corrected pipeline's own
		# source now (Inquiry Manager correction, 2026-10-30), replacing the
		# old Inquiry -> Quotation direct mapping (make_quotation, removed).
		_add_custom_field(
			"Quotation",
			"comparative_statement",
			"Supplier Comparative Statement",
			"Supplier Comparative Statement",
			insert_after="inquiry",
		)
		_set_property_setter("Quotation", "comparative_statement", "read_only", "1", "Check")

		# Approval gate before Purchase Order/Indent can be created (see
		# _require_approved_quotation, supplier_comparative_statement.py) and
		# before it can be shared with the Marketer (share_quotation_with_
		# marketer, inquiry.py) -- both only ever set via approve_quotation,
		# never hand-edited.
		_add_custom_field(
			"Quotation",
			"quotation_approval_status",
			"Approval Status",
			"Pending Approval\nApproved",
			insert_after="comparative_statement",
			fieldtype="Select",
		)
		frappe.db.set_value(
			"Custom Field", "Quotation-quotation_approval_status", "default", "Pending Approval"
		)
		_set_property_setter("Quotation", "quotation_approval_status", "read_only", "1", "Check")
		_add_custom_field(
			"Quotation", "approved_by", "Approved By", "User", insert_after="quotation_approval_status"
		)
		_set_property_setter("Quotation", "approved_by", "read_only", "1", "Check")
		_add_custom_field(
			"Quotation", "approved_on", "Approved On", None, insert_after="approved_by", fieldtype="Datetime"
		)
		_set_property_setter("Quotation", "approved_on", "read_only", "1", "Check")

		_add_custom_field(
			"Quotation",
			"shared_with_marketer",
			"Shared with Marketer",
			None,
			insert_after="approved_on",
			fieldtype="Check",
		)
		_set_property_setter("Quotation", "shared_with_marketer", "read_only", "1", "Check")
		_add_custom_field(
			"Quotation", "shared_on", "Shared On", None, insert_after="shared_with_marketer", fieldtype="Datetime"
		)
		_set_property_setter("Quotation", "shared_on", "read_only", "1", "Check")

		_upsert_client_script(
			"Inquiry - Commercial Pipeline (Quotation)", "Quotation", QUOTATION_CLIENT_SCRIPT_JS
		)

	if frappe.db.exists("DocType", "Request for Quotation"):
		_add_custom_field(
			"Request for Quotation", "inquiry", "Inquiry", "Inquiry", insert_after="company"
		)
		# Traces this RFQ back to the specific Quotation it was generated
		# from -- distinct from `inquiry` above, which traces the whole
		# chain back further to the originating Inquiry (if any). An RFQ
		# built from a Quotation that didn't itself come from an Inquiry
		# (e.g. started directly via the reverse "Get Items From Quotation"
		# button below) will have `quotation` set but `inquiry` blank.
		_add_custom_field(
			"Request for Quotation", "quotation", "Quotation", "Quotation", insert_after="inquiry"
		)
		# Neither field should be hand-edited directly -- the only supported
		# way to set them is the "Get Items From > Quotation" button (see
		# RFQ_CLIENT_SCRIPT_JS), which is also the only place `quotation`
		# ever gets a value worth showing. `inquiry` stays fully hidden --
		# it's internal chain-tracing (RFQ -> Quotation -> Inquiry), not
		# something a Commercial Officer needs to see on this form; `quotation`
		# stays visible but read-only, so it's there as confirmation once set.
		_set_property_setter("Request for Quotation", "quotation", "read_only", "1", "Check")
		_set_property_setter("Request for Quotation", "inquiry", "hidden", "1", "Check")

		# BRD FR-04 (Dec 2026 RFQ/Supplier Quotation enhancements): carries
		# the Inquiry's own Customer forward through the RFQ so it can reach
		# Supplier Quotation without retyping (see _build_rfq_from_inquiry,
		# inquiry.py, and validate_supplier_quotation_trading_fields,
		# utils.py). Visible but read-only -- same treatment as `quotation`
		# above, it's set by code, never hand-picked.
		_add_custom_field(
			"Request for Quotation", "customer", "Customer", "Customer", insert_after="quotation"
		)
		_set_property_setter("Request for Quotation", "customer", "read_only", "1", "Check")

		# Internal -- ticked only by the "Submit & Send to Suppliers" button
		# (RFQ_CLIENT_SCRIPT_JS) just before frm.savesubmit(), so it's part
		# of that one save+submit request. CustomRequestForQuotation.on_submit
		# (overrides.py) only emails suppliers when this is set -- the
		# native "Submit" toolbar button never touches it, so a plain Submit
		# never sends and never fails for lack of an outgoing Email Account.
		if not frappe.db.exists("Custom Field", "Request for Quotation-send_email_on_submit"):
			frappe.get_doc(
				{
					"doctype": "Custom Field",
					"dt": "Request for Quotation",
					"fieldname": "send_email_on_submit",
					"label": "Send Email on Submit",
					"fieldtype": "Check",
					"default": "0",
					"hidden": 1,
					"insert_after": "quotation",
					"description": (
						"Internal -- set by the \"Submit & Send to Suppliers\" button only. "
						"A plain Submit leaves this unchecked, so it never emails suppliers."
					),
				}
			).insert(ignore_permissions=True)

		# Lets a Commercial Officer fix a missing Item->Supplier link
		# directly on the RFQ Items grid, row by row, instead of having to
		# go fix every Item on its own form first before an RFQ with many
		# items can even be built at all (2026-11-01 correction -- see
		# _populate_rfq_suppliers_and_template's own docstring,
		# inquiry.py). Pre-filled best-effort from the Item's own master
		# data when it already has one (_best_effort_item_supplier,
		# inquiry.py); picking/changing it (RFQ_CLIENT_SCRIPT_JS's own
		# grid handler, calling attach_supplier_to_item) writes the
		# Supplier back onto the Item AND adds it to this RFQ's own
		# Suppliers table in the same action.
		if frappe.db.exists("DocType", "Request for Quotation Item"):
			_add_custom_field(
				"Request for Quotation Item", "supplier", "Supplier", "Supplier", insert_after="item_code"
			)
			_set_property_setter("Request for Quotation Item", "supplier", "in_list_view", "1", "Check")
			_set_property_setter("Request for Quotation Item", "supplier", "columns", "2", "Int")

			# BRD FR-03 (Dec 2026 RFQ/Supplier Quotation enhancements): the
			# item-wise half of "RFQ must keep a reference to the source
			# Inquiry, header-wise and item-wise" -- `inquiry` (hidden,
			# above) is the header-wise reference; this is which specific
			# Inquiry Item row each RFQ Item row was fetched from (set in
			# _append_rfq_item, inquiry.py). Internal trace data, never
			# hand-edited.
			_add_custom_field(
				"Request for Quotation Item",
				"inquiry_item",
				"Inquiry Item",
				None,
				insert_after="supplier",
				fieldtype="Data",
			)
			_set_property_setter("Request for Quotation Item", "inquiry_item", "hidden", "1", "Check")
			_set_property_setter("Request for Quotation Item", "inquiry_item", "read_only", "1", "Check")

		_upsert_client_script(
			"Inquiry - Commercial Pipeline (Request for Quotation)",
			"Request for Quotation",
			RFQ_CLIENT_SCRIPT_JS,
		)


# ---------------------------------------------------------------------------
# Supplier Quotation: Customer / HS Code / Manufacturer (BRD "Inquiry to
# Supplier Quotation Enhancements", Dec 12 2026, Hamza Hamdani). FR-07 to
# FR-17. See validate_supplier_quotation_trading_fields (utils.py) for the
# real mandatory-field enforcement this only sets up the fields/query for.
# ---------------------------------------------------------------------------

SUPPLIER_QUOTATION_CLIENT_SCRIPT_JS = """
frappe.ui.form.on("Supplier Quotation", {
	refresh: function (frm) {
		// FR-15: the Manufacturer link only ever offers names already on
		// file for THIS row's Item and the document's own Customer (the
		// Customer Item Manufacturer master, get_manufacturers_for_item_
		// customer in utils.py) -- never every Manufacturer in the system.
		frm.set_query("manufacturer", "items", function (doc, cdt, cdn) {
			var row = locals[cdt][cdn];
			return {
				query: "smart_app.smart_app.utils.get_manufacturers_for_item_customer",
				filters: { item_code: row.item_code, customer: doc.customer },
			};
		});

		// Best-effort fill for every row already on the form (rows that
		// arrived via the "Make From" Request for Quotation mapper, which
		// doesn't fire a client-side item_code change event) -- mirrors
		// what validate_supplier_quotation_trading_fields does server-side
		// on save, just shown immediately rather than only after Save.
		(frm.doc.items || []).forEach(function (row) {
			if (!row.item_code || (row.hs_code && row.manufacturer)) return;
			smart_app_fill_supplier_quotation_row(frm, row.doctype, row.name);
		});
	},
});

frappe.ui.form.on("Supplier Quotation Item", {
	item_code: function (frm, cdt, cdn) {
		smart_app_fill_supplier_quotation_row(frm, cdt, cdn);
	},
});

function smart_app_fill_supplier_quotation_row(frm, cdt, cdn) {
	var row = locals[cdt][cdn];
	if (!row.item_code) return;

	frappe.call({
		method: "smart_app.smart_app.utils.get_supplier_quotation_row_defaults",
		args: { item_code: row.item_code, customer: frm.doc.customer },
		callback: function (r) {
			if (!r.message) return;
			if (r.message.hs_code && !row.hs_code) {
				frappe.model.set_value(cdt, cdn, "hs_code", r.message.hs_code);
			}
			// FR-16: only when exactly one Manufacturer matches -- two or
			// more is left blank for the user to pick via the Link field.
			if (r.message.manufacturer && !row.manufacturer) {
				frappe.model.set_value(cdt, cdn, "manufacturer", r.message.manufacturer);
			}
		},
	});
}
"""


def setup_supplier_quotation_trading_fields():
	if not frappe.db.exists("DocType", "Supplier Quotation"):
		return

	# FR-07/08/09: Customer, mandatory, read-only -- fetched automatically
	# (Inquiry -> RFQ -> Supplier Quotation, see _build_rfq_from_inquiry
	# and validate_supplier_quotation_trading_fields). Placed right under
	# Supplier so both parties show together in the header (FR-23).
	_add_custom_field(
		"Supplier Quotation", "customer", "Customer", "Customer", insert_after="supplier_name"
	)
	_set_property_setter("Supplier Quotation", "customer", "reqd", "1", "Check")
	_set_property_setter("Supplier Quotation", "customer", "read_only", "1", "Check")

	if frappe.db.exists("DocType", "Supplier Quotation Item"):
		# FR-10 to FR-13: HS Code -- plain editable Data field (same
		# "best-effort auto-filled, always correctable" treatment as
		# Indent Item's own hs_code; see _best_effort_hs_code, indent.py),
		# `reqd` here is a defensive backstop only -- the real mandatory
		# check, with FR-13's row+item message, is validate_supplier_
		# quotation_trading_fields (utils.py).
		_add_custom_field(
			"Supplier Quotation Item", "hs_code", "HS Code", None, insert_after="item_name", fieldtype="Data"
		)
		_set_property_setter("Supplier Quotation Item", "hs_code", "in_list_view", "1", "Check")
		_set_property_setter("Supplier Quotation Item", "hs_code", "columns", "2", "Int")
		_set_property_setter("Supplier Quotation Item", "hs_code", "reqd", "1", "Check")

		# FR-14/FR-17: Manufacturer -- reuses core ERPNext's own
		# `manufacturer` field on Supplier Quotation Item (Link to the
		# core Manufacturer master) rather than adding a second, parallel
		# field, per the BRD's own note ("any standard manufacturer field
		# on the item row should be reused ... to avoid two fields") --
		# it exists already, just not shown in the grid by default. Its
		# options are scoped to this app's own Customer Item Manufacturer
		# master via SUPPLIER_QUOTATION_CLIENT_SCRIPT_JS's frm.set_query,
		# not core's own (unscoped) default.
		_set_property_setter("Supplier Quotation Item", "manufacturer", "in_list_view", "1", "Check")
		_set_property_setter("Supplier Quotation Item", "manufacturer", "columns", "2", "Int")
		_set_property_setter("Supplier Quotation Item", "manufacturer", "reqd", "1", "Check")

	_upsert_client_script(
		"Inquiry - Trading Pipeline (Supplier Quotation)",
		"Supplier Quotation",
		SUPPLIER_QUOTATION_CLIENT_SCRIPT_JS,
	)


# ---------------------------------------------------------------------------
# The parallel direct-sale pipeline: Inquiry -> Quotation -> Sales Order ->
# Sales Invoice, run by the same Commercial team alongside the Quotation ->
# RFQ -> Supplier Quotation buying pipeline above (both start from the same
# Quotation -- this isn't a fork of the Inquiry, it's a fork of what happens
# *after* a Quotation exists). Purely optional paperwork/documentation for
# the trade itself -- this app's own revenue is the commission on the
# Indent (see Commission Invoice), never this pipeline's own full trade
# value, which is exactly why Indent is sourced from Quotation directly
# (setup_quotation_integration's own "Create > Indent" button), not from
# here -- Indent never waits on, or depends on, whether a Sales Order/Sales
# Invoice for the full trade value even exists.
#
# Sales Order is built from Quotation, not Inquiry directly -- core ERPNext
# already provides this completely natively, both directions (Quotation's
# own "Create > Sales Order" button, and the reverse "Get Items From >
# Quotation" on a blank Sales Order, both calling erpnext.selling.doctype.
# quotation.quotation.make_sales_order) -- so there's nothing to customise
# here at all, only the permission grant (grant_commercial_access) for a
# Commercial Officer/Manager to use either one. Sales Order -> Sales Invoice
# is equally native.
# ---------------------------------------------------------------------------


def setup_sales_pipeline_integration():
	if frappe.db.exists("DocType", "Sales Order"):
		# Hidden -- internal chain-tracing (Sales Order -> Quotation ->
		# Inquiry), same treatment as Request for Quotation's own `inquiry`
		# field. Best-effort filled in by
		# smart_app.smart_app.utils.set_inquiry_from_quotation (Sales Order
		# validate) from whichever Quotation this Sales Order was created
		# from (core ERPNext's native mapper, either direction -- see the
		# module docstring above), since that mapper has no idea about a
		# Custom Field we added after the fact.
		_add_custom_field("Sales Order", "inquiry", "Inquiry", "Inquiry", insert_after="customer")
		_set_property_setter("Sales Order", "inquiry", "hidden", "1", "Check")
		# Self-healing cleanup: an earlier version of this app built Sales
		# Order directly from Inquiry (its own Client Script + a
		# make_sales_order mapper) instead of via Quotation. Remove that
		# script from any site that already migrated with it, so a stale
		# "Get Items From > Inquiry" button doesn't linger on Sales Order.
		if frappe.db.exists("Client Script", "Inquiry - Commercial Pipeline (Sales Order)"):
			frappe.delete_doc(
				"Client Script", "Inquiry - Commercial Pipeline (Sales Order)", ignore_permissions=True
			)

	if frappe.db.exists("DocType", "Sales Invoice"):
		# Hidden -- internal chain-tracing (Sales Invoice -> Sales Order ->
		# Quotation -> Inquiry), same treatment as above. Best-effort filled
		# in by smart_app.smart_app.utils.set_inquiry_from_sales_order (Sales
		# Invoice validate), since core ERPNext's own Sales Order -> Sales
		# Invoice mapper has a fixed field_map that won't carry a Custom
		# Field over on its own.
		_add_custom_field("Sales Invoice", "inquiry", "Inquiry", "Inquiry", insert_after="customer")
		_set_property_setter("Sales Invoice", "inquiry", "hidden", "1", "Check")
		# Self-healing cleanup: an earlier version of this app built Indent
		# from a submitted Sales Invoice (its own "Create > Indent" Client
		# Script) instead of from Quotation. Remove that script from any
		# site that already migrated with it, so a stale button doesn't
		# linger on Sales Invoice.
		if frappe.db.exists("Client Script", "Inquiry - Commercial Pipeline (Sales Invoice)"):
			frappe.delete_doc(
				"Client Script", "Inquiry - Commercial Pipeline (Sales Invoice)", ignore_permissions=True
			)


def _add_custom_field(dt, fieldname, label, options, insert_after, fieldtype="Link"):
	name = f"{dt}-{fieldname}"
	if frappe.db.exists("Custom Field", name):
		return
	frappe.get_doc(
		{
			"doctype": "Custom Field",
			"dt": dt,
			"fieldname": fieldname,
			"label": label,
			"fieldtype": fieldtype,
			"options": options,
			"insert_after": insert_after,
			"allow_on_submit": 1,
		}
	).insert(ignore_permissions=True)


def _upsert_client_script(name, dt, script_body, view="Form"):
	if frappe.db.exists("Client Script", name):
		script = frappe.get_doc("Client Script", name)
	else:
		script = frappe.new_doc("Client Script")
		script.name = name
		script.dt = dt
		script.view = view

	changed = script.is_new() or script.script != script_body or not script.enabled
	script.script = script_body
	script.enabled = 1

	if script.is_new():
		script.insert(ignore_permissions=True)
	elif changed:
		script.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Item master columns on every item table in the trading pipeline: UOM
# (exists everywhere already, just hidden from the grid by default) and
# this site's own custom_pharmacopeia / custom_item_grade fields on Item
# (which don't exist on any of these core child tables at all).
# ---------------------------------------------------------------------------

# child doctype -> its own Link-to-Item fieldname (Inquiry Item uses "item";
# every core ERPNext item table uses "item_code")
ITEM_MASTER_COLUMN_DOCTYPES = {
	"Quotation Item": "item_code",
	"Request for Quotation Item": "item_code",
	"Supplier Quotation Item": "item_code",
}

# Only these two actually carry a rate/amount at all -- Request for Quotation
# Item has neither field: an RFQ is the request sent out *before* any
# supplier has quoted a price, so there's nothing to show yet.
RATE_VALUE_COLUMN_DOCTYPES = ("Quotation Item", "Supplier Quotation Item")


def setup_item_master_columns():
	for dt, item_fieldname in ITEM_MASTER_COLUMN_DOCTYPES.items():
		if not frappe.db.exists("DocType", dt):
			continue

		_set_property_setter(dt, "uom", "in_list_view", "1", "Check")

		# Every one of these doctypes' native in_list_view fields (item_code,
		# qty, and -- for the two below -- rate/amount) already summed close
		# to a full-width grid row on their own; inserting uom/pharmacopeia/
		# grade as additional in_list_view columns without shrinking anything
		# pushed rate/amount (later in field_order) out of the visible grid
		# entirely, which is exactly what looked like "rate and value aren't
		# shown". Tightening these three to single-width columns is what
		# frees enough room for rate/amount to stay on-screen.
		_set_property_setter(dt, "item_code", "columns", "2", "Int")
		_set_property_setter(dt, "qty", "columns", "1", "Int")
		_set_property_setter(dt, "uom", "columns", "1", "Int")

		for fieldname, label, insert_after in (
			("custom_pharmacopeia", "Pharmacopeia", item_fieldname),
			("custom_item_grade", "Item Grade", "custom_pharmacopeia"),
		):
			name = f"{dt}-{fieldname}"
			if frappe.db.exists("Custom Field", name):
				cf = frappe.get_doc("Custom Field", name)
				if not cf.in_list_view or cf.columns != 1:
					cf.in_list_view = 1
					cf.columns = 1
					cf.save(ignore_permissions=True)
				continue
			frappe.get_doc(
				{
					"doctype": "Custom Field",
					"dt": dt,
					"fieldname": fieldname,
					"label": label,
					"fieldtype": "Data",
					"fetch_from": f"{item_fieldname}.{fieldname}",
					"insert_after": insert_after,
					"in_list_view": 1,
					"columns": 1,
					"read_only": 1,
					"allow_on_submit": 1,
				}
			).insert(ignore_permissions=True)

	for dt in RATE_VALUE_COLUMN_DOCTYPES:
		if not frappe.db.exists("DocType", dt):
			continue
		_set_property_setter(dt, "rate", "in_list_view", "1", "Check")
		_set_property_setter(dt, "rate", "columns", "2", "Int")
		_set_property_setter(dt, "amount", "in_list_view", "1", "Check")
		_set_property_setter(dt, "amount", "columns", "2", "Int")


def _set_property_setter(doctype, fieldname, property_name, value, property_type):
	"""Property Setter's own autoname is "{doc_type}-{field_name}-{property}"
	(confirmed against its controller), and its own validate() deletes any
	pre-existing conflicting one before inserting -- so this just needs a
	cheap guard against re-writing an already-correct value on every run."""
	name = f"{doctype}-{fieldname}-{property_name}"
	if frappe.db.get_value("Property Setter", name, "value") == value:
		return
	frappe.get_doc(
		{
			"doctype": "Property Setter",
			"doctype_or_field": "DocField",
			"doc_type": doctype,
			"field_name": fieldname,
			"property": property_name,
			"value": value,
			"property_type": property_type,
		}
	).insert(ignore_permissions=True)


def _set_doctype_property_setter(doctype, property_name, value, property_type):
	"""Same idea as _set_property_setter above, but for a property on the
	DocType itself (doctype_or_field="DocType", no field_name) -- e.g.
	default_print_format on a core doctype, where a direct frappe.get_doc(
	"DocType", ...).save() throws CannotCreateStandardDoctypeError outside
	Developer Mode."""
	existing = frappe.db.get_value(
		"Property Setter",
		{"doc_type": doctype, "property": property_name, "doctype_or_field": "DocType"},
		"value",
	)
	if existing == value:
		return
	frappe.get_doc(
		{
			"doctype": "Property Setter",
			"doctype_or_field": "DocType",
			"doc_type": doctype,
			"property": property_name,
			"value": value,
			"property_type": property_type,
		}
	).insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Pharmacopeia / Item Grade as editable dropdowns everywhere in the pipeline
# -- Inquiry, Quotation, Request for Quotation, Supplier Quotation, Sales
# Order, Sales Invoice, and Indent -- constrained to exactly the options
# Item's own custom_pharmacopeia/custom_item_grade Select fields offer.
# setup_item_master_columns above already creates custom_pharmacopeia/
# custom_item_grade as *read-only* Custom Fields on the three doctypes it
# covers; this reconciles those (and creates the two more this needs --
# Sales Order Item, Sales Invoice Item -- as core doctypes) into editable
# Select fields, and is the single place that mirrors Item's current
# options onto all seven, self-healing on every migrate. Someone adding a
# new Pharmacopeia/Grade only ever does it once, on Item itself (e.g. via
# Customize Form) -- never at the transaction level.
# ---------------------------------------------------------------------------

ITEM_VARIANT_FIELDS = {"custom_pharmacopeia": "Pharmacopeia", "custom_item_grade": "Item Grade"}

# child doctype -> its own Link-to-Item fieldname. Inquiry Item / Indent
# Item are this app's own doctypes (the field is declared directly in
# their own JSON as fieldtype "Select" already -- only the `options`
# Property Setter below applies to them); everything else is a core
# ERPNext doctype, customised non-invasively via Custom Field, the same
# way setup_item_master_columns already customises UOM/rate/amount on it.
ITEM_VARIANT_CHILD_DOCTYPES = {
	"Inquiry Item": "item",
	"Quotation Item": "item_code",
	"Request for Quotation Item": "item_code",
	"Supplier Quotation Item": "item_code",
	"Sales Order Item": "item_code",
	"Sales Invoice Item": "item_code",
	"Indent Item": "item_code",
}
ITEM_VARIANT_OWN_DOCTYPES = {"Inquiry Item", "Indent Item"}


def setup_item_variant_dropdowns():
	item_meta = frappe.get_meta("Item")
	options_by_field = {}
	for fieldname in ITEM_VARIANT_FIELDS:
		item_field = item_meta.get_field(fieldname)
		if item_field and item_field.fieldtype == "Select":
			options_by_field[fieldname] = item_field.options or ""

	if not options_by_field:
		# This site doesn't actually have custom_pharmacopeia/custom_item_grade
		# as Select fields on Item -- nothing to mirror anywhere.
		return

	for dt, item_link_fieldname in ITEM_VARIANT_CHILD_DOCTYPES.items():
		if not frappe.db.exists("DocType", dt):
			continue

		for fieldname, options in options_by_field.items():
			if dt not in ITEM_VARIANT_OWN_DOCTYPES:
				name = f"{dt}-{fieldname}"
				if frappe.db.exists("Custom Field", name):
					cf = frappe.get_doc("Custom Field", name)
					changed = False
					if cf.fieldtype != "Select":
						cf.fieldtype = "Select"
						changed = True
					if cf.read_only:
						cf.read_only = 0
						changed = True
					if changed:
						cf.save(ignore_permissions=True)
				else:
					frappe.get_doc(
						{
							"doctype": "Custom Field",
							"dt": dt,
							"fieldname": fieldname,
							"label": ITEM_VARIANT_FIELDS[fieldname],
							"fieldtype": "Select",
							"fetch_from": f"{item_link_fieldname}.{fieldname}",
							"insert_after": item_link_fieldname,
							"in_list_view": 1,
							"columns": 1,
							"allow_on_submit": 1,
						}
					).insert(ignore_permissions=True)

			# Mirrors Item's current options onto this field -- both the
			# Custom Field case above and this app's own doctypes, where
			# the field is already declared Select in their own JSON.
			_set_property_setter(dt, fieldname, "options", options, "Text")


# ---------------------------------------------------------------------------
# Multi-supplier management on Item: the native "Supplier Items" table
# (Item Supplier child doctype) only ever carried `supplier` +
# `supplier_part_no` -- enough to *list* several suppliers per Item, but no
# way to tell a trader apart from a manufacturer, or mark which one is the
# preferred source when several are on file. Both matter in practice once
# create_request_for_quotation (inquiry.py) aggregates every supplier on an
# Item's row for an RFQ blast to all of them at once.
# ---------------------------------------------------------------------------

# fieldname, label, fieldtype, grid column width, extra DocField kwargs
ITEM_SUPPLIER_CUSTOM_FIELDS = (
	(
		"supplier_type",
		"Supplier Type",
		"Select",
		2,
		{"options": "Manufacturer\nTrader\nDistributor\nOther"},
	),
	(
		"is_preferred_supplier",
		"Preferred",
		"Check",
		1,
		{},
	),
)


def setup_item_supplier_customization():
	if not frappe.db.exists("DocType", "Item Supplier"):
		return

	insert_after = "supplier_part_no"
	for fieldname, label, fieldtype, columns, extra in ITEM_SUPPLIER_CUSTOM_FIELDS:
		name = f"Item Supplier-{fieldname}"
		field_dict = {
			"doctype": "Custom Field",
			"dt": "Item Supplier",
			"fieldname": fieldname,
			"label": label,
			"fieldtype": fieldtype,
			"insert_after": insert_after,
			"in_list_view": 1,
			"columns": columns,
			**extra,
		}

		if frappe.db.exists("Custom Field", name):
			cf = frappe.get_doc("Custom Field", name)
			changed = False
			for key, value in field_dict.items():
				if key == "doctype":
					continue
				if cf.get(key) != value:
					cf.set(key, value)
					changed = True
			if changed:
				cf.save(ignore_permissions=True)
		else:
			frappe.get_doc(field_dict).insert(ignore_permissions=True)

		insert_after = fieldname


# ---------------------------------------------------------------------------
# Structured bank details + seller address on Supplier, for Indent -- "SELLER"
# and "BANK DETAILS" fetch straight from whichever Supplier is picked as an
# Indent's own seller (see indent.json). smart_app.supplier_import already
# writes a pipe-delimited "Key: Value | Key: Value" summary into the native
# `supplier_details` field for all 345 imported suppliers; these are the
# structured fields Indent actually reads, backfilled once from that same
# text (see backfill_supplier_bank_details) and self-healing from then on
# (see ensure_supplier_bank_details, utils.py, Supplier.validate) for anyone
# who keeps typing new suppliers' details the same way. They're always
# plain editable fields too -- filling them in directly for a brand-new
# Supplier is the more robust path going forward, not a requirement to keep
# writing that exact text shape.
# ---------------------------------------------------------------------------

SUPPLIER_BANK_FIELDS = (
	# fieldname, label, fieldtype, insert_after
	("indent_bank_details_section", "Bank Details (for Indent)", "Section Break", "supplier_details"),
	("bank_beneficiary_name", "Beneficiary Name", "Data", "indent_bank_details_section"),
	("bank_name", "Bank Name", "Data", "bank_beneficiary_name"),
	("column_break_indent_bank", None, "Column Break", "bank_name"),
	("bank_account_no", "Account No", "Data", "column_break_indent_bank"),
	("swift_code", "SWIFT Code", "Data", "bank_account_no"),
	("bank_address", "Bank Address", "Small Text", "swift_code"),
	("seller_address_display", "Address (for Indent)", "Small Text", "bank_address"),
)


def setup_supplier_bank_fields():
	if not frappe.db.exists("DocType", "Supplier"):
		return
	for fieldname, label, fieldtype, insert_after in SUPPLIER_BANK_FIELDS:
		_add_custom_field("Supplier", fieldname, label, None, insert_after, fieldtype=fieldtype)


# ---------------------------------------------------------------------------
# Customer.marketer -- replaces core ERPNext's own Sales Team/Sales Person
# concept for this app's purposes with a direct Link to this app's own
# Marketer doctype. A new Inquiry for this Customer defaults its own
# `marketer` field from here (Inquiry.set_marketer_from_customer_or_user),
# and inquiry.js offers to update this field back whenever an Inquiry's own
# Marketer is changed -- so the two stay in step by choice, never silently.
# ---------------------------------------------------------------------------


def setup_customer_marketer_field():
	if not frappe.db.exists("DocType", "Customer"):
		return
	_add_custom_field("Customer", "marketer", "Marketer", "Marketer", insert_after="customer_name")

	# Native Sales Team section -- superseded by the field above for this
	# app's purposes. Hidden, not deleted: existing Sales Team data (if any)
	# is left completely intact, and any other part of the site that still
	# relies on Sales Person/commission reporting is unaffected -- this
	# only changes what a user editing a Customer *sees*.
	for fieldname in ("sales_team", "default_sales_partner"):
		if frappe.get_meta("Customer").has_field(fieldname):
			_set_property_setter("Customer", fieldname, "hidden", "1", "Check")


# ---------------------------------------------------------------------------
# Commission Invoice's own billing-proxy: a Supplier is who actually owes
# commission (see Commission Invoice), but core ERPNext's Sales Invoice
# always bills a Customer, never a Supplier directly. `represents_supplier`
# marks the Customer record ensure_customer_for_supplier (utils.py)
# auto-creates/reuses to stand in for one -- hidden, never a real customer
# of this business, just a lookup key back to the Supplier it represents.
# ---------------------------------------------------------------------------


def setup_commission_billing_field():
	if not frappe.db.exists("DocType", "Customer"):
		return
	_add_custom_field(
		"Customer", "represents_supplier", "Represents Supplier (Commission Billing)", "Supplier",
		insert_after="customer_name",
	)
	_set_property_setter("Customer", "represents_supplier", "hidden", "1", "Check")


def setup_commission_income_item():
	"""Real bug, found live: Commission Invoice.create_and_submit_sales_invoice
	(commission_invoice.py) calls ensure_commission_income_item() to create
	the "Commission Income" service Item on the fly, inside the same
	transaction as the Sales Invoice it's about to insert -- but something
	in that same-transaction chain (ERPNext's own set_missing_values, most
	likely reading through frappe.get_cached_doc/get_cached_value rather
	than a direct DB read) couldn't see the item that had just been
	inserted moments earlier, throwing "Item Commission Income not found"
	and aborting the whole submit. Confirmed live: the Item was gone
	afterward too -- Frappe rolls back the entire request's transaction on
	an unhandled exception, undoing the just-inserted Item along with
	everything else.

	Fixed the reliable way, matching every other piece of one-time master
	data this app needs: seed it here, once, well before anyone ever
	submits a Commission Invoice, so it's fully committed (and cached) on
	its own, unrelated transaction. ensure_commission_income_item() itself
	is untouched and still runs at submit time too, as a harmless no-op
	once this has already created it -- kept as a defensive self-heal for
	a site that somehow still doesn't have it."""
	if not frappe.db.exists("DocType", "Commission Invoice"):
		return
	from smart_app.smart_app.doctype.commission_invoice.commission_invoice import (
		ensure_commission_income_item,
	)

	ensure_commission_income_item()


def setup_usd_trade_accounts():
	"""Pre-creates the two shared USD-denominated ledger accounts ("Debtors
	USD" / "Creditors USD") that force_trade_currency_quotation/
	force_trade_currency_purchase_order (utils.py) point every Customer's/
	Supplier's Party Account override at, the first time they're used in
	this app's now-always-US$ Quotation/Purchase Order workflow (2026-10-30
	correction: "Quotation, PO and Indents will be in US$ instead PKR").

	Seeded here, once, for every real Company on the site -- same reasoning
	as setup_commission_income_item just above: ensure_usd_party_account
	(utils.py) would create one lazily anyway (ensure_usd_trade_account),
	but seeding it ahead of time, in its own unrelated transaction, avoids
	the exact same kind of same-transaction visibility problem that caused
	"Item Commission Income not found" there."""
	from smart_app.smart_app.utils import ensure_usd_trade_account

	for company in frappe.get_all("Company", pluck="name"):
		if frappe.db.get_value("Company", company, "default_receivable_account"):
			ensure_usd_trade_account("Customer", company)
		if frappe.db.get_value("Company", company, "default_payable_account"):
			ensure_usd_trade_account("Supplier", company)


# ---------------------------------------------------------------------------
# Print Format
#
# Every custom (`custom_format=1`, raw Jinja `html`) print format in this
# app must embed the corporate Letter Head (setup_letter_head, below)
# itself -- unlike a format_data-driven "Standard" print format, Frappe
# does NOT auto-wrap a custom_format template in its own standard.html
# header/footer chrome. `letter_head`/`footer`/`no_letterhead` ARE already
# passed into the Jinja render context regardless (frappe/www/printview.py
# get_rendered_template), but nothing renders them unless the template
# itself references them -- confirmed against core source; this is exactly
# why the site-wide default Letter Head silently never appeared on Indent
# Standard/Inquiry Standard until this was added.
#
# PRINT_FORMAT_LETTERHEAD_HEADER/_FOOTER below are that reference, copied
# verbatim from Frappe's own `add_header` macro (templates/print_formats/
# standard_macros.html) and its standard.html footer block -- same
# `id="header-html"`/`id="footer-html"` + `hidden-pdf`/`visible-pdf`
# convention core relies on for `frappe.utils.pdf.prepare_header_footer` to
# find and extract them into repeating wkhtmltopdf headers/footers (its own
# `class="letter-head"`/`class="letter-head-footer"` wrappers too, in case
# any bundled print.bundle.css rule targets those classes specifically).
# Every future custom print format in this app should splice these two
# constants in exactly where setup_print_format/setup_indent_print_format
# do below: PRINT_FORMAT_LETTERHEAD_HEADER right after the format's own
# `<style>` block (before its title), PRINT_FORMAT_LETTERHEAD_FOOTER right
# before its outermost closing `</div>`.
#
# This only reserves page space correctly if the print format ALSO
# declares a `.print-format { margin-top/bottom/left/right: ...; }` CSS
# rule sized to fit the header/footer images -- wkhtmltopdf's own page
# margins come from that exact selector (frappe.utils.pdf.
# get_print_format_styles parses `.print-format { ... }` specifically, not
# `@page { ... }` -- the `@page` rule below is honoured by a browser/
# Ctrl+P print pass, not by the server-side wkhtmltopdf PDF generation
# Frappe actually uses for Print/Download PDF, so both are kept in sync
# rather than relying on `@page` alone). Both custom print formats below
# reserve 46mm top / 38mm bottom for the header/footer images (a
# deliberately generous buffer over their own ~42mm/~35mm natural height at
# full page width, since the exact width wkhtmltopdf renders them at --
# full page width vs. margin-constrained content width -- isn't something
# this app can verify without an actual wkhtmltopdf render).
# ---------------------------------------------------------------------------

PRINT_FORMAT_LETTERHEAD_HEADER = """
{% if letter_head and not no_letterhead %}
<div id="header-html" class="hidden-pdf">
<div class="letter-head" id="smart-app-letterhead-banner">{{ letter_head }}</div>
<script>
(function () {
	// First-page-only header (2026-11-13 correction: "use main headers
	// on first page only, don't repeat") -- wkhtmltopdf appends its own
	// `?page=N&frompage=...` etc. query string to this header document's
	// URL on every page it renders it against; Frappe's own sibling
	// subst() function (body onload="subst()", this exact
	// pdf_header_footer.html wrapper) already depends on that same
	// mechanism for "Page X of Y"-style substitution, so this isn't a
	// new assumption about what wkhtmltopdf does -- confirmed directly
	// against the real wkhtmltopdf 0.12.6 binary too, not just inferred.
	// `visibility: hidden`, not `display: none` -- keeps this page's
	// own margin-top reservation identical to page 1's, so later
	// content never shifts depending on which page it lands on.
	var params = {};
	(window.location.search || "").substring(1).split("&").forEach(function (pair) {
		var kv = pair.split("=");
		if (kv[0]) { params[kv[0]] = kv[1]; }
	});
	if (params.page && params.page !== "1") {
		var el = document.getElementById("smart-app-letterhead-banner");
		if (el) { el.style.visibility = "hidden"; }
	}
})();
</script>
</div>
{% endif %}
"""

PRINT_FORMAT_LETTERHEAD_FOOTER = """
{% if footer and not no_letterhead %}
<div id="footer-html" class="visible-pdf">
<div class="letter-head-footer">{{ footer }}</div>
</div>
{% endif %}
"""


# ---------------------------------------------------------------------------
# Inquiry has exactly two print formats, "Inquiry Standard" and "Inquiry
# Standard (With Comments)" -- both built from this ONE shared function,
# identical in every way except the comment boxes the second one adds
# under every item row. This is a deliberate, standing requirement (not
# a one-off): whenever this template changes, BOTH formats must change
# together, and routing both through _build_inquiry_print_html is what
# actually enforces that structurally, rather than relying on remembering
# to hand-edit two separate copies in step. Never hand-add a second,
# separately-written HTML block for the comments variant -- extend this
# function instead.
# ---------------------------------------------------------------------------


def _build_inquiry_print_html(with_comment_boxes=False):
	if with_comment_boxes:
		comment_box_css = r"""
	/* Blank space under every item row for a user to hand-write remarks --
	~10 lines tall (42mm), 1px bordered box, full item-table width.
	page-break-inside: avoid so a box doesn't get visually split across a
	page boundary if the comments table happens to run past one page --
	confirmed in earlier testing that wkhtmltopdf's WebKit does honour
	this on table rows. */
	.inquiry-print .comment-box-row {
		page-break-inside: avoid;
	}
	.inquiry-print .comment-box-row td {
		border-top: none;
		padding: 0 4px 4px;
	}
	.inquiry-print .comment-box {
		border: 1px solid #94a3b8;
		height: 42mm;
	}
"""
		comment_box_row = r"""
	<tr class="comment-box-row">
		<td colspan="3"><div class="comment-box"></div></td>
	</tr>
"""
	else:
		comment_box_css = ""
		comment_box_row = ""

	html = (
		r"""
<div class="inquiry-print">
<style>
	/* Same corporate design system as Indent Standard (one accent colour,
	one border/type scale), sized to fit one A4 page. */
	@page { size: A4; margin: 46mm 9mm 38mm; }

	/* The @page rule above is what a browser/Ctrl+P print pass honours;
	wkhtmltopdf (what Frappe's own Print/Download PDF actually uses)
	reads its page margins from this ".print-format" rule instead (see
	frappe.utils.pdf.get_print_format_styles) -- both are kept in sync so
	the letterhead's header/footer images always have enough reserved
	space, whichever path renders this. */
	.print-format {
		margin-top: 46mm;
		margin-bottom: 38mm;
		margin-left: 9mm;
		margin-right: 9mm;
	}

	/* get_print_format_styles only extracts rules whose selector text is
	the exact standalone string ".print-format" (a strict equality check
	in its own source) -- so a rule with a MORE SPECIFIC selector is
	invisible to it and never affects the wkhtmltopdf margin options
	above, while still being real CSS that applies wherever its own
	selector matches. Two different real elements elsewhere in Frappe's
	own templates carry this exact class, and both need the override:

	1) `.print-format-gutter > .print-format` -- Frappe's own on-screen
	   Print Preview wrapper (www/printview.html) -- would otherwise
	   visibly inherit this 46mm/38mm/9mm box as real CSS, shoving the
	   whole preview card down and narrowing it. Confirmed live on
	   IND0001-SC-202610 ("different format at print stage").

	2) `body > .print-format` -- confirmed by actually rendering this
	   print format's extracted header/footer through the real
	   wkhtmltopdf 0.12.6 binary (not assumed): frappe.utils.pdf.
	   prepare_header_footer renders the letterhead header/footer
	   through Frappe's own templates/print_formats/pdf_header_footer.html,
	   which wraps the letterhead content in its OWN
	   `<div class="print-format"><div class="wrapper">...` -- and copies
	   every <style> tag from this print format (this one included) into
	   that same header/footer document's <head>. Without this override,
	   the letterhead image was being pushed ~46mm further down inside
	   its own already-46mm-tall reserved header band -- effectively
	   pushed out of the visible area entirely. This is the bug the
	   gutter-only fix above (and the original "the PDF itself is
	   unaffected" assumption) missed: the PDF's own MAIN BODY content
	   never has a class="print-format" element (confirmed, see
	   get_rendered_template/pdf_body_html), but the header/footer PDF
	   wkhtmltopdf renders separately very much does. */
	div.print-format-gutter > .print-format,
	body > .print-format {
		margin: auto !important;
		width: auto !important;
	}

	.inquiry-print {
		font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
		font-size: 8.3px;
		line-height: 1.3;
		color: #1e293b;
	}
	.inquiry-print b, .inquiry-print strong { color: #0f172a; }

	.inquiry-print .doc-title {
		text-align: center;
		font-size: 14px;
		font-weight: 700;
		letter-spacing: 2px;
		color: #0f172a;
		margin: 0 0 6px;
		padding-bottom: 4px;
		border-bottom: 1.5px solid #00a650;
	}

	/* table-layout: fixed + explicit, content-driven widths below -- same
	reasoning as Indent Standard: "auto" layout with no widths at all left
	every label column the same width regardless of holding "Status" (6
	chars) or "Commercial Officer" (18 chars). */
	.inquiry-print table {
		border-collapse: collapse;
		table-layout: fixed;
		width: 100%;
		margin-bottom: 2px;
		border: 1px solid #c7cfd6;
	}
	/* Both properties, confirmed necessary by an actual wkhtmltopdf
	render, not assumed: a long unbroken string with no spaces at all
	(an email address in the Commercial Officer cell) overflowed its
	fixed-width column and visually overlapped the next cell's text --
	`overflow-wrap: break-word` alone didn't stop it in wkhtmltopdf's own
	(2014-era) WebKit. `word-break: break-all` does stop it, but breaks
	ANY word anywhere, including ones that already fit on their own line
	-- confirmed that regressed real content (HS codes, "Pakistan",
	"via") into unnecessary mid-word breaks. `word-break: break-word`
	(the older, non-standard-but-widely-supported value -- not the same
	thing as the `overflow-wrap` property above, despite the identical
	value name) gives the same overflow protection while still
	preferring a normal space/word boundary first, same as a real render
	confirmed. */
	.inquiry-print th, .inquiry-print td {
		border: 1px solid #e2e8f0;
		padding: 1.5px 4px;
		vertical-align: top;
		overflow-wrap: break-word;
		word-break: break-word;
	}

	.inquiry-print .section-head {
		background: #00a650;
		color: #ffffff;
		font-size: 7.5px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.6px;
		padding: 2.5px 4px;
		border: 1px solid #00a650;
		border-bottom: 1.5px solid #00804a;
	}
	.inquiry-print .label-cell {
		font-weight: 600;
		background: #f8fafb;
		color: #55606e;
		font-size: 7px;
		text-transform: uppercase;
		letter-spacing: 0.3px;
	}

	.inquiry-print .items-table th {
		background: #eefaf2;
		color: #0f172a;
		font-size: 7px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		text-align: left;
		border-bottom: 1.3px solid #00a650;
	}
	.inquiry-print .items-table td.num, .inquiry-print .items-table th.num { text-align: right; }
	/* Zebra striping -- assigned explicitly per row (row-alt, see the
	Jinja loop below), not a `tr:nth-child` rule, since the section-head
	and column-header rows share the table and would throw off the count. */
	.inquiry-print .items-table .row-alt { background: #fafbfc; }

	.inquiry-print .notes {
		font-size: 7.5px;
		color: #334155;
		page-break-inside: avoid;
	}
	.inquiry-print .notes .heading {
		display: block;
		font-size: 7.3px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		color: #00a650;
		margin-bottom: 2px;
	}
"""
		+ comment_box_css
		+ r"""
</style>
"""
		+ PRINT_FORMAT_LETTERHEAD_HEADER
		+ r"""
<div class="doc-title">Inquiry</div>

<!-- Explicit <colgroup> on every table below, not width hints on a row's
own cells -- under table-layout: fixed (above), per-column widths are
only ever unambiguous when taken from real <col> elements; the Items
table's first row below is a colspan="3" section-head, which gives a
fixed-layout table nothing usable to size individual columns from on its
own. Position 1 here ("Commercial Officer", 18 chars, the widest label
that ever lands in this column across all 4 rows) needs real room;
positions 2/3 never hold more than "Mode of Payment" (15 chars). -->
<table>
	<colgroup>
		<col style="width: 15%;"><col style="width: 19%;">
		<col style="width: 13%;"><col style="width: 17%;">
		<col style="width: 13%;"><col style="width: 23%;">
	</colgroup>
	<tr>
		<td class="label-cell">Inquiry No</td><td><b>{{ doc.name }}</b></td>
		<td class="label-cell">Date</td><td>{{ frappe.utils.formatdate(doc.inquiry_date) }}</td>
		<td class="label-cell">Status</td><td>{{ doc.inquiry_status }}</td>
	</tr>
	<tr>
		<td class="label-cell">Customer</td><td>{{ doc.customer_name or "" }}</td>
		<td class="label-cell">Category</td><td>{{ doc.category or "" }}</td>
		<td class="label-cell">Marketer</td><td>{{ doc.marketer or "" }}</td>
	</tr>
	<tr>
		<td class="label-cell">Mode of Shipment</td><td>{{ doc.shipment_mode or "" }}</td>
		<td class="label-cell">Mode of Payment</td><td>{{ doc.payment_mode or "" }}</td>
		<td class="label-cell">Incoterm</td><td>{{ doc.incoterm or "" }}</td>
	</tr>
	{% if doc.docstatus == 1 %}
	<tr>
		<td class="label-cell">Commercial Officer</td><td>{{ doc.commercial_officer or "" }}</td>
		<td class="label-cell">Commercial Status</td><td colspan="3">{{ doc.commercial_status or "" }}</td>
	</tr>
	{% endif %}
</table>

<table class="items-table">
	<colgroup><col style="width: 10%;"><col style="width: 65%;"><col style="width: 25%;"></colgroup>
	<tr><td class="section-head" colspan="3">Items</td></tr>
	<tr>
		<th>#</th>
		<th>Item</th>
		<th class="num">Quantity</th>
	</tr>
	{% for row in doc.items %}
	<tr{% if loop.index is even %} class="row-alt"{% endif %}>
		<td>{{ row.idx }}</td>
		<td>{{ row.item_name or row.item }}</td>
		<td class="num">{{ row.qty }}</td>
	</tr>
"""
		+ comment_box_row
		+ r"""
	{% endfor %}
</table>

{% if doc.notes %}
<div class="notes">
	<span class="heading">Notes</span>
	{{ doc.notes }}
</div>
{% endif %}
"""
		+ PRINT_FORMAT_LETTERHEAD_FOOTER
		+ r"""
</div>
"""
	).strip()

	return html


def _upsert_inquiry_print_format(name, html):
	if frappe.db.exists("Print Format", name):
		pf = frappe.get_doc("Print Format", name)
	else:
		pf = frappe.new_doc("Print Format")
		pf.name = name
		pf.doc_type = "Inquiry"
		pf.module = MODULE
		pf.print_format_type = "Jinja"
		pf.standard = "No"
		pf.disabled = 0

	# custom_format=1 is what actually tells Frappe to render `html` as a
	# Jinja template at all -- without it, print_format_type="Jinja" alone
	# is ignored and Frappe falls back to auto-generating the print layout
	# from format_data (which this print format never sets), silently
	# discarding everything written into `html` below. Included in the
	# `changed` check so a site that already migrated before this was
	# caught gets self-healed on the next one.
	changed = pf.is_new() or pf.html != html or not pf.custom_format
	pf.html = html
	pf.custom_format = 1

	if pf.is_new():
		pf.insert(ignore_permissions=True)
	elif changed:
		pf.save(ignore_permissions=True)


def setup_print_format():
	_upsert_inquiry_print_format("Inquiry Standard", _build_inquiry_print_html(with_comment_boxes=False))


def setup_inquiry_comments_print_format():
	_upsert_inquiry_print_format(
		"Inquiry Standard (With Comments)", _build_inquiry_print_html(with_comment_boxes=True)
	)


# ---------------------------------------------------------------------------
# Indent Print Format -- the same content and section structure as the
# firm's own indent_template.pdf (seller/buyer, item table, trade-terms
# grid, bank details, the three clause blocks, shipping marks, signatures),
# restyled as a proper corporate document: one type scale, one border/
# color system (a single accent colour used for section bars and the
# totals rule), sentence case on the clause paragraphs instead of a wall of
# capitals -- with the handful of terms the template itself bolds (30 days,
# 85% shelf-life, "OUR") kept bold -- and comma-formatted currency values.
# The letterhead/logo/NTN header at the top of that PDF is left to the
# site's own Letter Head, not baked in here.
#
# The FOR BANKER / FOR BUYER / FOR SHIPPER clauses and the Shipping Marks
# wording are still hardcoded, not doc fields -- the whole point (see the
# task this was built for) is that they read identically on every single
# Indent; only {{ doc.customer_name }} varies in the Shipping Marks block,
# exactly as in the source template. Set as Indent's `default_print_format`
# (indent.json) so it's what opens automatically on Print/PDF.
# ---------------------------------------------------------------------------


def setup_indent_print_format():
	html = (
		r"""
<div class="indent-print">
<style>
	/* Compact by design -- every main print format in this app is meant to
	fit one A4 page: small type, tight row padding, low margins throughout,
	while keeping the same corporate design system (one accent colour, a
	clear type scale, bold used only where it earns its place). 43mm/35.5mm
	top/bottom -- trimmed from an earlier, more conservative 46mm/38mm
	(2026-11-14 correction: a realistic 5-item Indent, not a stress test,
	was still splitting to 2 pages) after actually computing and
	confirming (not guessing) how tall the real letterhead images render:
	wkhtmltopdf renders the header/footer at full PAGE width (210mm), not
	the 9mm-margin-constrained content width -- confirmed by watching
	exactly where test content lands in a real render -- so
	letterhead_header.png (1600x322px, needs 210/(1600/322) = 42.3mm) and
	letterhead_footer.png (1600x267px, needs 210/(1600/267) = 35.0mm) only
	strictly need 43mm/35.5mm (a deliberately thin ~0.5mm buffer on each,
	not zero) -- confirmed by actually rendering the real letterhead PNGs
	at this exact margin and visually checking neither image is clipped,
	not assumed safe from the arithmetic alone. */
	@page { size: A4; margin: 43mm 9mm 35.5mm; }

	/* The @page rule above is what a browser/Ctrl+P print pass honours;
	wkhtmltopdf (what Frappe's own Print/Download PDF actually uses)
	reads its page margins from this ".print-format" rule instead (see
	frappe.utils.pdf.get_print_format_styles) -- both are kept in sync so
	the letterhead's header/footer images always have enough reserved
	space, whichever path renders this. */
	.print-format {
		margin-top: 43mm;
		margin-bottom: 35.5mm;
		margin-left: 9mm;
		margin-right: 9mm;
	}

	/* See the identical rule/comment in setup_print_format (Inquiry
	Standard) -- same two CSS-selector collisions (on-screen Print
	Preview AND the letterhead header/footer's own wkhtmltopdf render,
	confirmed by actually rendering this through the real wkhtmltopdf
	binary), same fix, same root cause behind IND0001-SC-202610 looking
	"different" both on screen and in the generated PDF. */
	div.print-format-gutter > .print-format,
	body > .print-format {
		margin: auto !important;
		width: auto !important;
	}

	/* 2026-11-14 correction: "when clicked on pdf, the generated pdf
	splits into 2 pages... adjust so it's always on 1 page." Tightened
	from an earlier 8.3px/1.3 in several confirmed steps (not guessed):
	each round was re-verified by actually rendering a realistic 5-item
	Indent (not a stress test -- every field moderately longer than the
	original 3-item test, the kind of content a real Indent has) through
	the real wkhtmltopdf binary and checking the page count, not assumed
	fixed from the CSS alone. Every other font-size/line-height/padding
	value in this stylesheet was trimmed proportionally alongside this
	one for the same reason -- see the comment on .clause-text below for
	why that specific block got cut harder than the rest of the page. */
	.indent-print {
		font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
		font-size: 6.9px;
		line-height: 1.05;
		color: #1e293b;
	}
	.indent-print b, .indent-print strong { color: #0f172a; }

	.indent-print .doc-title {
		text-align: center;
		font-size: 13px;
		font-weight: 700;
		letter-spacing: 2px;
		color: #0f172a;
		margin: 0 0 4px;
		padding-bottom: 3px;
		border-bottom: 1.5px solid #00a650;
	}

	/* table-layout: fixed -- every column width below is an explicit,
	content-driven percentage (sized to what that specific label/value
	actually holds, not a flat number copy-pasted everywhere), and fixed
	layout is what makes the browser/wkhtmltopdf actually honour those
	widths consistently row to row instead of silently re-flowing them
	around whatever happens to be the widest cell in "auto" layout -- the
	previous version left layout on "auto" with no widths at all on the
	Terms & Conditions grid, so every one of its 3 label columns rendered
	at the same width regardless of holding "WS" or "Port of Loading". */
	.indent-print table {
		border-collapse: collapse;
		table-layout: fixed;
		width: 100%;
		margin-bottom: 1px;
		border: 1px solid #c7cfd6;
	}
	/* See the identical rule/comment in setup_print_format (Inquiry
	Standard) for why both properties are here, and why word-break is
	`break-word`, not the more aggressive `break-all`. */
	.indent-print th, .indent-print td {
		border: 1px solid #e2e8f0;
		padding: 0.8px 4px;
		vertical-align: top;
		overflow-wrap: break-word;
		word-break: break-word;
	}

	/* Section header bar -- one per block (Seller/Buyer, Items, Terms,
	etc), the document's own "running head" for that block. */
	.indent-print .section-head {
		background: #00a650;
		color: #ffffff;
		font-size: 7px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.6px;
		padding: 2px 4px;
		border: 1px solid #00a650;
		border-bottom: 1.5px solid #00804a;
	}

	.indent-print .label-cell {
		font-weight: 600;
		background: #f8fafb;
		color: #55606e;
		font-size: 6.6px;
		text-transform: uppercase;
		letter-spacing: 0.3px;
	}
	.indent-print .party-name { font-size: 8.5px; font-weight: 700; }
	.indent-print .party-address { color: #475569; }

	.indent-print .items-table th {
		background: #eefaf2;
		color: #0f172a;
		font-size: 6.6px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		text-align: left;
		border-bottom: 1.3px solid #00a650;
	}
	.indent-print .items-table td.num, .indent-print .items-table th.num { text-align: right; }
	.indent-print .items-table .item-desc { color: #64748b; font-size: 7px; font-style: italic; }
	/* Zebra striping -- assigned explicitly per row (row-alt, see the
	Jinja loop below) rather than a `tr:nth-child` CSS rule, since the
	section-head and column-header rows share the same table and would
	throw off even/odd counting. */
	.indent-print .items-table .row-alt { background: #fafbfc; }
	.indent-print .total-row td {
		border-top: 1.5px solid #00a650;
		border-bottom: 1.5px solid #00a650;
		background: #eefaf2;
		font-weight: 700;
		font-size: 8.3px;
	}

	.indent-print .clause-label {
		text-align: center;
		font-weight: 700;
		font-size: 6.8px;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		color: #00a650;
		background: #eefaf2;
	}
	/* The clause block (For Banker/Buyer/Shipper, Shipping Marks) is the
	single biggest static content block on the page -- confirmed by an
	actual wkhtmltopdf render that a realistic 5-item Indent (longer
	addresses/terms than the original 3-item test, still an ordinary
	amount of content, not a stress test) pushed this whole table to page
	2: wkhtmltopdf won't split a table row, so if the next table's first
	row doesn't fit in whatever space is left, the ENTIRE table jumps,
	which is why this block gets tightened harder than the rest of the
	page. */
	.indent-print .clause-text { font-size: 6.7px; line-height: 1.1; }
	.indent-print .clause-text + .clause-text { margin-top: 1px; }
	.indent-print .shipping-marks { text-align: center; }
	.indent-print .shipping-marks .spacer { display: block; height: 2px; }

	/* Plain divs, not a <table> -- see the matching comment right above
	where this markup is spliced in. */
	.indent-print .signature-row {
		margin-top: 0;
		/* Clears the two floated .signature-col children below so the
		row's own box has real height (an all-floated-children div
		otherwise collapses to zero height). */
		overflow: hidden;
	}
	.indent-print .signature-col {
		float: left;
		width: 50%;
		box-sizing: border-box;
	}
	.indent-print .signature-col:first-child { padding-right: 6px; }
	.indent-print .signature-col:last-child { padding-left: 6px; }
	.indent-print .signature-line {
		border-top: 1px solid #0f172a;
		padding-top: 1px;
		font-weight: 600;
		font-size: 6.5px;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		color: #334155;
	}

	.indent-print .terms-note { font-size: 6.7px; color: #334155; line-height: 1.12; }
	.indent-print .terms-note .heading {
		display: block;
		font-size: 6.6px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		color: #00a650;
		margin-bottom: 1px;
	}
</style>
"""
		+ PRINT_FORMAT_LETTERHEAD_HEADER
		+ r"""
<div class="doc-title">Indent</div>

<!-- Every table below gets an explicit <colgroup> rather than width hints
on a row's own cells -- under table-layout: fixed (above), per-column
widths are only ever unambiguous when taken from real <col> elements; a
row whose only cell is a colspan="N" section-head (Items, Terms & Conditions,
Bank Details below) gives a fixed-layout table nothing usable to size
individual columns from, so leaving it to "whichever later row happens to
specify widths" is exactly the kind of guesswork this was meant to
replace. -->

<table>
	<colgroup>
		<col style="width: 14%;"><col style="width: 36%;">
		<col style="width: 14%;"><col style="width: 36%;">
	</colgroup>
	<tr>
		<td class="label-cell">Indent No</td>
		<td><b>{{ doc.name }}</b></td>
		<td class="label-cell">Date</td>
		<td>{{ frappe.utils.formatdate(doc.indent_date) }}</td>
	</tr>
</table>

<table>
	<colgroup><col style="width: 50%;"><col style="width: 50%;"></colgroup>
	<tr>
		<td class="section-head">Seller</td>
		<td class="section-head">Buyer</td>
	</tr>
	<tr>
		<td>
			<div class="party-name">{{ doc.supplier_name or "" }}</div>
			<div class="party-address">{{ (doc.seller_address_display or "").replace("\n", "<br>") | safe }}</div>
		</td>
		<td>
			<div class="party-name">{{ doc.customer_name or "" }}</div>
			<div class="party-address">{{ (doc.customer_address_display or "").replace("\n", "<br>") | safe }}</div>
		</td>
	</tr>
</table>

<table class="items-table">
	<!-- HS Code widened 9%->12% -- confirmed by an actual wkhtmltopdf render
	that an 8-digit code ("29242990") was wrapping onto 2 lines at 9%, not
	because it didn't fit but because word-break: break-word (added for
	the Commercial Officer email-overflow fix below) makes the renderer
	measurably more willing to break a borderline-tight cell than its
	default line-breaking did. Taken from Description, which had more
	than it needed. -->
	<colgroup>
		<col style="width: 41%;"><col style="width: 12%;"><col style="width: 12%;">
		<col style="width: 16%;"><col style="width: 19%;">
	</colgroup>
	<tr>
		<td class="section-head" colspan="5">Items</td>
	</tr>
	<tr>
		<th>Product Description</th>
		<th>HS Code</th>
		<th class="num">Quantity</th>
		<th class="num">Unit Price ({{ doc.currency }})</th>
		<th class="num">Total Value ({{ doc.currency }})</th>
	</tr>
	{% for row in doc.items %}
	<tr{% if loop.index is even %} class="row-alt"{% endif %}>
		<td>
			{{ row.item_name or row.item_code }}
			{% if row.description %}<div class="item-desc">{{ row.description }}</div>{% endif %}
		</td>
		<td>{{ row.hs_code or "" }}</td>
		<td class="num">{{ row.qty }} {{ row.uom or "" }}</td>
		<td class="num">{{ "{:,.2f}".format(row.rate or 0) }}</td>
		<td class="num">{{ "{:,.2f}".format(row.amount or 0) }}</td>
	</tr>
	{% endfor %}
	<tr class="total-row">
		<td colspan="4" style="text-align: right;">Total Value Net to Supplier ({{ doc.currency }})</td>
		<td class="num">{{ "{:,.2f}".format(doc.total_amount or 0) }}</td>
	</tr>
</table>

<!-- Column widths below are sized per position to what it actually ever
holds across all 4 rows -- not a flat percentage: position 1
("Port of Loading"/"Destination", 15/11 chars) and position 2
("Trans-Shipment"/"Partial Shipment", 14/16 chars) need real room, while
position 3 ("Lead Time"/"GMP"/"FTA"/"WS", 9/3/3/2 chars) never needs more
than a third of that. Value 2 (22%) is the widest value column --
confirmed by an actual wkhtmltopdf render that Packing values ("25kg HDPE
Drums, shrink wrapped") were wrapping onto 3 lines at the originally
narrower 18% and costing real page height; Value 3 (GMP/FTA/WS
availability, always a short word) gave that width up without losing
anything. -->
<table>
	<colgroup>
		<col style="width: 12%;"><col style="width: 21%;">
		<col style="width: 12%;"><col style="width: 24%;">
		<col style="width: 7%;"><col style="width: 24%;">
	</colgroup>
	<tr><td class="section-head" colspan="6">Terms &amp; Conditions</td></tr>
	<tr>
		<td class="label-cell">Payment Terms</td><td>{{ doc.payment_terms or "" }}</td>
		<td class="label-cell">Incoterm</td><td>{{ doc.incoterm or "" }}</td>
		<td class="label-cell">Lead Time</td><td>{{ doc.lead_time or "" }}</td>
	</tr>
	<tr>
		<td class="label-cell">Port of Loading</td><td>{{ doc.port_of_loading or "" }}</td>
		<td class="label-cell">Trans-Shipment</td><td>{{ doc.trans_shipment or "" }}</td>
		<td class="label-cell">GMP</td><td>{{ doc.gmp_availability or "" }}</td>
	</tr>
	<tr>
		<td class="label-cell">Destination</td><td>{{ doc.destination or "" }}</td>
		<td class="label-cell">Partial Shipment</td><td>{{ doc.partial_shipment or "" }}</td>
		<td class="label-cell">FTA</td><td>{{ doc.fta_availability or "" }}</td>
	</tr>
	<tr>
		<td class="label-cell">Origin</td><td>{{ doc.origin or "" }}</td>
		<td class="label-cell">Packing</td><td>{{ doc.packing or "" }}</td>
		<td class="label-cell">WS</td><td>{{ doc.ws_availability or "" }}</td>
	</tr>
</table>

<table>
	<colgroup><col style="width: 20%;"><col style="width: 80%;"></colgroup>
	<tr><td class="section-head" colspan="2">Bank Details</td></tr>
	<tr><td class="label-cell">Beneficiary Name</td><td>{{ doc.bank_beneficiary_name or "" }}</td></tr>
	<tr><td class="label-cell">Bank Name</td><td>{{ doc.bank_name or "" }}</td></tr>
	<tr><td class="label-cell">Bank Address</td><td>{{ doc.bank_address or "" }}</td></tr>
	<tr><td class="label-cell">Account No</td><td>{{ doc.bank_account_no or "" }}</td></tr>
	<tr><td class="label-cell">SWIFT Code</td><td>{{ doc.swift_code or "" }}</td></tr>
</table>

<table>
	<colgroup><col style="width: 6%;"><col style="width: 94%;"></colgroup>
	<tr>
		<td class="clause-label">For<br>Banker</td>
		<td class="clause-text">
			<b>Validity:</b> This indent is valid for 30 days from the date of issue for establishing the bank
			instrument. This bank instrument must remain valid for 90 days and an additional 15 days for negotiation.
			<div class="clause-text"><b>Payment clause (71A):</b> Clause 71A must indicate &ldquo;OUR&rdquo; at the
			time of payment remittance to ensure that the net amount is received by the beneficiary/supplier without
			any deductions.</div>
		</td>
	</tr>
	<tr>
		<td class="clause-label">For<br>Buyer</td>
		<td class="clause-text">
			Any discrepancy regarding the quality or quantity of the material must be communicated within
			<b>30 days</b> of the material's arrival.
			<div class="clause-text">Any quality-related discrepancy must be supported by a test report based on a
			mutually agreed method of testing.</div>
		</td>
	</tr>
	<tr>
		<td class="clause-label">For<br>Shipper</td>
		<td class="clause-text">
			The material must have a minimum of <b>85% shelf-life</b> remaining at the time of arrival at the
			destination port to ensure compliance with the import policy of Pakistan.
			<div class="clause-text">Non-negotiable documents including invoice, packing list, COA, GMP, Form 3,
			Form 7, FTA &amp; AWB must be emailed to the agent for approval prior to shipment.</div>
			<div class="clause-text">The buyer's NTN number must be clearly mentioned on the Airway Bill (AWB) or
			Bill of Lading.</div>
			<div class="clause-text">The original invoice and packing list must be affixed to each drum, carton,
			tin, or box to avoid any penalty charges.</div>
		</td>
	</tr>
	<tr>
		<td class="clause-label">Shipping<br>Marks</td>
		<td class="clause-text shipping-marks">
			<b>Beneficiary Name &amp; Origin</b><br>
			{{ doc.customer_name or "" }} / {{ doc.company }} / Lahore
			<span class="spacer"></span>
			<b>Material Name</b> &mdash; Net &amp; Gross Weight, Quantity, Batch No, Mfg Date &amp; Expiry Date
		</td>
	</tr>
</table>

{% if doc.terms %}
<div class="terms-note">
	<span class="heading">General Terms and Conditions</span>
	{{ doc.terms }}
</div>
{% endif %}

<!-- Plain divs, not a <table> -- confirmed by an actual wkhtmltopdf render
that a brand new <table> element here, even completely empty of border
and padding, kept triggering wkhtmltopdf's own table-pagination heuristic
to push it onto a fresh page whenever it started close enough to the
bottom margin, regardless of how little height it actually needed -- a
rendering-engine quirk, not a genuine content-height shortfall (every
other page-1-fit fix in this file WAS a real content-height cut; this one
specifically wasn't, which is why cutting its own padding to zero never
closed the gap). Two inline-block divs produce the identical visual
result without going through that heuristic at all. -->
<div class="signature-row">
	<div class="signature-col"><div class="signature-line">Indentor Seal &amp; Signature</div></div>
	<div class="signature-col"><div class="signature-line">Buyer's Seal &amp; Signature</div></div>
</div>
"""
		+ PRINT_FORMAT_LETTERHEAD_FOOTER
		+ r"""
</div>
"""
	).strip()

	if frappe.db.exists("Print Format", "Indent Standard"):
		pf = frappe.get_doc("Print Format", "Indent Standard")
	else:
		pf = frappe.new_doc("Print Format")
		pf.name = "Indent Standard"
		pf.doc_type = "Indent"
		pf.module = MODULE
		pf.print_format_type = "Jinja"
		pf.standard = "No"
		pf.disabled = 0

	# custom_format=1 is what actually tells Frappe to render `html` as a
	# Jinja template -- see the matching comment in setup_print_format.
	# Without it, Frappe silently ignores the HTML below and auto-builds
	# the layout instead, which is why the very first version of this print
	# format didn't look like a custom design at all.
	changed = pf.is_new() or pf.html != html or not pf.custom_format
	pf.html = html
	pf.custom_format = 1

	if pf.is_new():
		pf.insert(ignore_permissions=True)
	elif changed:
		pf.save(ignore_permissions=True)


def setup_supplier_quotation_print_format():
	"""BRD FR-23 to FR-27 (Dec 12 2026): Customer in the header, HS Code
	and Manufacturer Name per item row, company letterhead, values matching
	the saved document row by row. Same corporate design system/letterhead
	mechanism as Indent Standard (see that function's own comments for the
	full reasoning on the @page/.print-format margin duplication and the
	print-format-gutter/body selector overrides) -- not re-tuned against a
	live wkhtmltopdf render for single-page fit the way Indent Standard
	was, since a Supplier Quotation's own item count/page budget hasn't
	been stress-tested yet; verify a real render on deployment and tighten
	further if it ever runs past one page."""
	if not frappe.db.exists("DocType", "Supplier Quotation"):
		return

	html = (
		r"""
<div class="supplier-quotation-print">
<style>
	@page { size: A4; margin: 43mm 9mm 35.5mm; }

	.print-format {
		margin-top: 43mm;
		margin-bottom: 35.5mm;
		margin-left: 9mm;
		margin-right: 9mm;
	}

	div.print-format-gutter > .print-format,
	body > .print-format {
		margin: auto !important;
		width: auto !important;
	}

	.supplier-quotation-print {
		font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
		font-size: 8px;
		line-height: 1.2;
		color: #1e293b;
	}
	.supplier-quotation-print b, .supplier-quotation-print strong { color: #0f172a; }

	.supplier-quotation-print .doc-title {
		text-align: center;
		font-size: 14px;
		font-weight: 700;
		letter-spacing: 2px;
		color: #0f172a;
		margin: 0 0 6px;
		padding-bottom: 4px;
		border-bottom: 1.5px solid #00a650;
	}

	.supplier-quotation-print table {
		border-collapse: collapse;
		table-layout: fixed;
		width: 100%;
		margin-bottom: 4px;
		border: 1px solid #c7cfd6;
	}
	.supplier-quotation-print th, .supplier-quotation-print td {
		border: 1px solid #e2e8f0;
		padding: 2px 4px;
		vertical-align: top;
		overflow-wrap: break-word;
		word-break: break-word;
	}

	.supplier-quotation-print .label-cell {
		font-weight: 600;
		background: #f8fafb;
		color: #55606e;
		font-size: 7px;
		text-transform: uppercase;
		letter-spacing: 0.3px;
	}

	.supplier-quotation-print .section-head {
		background: #00a650;
		color: #ffffff;
		font-size: 7.5px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.6px;
		padding: 2.5px 4px;
		border: 1px solid #00a650;
		border-bottom: 1.5px solid #00804a;
	}

	.supplier-quotation-print .notes {
		font-size: 7.5px;
		color: #334155;
		page-break-inside: avoid;
	}
	.supplier-quotation-print .notes .heading {
		display: block;
		font-size: 7.3px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		color: #00a650;
		margin-bottom: 2px;
	}

	.supplier-quotation-print .items-table th {
		background: #eefaf2;
		color: #0f172a;
		font-size: 7px;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.3px;
		text-align: left;
		border-bottom: 1.3px solid #00a650;
	}
	.supplier-quotation-print .items-table td.num, .supplier-quotation-print .items-table th.num {
		text-align: right;
	}
	.supplier-quotation-print .items-table .row-alt { background: #fafbfc; }
</style>
"""
		+ PRINT_FORMAT_LETTERHEAD_HEADER
		+ r"""
<div class="doc-title">Supplier Quotation</div>

<table>
	<colgroup>
		<col style="width: 15%;"><col style="width: 19%;">
		<col style="width: 13%;"><col style="width: 17%;">
		<col style="width: 13%;"><col style="width: 23%;">
	</colgroup>
	<tr>
		<td class="label-cell">Supplier Quotation No</td><td><b>{{ doc.name }}</b></td>
		<td class="label-cell">Date</td><td>{{ frappe.utils.formatdate(doc.transaction_date) }}</td>
		<td class="label-cell">Valid Till</td><td>{{ frappe.utils.formatdate(doc.valid_till) if doc.valid_till else "" }}</td>
	</tr>
	<tr>
		<td class="label-cell">Supplier</td><td>{{ doc.supplier_name or doc.supplier or "" }}</td>
		<td class="label-cell">Customer</td><td>{{ doc.customer or "" }}</td>
		<td class="label-cell">Currency</td><td>{{ doc.currency or "" }}</td>
	</tr>
</table>

<table class="items-table">
	<colgroup>
		<col style="width: 6%;"><col style="width: 30%;"><col style="width: 10%;">
		<col style="width: 9%;"><col style="width: 11%;"><col style="width: 12%;">
		<col style="width: 11%;"><col style="width: 11%;">
	</colgroup>
	<tr><td class="section-head" colspan="8">Items</td></tr>
	<tr>
		<th>#</th>
		<th>Item</th>
		<th>HS Code</th>
		<th>UOM</th>
		<th class="num">Qty</th>
		<th class="num">Rate</th>
		<th class="num">Amount</th>
		<th>Manufacturer</th>
	</tr>
	{% for row in doc.items %}
	<tr{% if loop.index is even %} class="row-alt"{% endif %}>
		<td>{{ row.idx }}</td>
		<td>{{ row.item_name or row.item_code }}</td>
		<td>{{ row.hs_code or "" }}</td>
		<td>{{ row.uom or "" }}</td>
		<td class="num">{{ row.qty }}</td>
		<td class="num">{{ "%.2f"|format(row.rate or 0) }}</td>
		<td class="num">{{ "%.2f"|format(row.amount or 0) }}</td>
		<td>{{ row.manufacturer or "" }}</td>
	</tr>
	{% endfor %}
</table>

{% if doc.terms %}
<div class="notes">
	<span class="heading">Terms</span>
	{{ doc.terms }}
</div>
{% endif %}
"""
		+ PRINT_FORMAT_LETTERHEAD_FOOTER
		+ r"""
</div>
"""
	).strip()

	if frappe.db.exists("Print Format", "Supplier Quotation Standard"):
		pf = frappe.get_doc("Print Format", "Supplier Quotation Standard")
	else:
		pf = frappe.new_doc("Print Format")
		pf.name = "Supplier Quotation Standard"
		pf.doc_type = "Supplier Quotation"
		pf.module = MODULE
		pf.print_format_type = "Jinja"
		pf.standard = "No"
		pf.disabled = 0

	changed = pf.is_new() or pf.html != html or not pf.custom_format
	pf.html = html
	pf.custom_format = 1

	if pf.is_new():
		pf.insert(ignore_permissions=True)
	elif changed:
		pf.save(ignore_permissions=True)

	# Supplier Quotation is a core (standard) DocType, not owned by this
	# app -- unlike Indent (default_print_format baked straight into this
	# app's own indent.json), a direct dt.save() here throws
	# CannotCreateStandardDoctypeError outside Developer Mode. A
	# doctype-level Property Setter is the real, non-developer-mode way to
	# override a core doctype's own property (same mechanism
	# _set_property_setter already uses per-field, just without a
	# field_name).
	_set_doctype_property_setter(
		"Supplier Quotation", "default_print_format", "Supplier Quotation Standard", "Data"
	)


# ---------------------------------------------------------------------------
# Workspace (independent module, shortcuts, sidebar item, charts, KPIs)
# ---------------------------------------------------------------------------


LINK_CARDS = [
	{
		"label": "Inquiry",
		"icon": "small-file",
		"links": [
			{"label": "Inquiry", "link_type": "DocType", "link_to": "Inquiry"},
		],
	},
	{
		"label": "Masters",
		"icon": "list",
		"links": [
			{"label": "Inquiry Shipment Mode", "link_type": "DocType", "link_to": "Inquiry Shipment Mode"},
			{"label": "Inquiry Payment Mode", "link_type": "DocType", "link_to": "Inquiry Payment Mode"},
			{"label": "Inquiry Incoterm", "link_type": "DocType", "link_to": "Inquiry Incoterm"},
			{"label": "Inquiry Category", "link_type": "DocType", "link_to": "Inquiry Category"},
			{"label": "Indent Trade Term", "link_type": "DocType", "link_to": "Indent Trade Term"},
			{"label": "Shipment Region", "link_type": "DocType", "link_to": "Shipment Region"},
		],
	},
	{
		"label": "Commercial",
		"icon": "list",
		"links": [
			{"label": "Supplier", "link_type": "DocType", "link_to": "Supplier"},
			{"label": "Quotation", "link_type": "DocType", "link_to": "Quotation"},
			{"label": "Request for Quotation", "link_type": "DocType", "link_to": "Request for Quotation"},
			{"label": "Supplier Quotation", "link_type": "DocType", "link_to": "Supplier Quotation"},
			{
				"label": "Supplier Comparative Statement",
				"link_type": "DocType",
				"link_to": "Supplier Comparative Statement",
			},
			{"label": "Purchase Order", "link_type": "DocType", "link_to": "Purchase Order"},
			{"label": "Sales Order", "link_type": "DocType", "link_to": "Sales Order"},
			{"label": "Sales Invoice", "link_type": "DocType", "link_to": "Sales Invoice"},
			{"label": "Indent", "link_type": "DocType", "link_to": "Indent"},
			{"label": "Commission Invoice", "link_type": "DocType", "link_to": "Commission Invoice"},
		],
	},
	{
		"label": "Logistics",
		"icon": "list",
		"links": [
			{"label": "Shipment", "link_type": "DocType", "link_to": "Shipment"},
		],
	},
	{
		"label": "Reports",
		"icon": "report",
		"links": [
			{
				"label": "Marketer Performance",
				"link_type": "Report",
				"link_to": "Marketer Performance",
				"is_query_report": 1,
			},
			{
				"label": "Inquiry Status Summary",
				"link_type": "Report",
				"link_to": "Inquiry Status Summary",
				"is_query_report": 1,
			},
		],
	},
]


def hide_manufacturing_workspace():
	"""Smart Chemicals is a trading/indenting desk, not a manufacturer --
	ERPNext's own Manufacturing workspace is irrelevant clutter on this
	app's desk sidebar. Workspace.is_hidden just drops it from the
	sidebar; the module/doctypes themselves are left untouched."""
	if not frappe.db.exists("Workspace", "Manufacturing"):
		return
	if frappe.db.get_value("Workspace", "Manufacturing", "is_hidden"):
		return
	frappe.db.set_value("Workspace", "Manufacturing", "is_hidden", 1)


def setup_workspace():
	if frappe.db.exists("Workspace", "Smart App"):
		workspace = frappe.get_doc("Workspace", "Smart App")
	else:
		workspace = _build_base_workspace()

	_add_workspace_visuals(workspace)
	_add_workspace_links(workspace)
	_add_commercial_section(workspace)
	_add_logistics_section(workspace)


def _build_base_workspace():
	content = [
		{
			"id": frappe.generate_hash(length=10),
			"type": "header",
			"data": {"text": '<span class="h4"><b>Smart App</b></span>', "col": 12},
		},
		{
			"id": frappe.generate_hash(length=10),
			"type": "paragraph",
			"data": {
				"text": "Inquiry management, marketer performance and trading workflow automation.",
				"col": 12,
			},
		},
		{
			"id": frappe.generate_hash(length=10),
			"type": "header",
			"data": {"text": '<span class="h5">Shortcuts</span>', "col": 12},
		},
	]

	workspace = frappe.new_doc("Workspace")
	workspace.name = "Smart App"
	workspace.title = "Smart App"
	workspace.label = "Smart App"
	workspace.module = MODULE
	workspace.icon = "crm"
	workspace.public = 1
	workspace.is_hidden = 0
	workspace.sequence_id = 10.0

	for s in SHORTCUTS:
		workspace.append("shortcuts", s)
		content.append(
			{
				"id": frappe.generate_hash(length=10),
				"type": "shortcut",
				"data": {"shortcut_name": s["label"], "col": 3},
			}
		)

	workspace.content = json.dumps(content)
	workspace.insert(ignore_permissions=True)
	return workspace


def _has_content_block(content, block_type, **data_match):
	"""Whether `content` already has a block of this type whose data matches
	every key/value given -- used to guard every content.append() so
	re-running setup_workspace() on each migrate doesn't pile up duplicate
	headers/shortcuts/charts/cards every single time."""
	for block in content:
		if block.get("type") != block_type:
			continue
		data = block.get("data", {})
		if all(data.get(k) == v for k, v in data_match.items()):
			return True
	return False


def _dedupe_content_blocks(content):
	"""One-time (but safe to re-run) cleanup for content arrays that already
	accumulated duplicates from before content.append() calls were guarded --
	keeps only the first occurrence of each (type, identifying-field) block."""
	key_field_by_type = {
		"header": "text",
		"paragraph": "text",
		"shortcut": "shortcut_name",
		"chart": "chart_name",
		"number_card": "number_card_name",
		"card": "card_name",
	}
	seen = set()
	deduped = []
	for block in content:
		btype = block.get("type")
		data = block.get("data", {})
		key_field = key_field_by_type.get(btype)
		key = (btype, data.get(key_field)) if key_field else (btype, json.dumps(data, sort_keys=True))
		if key in seen:
			continue
		seen.add(key)
		deduped.append(block)
	return deduped


def _add_workspace_visuals(workspace):
	workspace.reload()
	content = _dedupe_content_blocks(json.loads(workspace.content or "[]"))

	existing_cards = {row.number_card_name for row in workspace.get("number_cards")}
	existing_charts = {row.chart_name for row in workspace.get("charts")}

	key_numbers_header = '<span class="h5">Key Numbers</span>'
	if not _has_content_block(content, "header", text=key_numbers_header):
		content.append(
			{"id": frappe.generate_hash(length=10), "type": "header", "data": {"text": key_numbers_header, "col": 12}}
		)
	for card in CARD_NAMES + COMMERCIAL_CARD_NAMES + LOGISTICS_CARD_NAMES:
		if card not in existing_cards:
			workspace.append("number_cards", {"number_card_name": card, "label": card})
		if not _has_content_block(content, "number_card", number_card_name=card):
			content.append(
				{
					"id": frappe.generate_hash(length=10),
					"type": "number_card",
					"data": {"number_card_name": card, "col": 3},
				}
			)

	charts_header = '<span class="h5">Charts</span>'
	if not _has_content_block(content, "header", text=charts_header):
		content.append(
			{"id": frappe.generate_hash(length=10), "type": "header", "data": {"text": charts_header, "col": 12}}
		)
	for chart in CHART_NAMES + COMMERCIAL_CHART_NAMES + LOGISTICS_CHART_NAMES:
		if chart not in existing_charts:
			workspace.append("charts", {"chart_name": chart, "label": chart})
		if not _has_content_block(content, "chart", chart_name=chart):
			content.append(
				{
					"id": frappe.generate_hash(length=10),
					"type": "chart",
					"data": {"chart_name": chart, "col": 6},
				}
			)

	workspace.content = json.dumps(content)
	workspace.save(ignore_permissions=True)


def _add_workspace_links(workspace):
	"""Classic ERPNext-style grouped Links section: a card per group (Inquiry,
	Masters, Reports) each listing every doctype/report in the app. Only adds
	cards that don't already exist, same as shortcuts/charts/number_cards, so
	it never clobbers anything an Inquiry Manager customised by hand via the
	workspace editor."""
	workspace.reload()
	content = _dedupe_content_blocks(json.loads(workspace.content or "[]"))
	existing_cards = {row.label for row in workspace.get("links") if row.type == "Card Break"}

	links_header = '<span class="h5">Links</span>'
	if not _has_content_block(content, "header", text=links_header):
		content.append(
			{"id": frappe.generate_hash(length=10), "type": "header", "data": {"text": links_header, "col": 12}}
		)

	for card in LINK_CARDS:
		if card["label"] not in existing_cards:
			workspace.append(
				"links",
				{
					"type": "Card Break",
					"label": card["label"],
					"icon": card.get("icon"),
					"link_count": len(card["links"]),
				},
			)
			for link in card["links"]:
				workspace.append(
					"links",
					{
						"type": "Link",
						"label": link["label"],
						"link_type": link["link_type"],
						"link_to": link["link_to"],
						"is_query_report": link.get("is_query_report", 0),
					},
				)
		if _has_content_block(content, "card", card_name=card["label"]):
			continue
		content.append(
			{
				"id": frappe.generate_hash(length=10),
				"type": "card",
				"data": {"card_name": card["label"], "col": 4},
			}
		)

	workspace.content = json.dumps(content)
	workspace.save(ignore_permissions=True)


def _add_commercial_section(workspace):
	"""Shortcuts for the Commercial team's pipeline: assignment overview,
	Quotation/RFQ/Supplier Quotation lists, and the two core ERPNext reports
	for purchase history and RFQ-reply comparison. Same idempotent
	"add if missing" pattern as the rest of the workspace."""
	workspace.reload()
	content = _dedupe_content_blocks(json.loads(workspace.content or "[]"))
	existing_shortcuts = {row.label for row in workspace.get("shortcuts")}

	if not any(b.get("type") == "header" and "Commercial Team" in b.get("data", {}).get("text", "") for b in content):
		content.append(
			{
				"id": frappe.generate_hash(length=10),
				"type": "header",
				"data": {"text": '<span class="h5">Commercial Team</span>', "col": 12},
			}
		)

	for s in COMMERCIAL_SHORTCUTS:
		if s["label"] not in existing_shortcuts:
			workspace.append("shortcuts", s)
			content.append(
				{
					"id": frappe.generate_hash(length=10),
					"type": "shortcut",
					"data": {"shortcut_name": s["label"], "col": 3},
				}
			)

	workspace.content = json.dumps(content)
	workspace.save(ignore_permissions=True)


def _add_logistics_section(workspace):
	"""Shortcuts for the Logistics team's Stage E pipeline: the Shipment
	Kanban/list, the Shipment Region master list, and the Logistics
	Dashboard. Same idempotent "add if missing" pattern as
	_add_commercial_section."""
	if not frappe.db.exists("DocType", "Shipment"):
		return

	workspace.reload()
	content = _dedupe_content_blocks(json.loads(workspace.content or "[]"))
	existing_shortcuts = {row.label for row in workspace.get("shortcuts")}

	if not any(b.get("type") == "header" and "Logistics Team" in b.get("data", {}).get("text", "") for b in content):
		content.append(
			{
				"id": frappe.generate_hash(length=10),
				"type": "header",
				"data": {"text": '<span class="h5">Logistics Team</span>', "col": 12},
			}
		)

	for s in LOGISTICS_SHORTCUTS:
		if s["label"] not in existing_shortcuts:
			workspace.append("shortcuts", s)
			content.append(
				{
					"id": frappe.generate_hash(length=10),
					"type": "shortcut",
					"data": {"shortcut_name": s["label"], "col": 3},
				}
			)

	workspace.content = json.dumps(content)
	workspace.save(ignore_permissions=True)


def add_home_workspace_shortcut():
	"""Best-effort: add a Smart App shortcut card onto the standard Home
	workspace so it's reachable from the very first screen a user sees."""
	if not frappe.db.exists("Workspace", "Home"):
		return

	home = frappe.get_doc("Workspace", "Home")
	already_linked = any(row.label == "Smart App" for row in home.get("shortcuts"))
	if already_linked:
		return

	home.append(
		"shortcuts",
		{"label": "Smart App", "type": "URL", "url": "/app/smart-app", "color": "#3B82F6"},
	)

	content = json.loads(home.content or "[]")
	content.append(
		{
			"id": frappe.generate_hash(length=10),
			"type": "shortcut",
			"data": {"shortcut_name": "Smart App", "col": 3},
		}
	)
	home.content = json.dumps(content)
	home.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Let Inquiry Manager self-serve on the Inquiry Workflow definition
# ---------------------------------------------------------------------------


def grant_inquiry_manager_workflow_access():
	for doctype in ("Workflow", "Workflow State", "Workflow Action Master"):
		_grant_custom_docperm(doctype, "Inquiry Manager", read=1, write=1, select=1)


# Every actual permission column a DocPerm/Custom DocPerm row can carry --
# see _seed_custom_docperm_from_native below for why this exact list matters.
DOCPERM_COLUMNS = (
	"role", "permlevel", "if_owner", "read", "write", "create", "delete",
	"submit", "cancel", "amend", "report", "export", "import", "share",
	"print", "email", "select",
)


def _seed_custom_docperm_from_native(doctype):
	"""Frappe's own Meta.set_custom_permissions() (frappe/model/meta.py) --
	docstring literally "Reset `permissions` with Custom DocPerm if exists"
	-- means the moment ANY Custom DocPerm row exists for a doctype, every
	role's effective permissions on it come *only* from Custom DocPerm,
	completely replacing (not merging with) that doctype's own native
	`permissions` from its DocType JSON. So the very first
	_grant_custom_docperm call for a given core doctype -- adding, say,
	Commercial Officer's own row -- silently revoked every *other* role's
	native access to it too (System Manager included), unless that
	doctype already happened to have Custom DocPerm rows from something
	else. This is exactly what caused a System Manager login to get
	"does not have doctype access via role permission for document
	Address" after this app's own grant ran on a live site -- a real,
	serious regression, not a one-off edge case, since every core
	doctype grant_master_data_access/grant_commercial_access/
	grant_logistics_access ever touches (Address, Contact, Supplier,
	Quotation, Purchase Order, ...) hits this exact same first-grant
	moment.

	Fixed by seeding Custom DocPerm with a verbatim copy of the doctype's
	own native permissions the first time this app ever grants anything
	on it -- the same thing Frappe's own Role Permissions Manager UI does
	before letting a user edit permissions through the Desk, so every
	role that already had default access keeps it. Only runs once per
	doctype (skips immediately if Custom DocPerm rows already exist, from
	this app or from anything else -- never overwrites an existing
	override of unknown origin)."""
	if frappe.db.exists("Custom DocPerm", {"parent": doctype}):
		return

	doctype_doc = frappe.get_cached_doc("DocType", doctype)
	for perm in doctype_doc.get("permissions") or []:
		row = {col: perm.get(col) for col in DOCPERM_COLUMNS}
		frappe.get_doc(
			{
				"doctype": "Custom DocPerm",
				"parent": doctype,
				"parenttype": "DocType",
				"parentfield": "permissions",
				**row,
			}
		).insert(ignore_permissions=True)


def _grant_custom_docperm(doctype, role, **perms):
	"""Reconciles the grant on every run (not just create-once), so widening
	or narrowing a permission set in this file self-heals on the next
	migrate instead of being stuck with whatever was granted the first time
	a given (doctype, role) pair was seen."""
	_seed_custom_docperm_from_native(doctype)

	existing_name = frappe.db.get_value(
		"Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0}, "name"
	)
	if existing_name:
		doc = frappe.get_doc("Custom DocPerm", existing_name)
	else:
		doc = frappe.get_doc(
			{
				"doctype": "Custom DocPerm",
				"parent": doctype,
				"parenttype": "DocType",
				"parentfield": "permissions",
				"role": role,
				"permlevel": 0,
			}
		)

	changed = False
	for key, value in perms.items():
		if doc.get(key) != value:
			doc.set(key, value)
			changed = True

	if doc.is_new():
		doc.insert(ignore_permissions=True)
	elif changed:
		doc.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Restricted sidebar: users whose ONLY roles are Inquiry-related see just the
# Smart App workspace (see smart_app.smart_app.utils.sync_module_profile for
# the per-user auto-assignment, which deliberately leaves mixed-role users —
# e.g. someone who is also a Sales User — untouched).
# ---------------------------------------------------------------------------


def setup_module_profile():
	"""Rebuilds the block list every run (not just on first create) so a
	correction to BUSINESS_MODULES_TO_HIDE self-heals on the next migrate,
	rather than being stuck with whatever list existed when the profile was
	first created."""
	existing_modules = set(frappe.get_all("Module Def", pluck="name"))
	modules_to_block = sorted(m for m in BUSINESS_MODULES_TO_HIDE if m in existing_modules)

	if frappe.db.exists("Module Profile", MODULE_PROFILE_NAME):
		profile = frappe.get_doc("Module Profile", MODULE_PROFILE_NAME)
	else:
		profile = frappe.new_doc("Module Profile")
		profile.module_profile_name = MODULE_PROFILE_NAME

	profile.set("block_modules", [])
	for module in modules_to_block:
		profile.append("block_modules", {"module": module})

	if profile.is_new():
		profile.insert(ignore_permissions=True)
	else:
		profile.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Test users: one login per role, so permissions can be verified end-to-end.
# TEST CREDENTIALS ONLY — the password is only ever set on first creation
# (never reset on a later migrate, so changing it afterwards sticks), and
# these should be disabled, removed, or given a real password before any
# real deployment.
# ---------------------------------------------------------------------------

TEST_USERS = [
	{
		"email": "commercialmanager@smartchem.com",
		"full_name": "Commercial Manager (Test)",
		"role": "Commercial Manager",
	},
	{
		"email": "commercialofficer@smartchem.com",
		"full_name": "Commercial Officer (Test)",
		"role": "Commercial Officer",
	},
	{
		"email": "inquiryofficer@smartchem.com",
		"full_name": "Inquiry Officer (Test)",
		"role": "Inquiry Officer",
	},
	{
		"email": "inquirymanager@smartchem.com",
		"full_name": "Inquiry Manager (Test)",
		"role": "Inquiry Manager",
	},
	{
		"email": "logisticmanager@smartchem.com",
		"full_name": "Logistic Manager (Test)",
		"role": "Logistic Manager",
	},
	{
		"email": "logisticofficer@smartchem.com",
		"full_name": "Logistic Officer (Test)",
		"role": "Logistic Officer",
	},
]

# Longer/mixed-character than a bare "test123" specifically so this doesn't
# get rejected by a site with System Settings > Security > "Enforce Password
# Policy" turned on (Frappe scores password strength via zxcvbn and requires
# a minimum score) -- also explicitly bypassed via ignore_password_policy
# below, so this creates successfully regardless of that setting either way.
TEST_USER_PASSWORD = "Test@12345"


def setup_test_users():
	for u in TEST_USERS:
		if frappe.db.exists("User", u["email"]):
			continue
		user = frappe.new_doc("User")
		user.email = u["email"]
		user.first_name = u["full_name"]
		user.send_welcome_email = 0
		user.user_type = "System User"
		user.new_password = TEST_USER_PASSWORD
		user.flags.ignore_password_policy = True
		user.append("roles", {"role": u["role"]})
		user.insert(ignore_permissions=True)


def backfill_test_user_roles():
	"""setup_test_users only assigns a TEST_USERS entry's role at creation
	time -- `if frappe.db.exists("User", u["email"]): continue` skips
	straight past one that already exists, so a test user created on an
	older migrate, or one that had its role edited/removed by hand from
	Desk, never gets its designated role back automatically. Re-asserts it
	on every migrate instead -- the new rights every role in this app picks
	up (e.g. Commercial Officer/Manager's Purchase Order + Supplier
	Comparative Statement access) are only real for these test accounts if
	they still actually hold the role that grants them."""
	for u in TEST_USERS:
		if not frappe.db.exists("User", u["email"]):
			continue
		user = frappe.get_doc("User", u["email"])
		if u["role"] not in [r.role for r in user.roles]:
			user.append("roles", {"role": u["role"]})
			user.save(ignore_permissions=True)


def backfill_commercial_manager_inquiry_user_role():
	"""sync_inquiry_user_role (utils.py) only fixes up a User's roles on that
	User's own next save -- so a Commercial Manager created before Commercial
	Manager was added to INQUIRY_USER_ROLE_TRIGGERS (or simply never edited
	since) needs a one-time nudge. Re-saving triggers the same validate hook,
	so this reuses that logic rather than duplicating it."""
	if not frappe.db.exists("Role", "Inquiry User"):
		return

	commercial_managers = frappe.get_all(
		"Has Role", filters={"role": "Commercial Manager", "parenttype": "User"}, pluck="parent"
	)
	for user_name in commercial_managers:
		user = frappe.get_doc("User", user_name)
		if "Inquiry User" not in [r.role for r in user.roles]:
			user.save(ignore_permissions=True)


def backfill_commercial_status():
	"""Any Inquiry that existed before commercial_status was added to the
	doctype has NULL there, not the literal string "Unassigned" (Frappe
	doesn't retroactively backfill a new field's default onto existing
	rows) -- normalise those directly so the Commercial Pipeline Kanban
	doesn't show a separate blank column, and so Inquiry.sync_commercial_
	status's own defensive handling of this (see inquiry.py) always has a
	clean starting point going forward."""
	frappe.db.sql(
		"""
		update `tabInquiry`
		set commercial_status = 'Unassigned'
		where commercial_status is null or commercial_status = ''
		"""
	)

	# Separately, any Inquiry assigned via the Assign button before the
	# before_update_after_submit fix (see inquiry.py) has a real
	# commercial_officer on it but got stuck on commercial_status =
	# "Unassigned", because validate()/sync_commercial_status() was never
	# invoked for that save (Frappe only runs validate() for a "save" or
	# "submit" action, not "update_after_submit" -- see the docstring on
	# Inquiry.before_update_after_submit). This is real assignment data,
	# not a display default, so it needs its own targeted correction --
	# only rows genuinely stuck (officer set, status still Unassigned),
	# never touching one already further along the pipeline.
	frappe.db.sql(
		"""
		update `tabInquiry`
		set commercial_status = 'Assigned'
		where commercial_officer is not null
			and commercial_officer != ''
			and commercial_status = 'Unassigned'
		"""
	)


def backfill_comparative_status():
	"""Supplier Comparative Statement.on_submit set `comparative_status`
	via a plain `self.comparative_status = "Completed"` assignment, which
	-- confirmed live -- Frappe silently discards: _save()'s own
	db_update() runs before run_post_save_methods() dispatches on_submit,
	so the row is already written to the database by the time that
	assignment happens. Fixed in supplier_comparative_statement.py
	(now db_set); this corrects every statement already submitted before
	that fix, which is stuck blank despite being docstatus=1."""
	frappe.db.sql(
		"""
		update `tabSupplier Comparative Statement`
		set comparative_status = 'Completed'
		where docstatus = 1 and (comparative_status is null or comparative_status = '')
		"""
	)


def backfill_commission_invoice_indent_value():
	"""Real bug, found 2026-11-13: Commission Invoice.indent_value is
	`read_only` on the doctype (a Commercial Officer can never hand-type
	it) but nothing ever actually SET it either -- every Commission
	Invoice's indent_value has always been blank, and `calculate_
	commission`'s own "Percentage of Indent Value" component type
	computes `flt(self.indent_value) * flt(row.percentage) / 100`, which
	is zero regardless of the percentage entered whenever indent_value is
	blank. Fixed at the source in _build_commission_invoice_from_indent
	(commission_invoice.py); this backfills every existing record's
	indent_value from its own linked Indent's total_amount.

	Deliberately only backfills the `indent_value` display field itself,
	never recomputes/rewrites gross_commission, net_commission, or
	components on an already-SUBMITTED Commission Invoice -- those numbers
	may already be reflected in a real, already-posted Sales Invoice
	(create_and_submit_sales_invoice), and silently rewriting a posted
	invoice's own backing numbers after the fact is a books-integrity risk
	outside what a migrate-time backfill should ever do (same reasoning
	as every other "don't touch GL retroactively" call elsewhere in this
	app). A DRAFT Commission Invoice is safe to fully recompute, since
	nothing has posted yet, so this does that too.

	Flags (print only, not an automatic fix) every already-SUBMITTED
	Commission Invoice that has a "Percentage of Indent Value" component
	recorded at zero amount -- the real, practical symptom of this bug --
	so a human can decide whether a supplementary invoice is actually
	owed. This script does not, and should not, decide that on its own."""
	drafts = frappe.get_all(
		"Commission Invoice",
		filters={"docstatus": 0, "indent": ("is", "set")},
		fields=["name", "indent"],
	)
	for row in drafts:
		if frappe.db.get_value("Commission Invoice", row.name, "indent_value"):
			continue
		total_amount = frappe.db.get_value("Indent", row.indent, "total_amount")
		if not total_amount:
			continue
		# flags.ignore_mandatory + a per-record try/except -- confirmed
		# live (2026-11-13) that a plain .save() here aborted this WHOLE
		# step (caught by run_step, logged, printed as a generic warning)
		# the moment any one draft Commission Invoice had some unrelated
		# mandatory field still blank, exactly the normal state for an
		# in-progress draft someone hasn't finished filling in yet -- a
		# migration backfill correcting one field has no business failing
		# site-wide over that, and must never let one bad record block
		# every other one behind it in the loop either.
		try:
			doc = frappe.get_doc("Commission Invoice", row.name)
			doc.indent_value = total_amount
			doc.flags.ignore_mandatory = True
			doc.save(ignore_permissions=True)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"backfill_commission_invoice_indent_value: {row.name}")

	frappe.db.sql(
		"""
		update `tabCommission Invoice` ci
		inner join `tabIndent` i on i.name = ci.indent
		set ci.indent_value = i.total_amount
		where ci.docstatus = 1
			and (ci.indent_value is null or ci.indent_value = 0)
			and i.total_amount is not null and i.total_amount != 0
		"""
	)

	underbilled = frappe.db.sql(
		"""
		select distinct ci.name
		from `tabCommission Invoice` ci
		inner join `tabCommission Invoice Component` cic on cic.parent = ci.name
		where ci.docstatus = 1
			and cic.component_type = 'Percentage of Indent Value'
			and cic.percentage > 0
			and (cic.amount is null or cic.amount = 0)
		""",
		as_dict=True,
	)
	if underbilled:
		names = ", ".join(row.name for row in underbilled)
		print(
			f"[smart_app] WARNING: {len(underbilled)} already-submitted Commission "
			f"Invoice(s) have a 'Percentage of Indent Value' component recorded at "
			f"zero despite a nonzero percentage -- almost certainly under-billed by "
			f"this bug, and their already-posted Sales Invoice was NOT touched by "
			f"this backfill. Review and raise a supplementary invoice if warranted: "
			f"{names}"
		)


def backfill_commission_status():
	"""Commission Invoice.on_submit had the exact same plain-assignment
	bug as Supplier Comparative Statement above (see
	backfill_comparative_status) -- this corrects every Commission
	Invoice already submitted before the db_set fix, which is stuck
	blank despite being docstatus=1. Run before backfill_indent_status,
	which depends on commission_status already being correct here."""
	# Its own Sales Invoice is already fully paid -- Received.
	frappe.db.sql(
		"""
		update `tabCommission Invoice` ci
		inner join `tabSales Invoice` si on si.name = ci.sales_invoice
		set ci.commission_status = 'Received'
		where ci.docstatus = 1
			and (ci.commission_status is null or ci.commission_status = '')
			and si.outstanding_amount = 0
		"""
	)
	# write_off_and_close already ran (it correctly used db_set itself,
	# so write_off_reason is reliable) but commission_status wasn't set
	# yet when that happened, because on_submit never got it there first.
	frappe.db.sql(
		"""
		update `tabCommission Invoice`
		set commission_status = 'Written Off'
		where docstatus = 1
			and (commission_status is null or commission_status = '')
			and write_off_reason is not null and write_off_reason != ''
		"""
	)
	# Everything else submitted and still blank -- just Submitted, same
	# as a freshly-submitted one with nothing received yet.
	frappe.db.sql(
		"""
		update `tabCommission Invoice`
		set commission_status = 'Submitted'
		where docstatus = 1 and (commission_status is null or commission_status = '')
		"""
	)


def backfill_indent_status():
	"""Indent.on_submit had the exact same plain-assignment bug as
	Supplier Comparative Statement/Commission Invoice above (see
	backfill_comparative_status) -- this corrects every Indent already
	submitted before the db_set fix, which is stuck blank (or, on one
	site, the literal string "Draft" -- not even a valid `indent_status`
	Select option, left over from an earlier version of this doctype)
	despite being docstatus=1. Must run after backfill_commission_status,
	since the "already Closed" branch here depends on commission_status
	already being correct."""
	# Its Commission Invoice already reached Received/Written Off --
	# should already be Closed. `indent_status is null or ... not in (...)`
	# deliberately, not just `not in` -- SQL's NOT IN never matches a NULL
	# column against anything, so a blank indent_status would otherwise
	# silently fail to match here at all.
	frappe.db.sql(
		"""
		update `tabIndent` i
		inner join `tabCommission Invoice` ci on ci.indent = i.name and ci.docstatus = 1
		set i.indent_status = 'Closed'
		where i.docstatus = 1
			and (i.indent_status is null or i.indent_status not in ('In Process', 'Closed'))
			and ci.commission_status in ('Received', 'Written Off')
		"""
	)
	# Everything else submitted and not already a valid status -- just
	# In Process, same as a freshly-submitted Indent.
	frappe.db.sql(
		"""
		update `tabIndent`
		set indent_status = 'In Process'
		where docstatus = 1
			and (indent_status is null or indent_status not in ('In Process', 'Closed'))
		"""
	)


def backfill_party_price_lists():
	"""ensure_default_price_list (utils.py) only runs automatically for a
	*new* Customer/Supplier via their after_insert hook -- this applies the
	same thing to every party that already existed before that feature was
	added, so multi-price management isn't limited to records created from
	here on."""
	from smart_app.smart_app.utils import ensure_default_price_list

	for customer in frappe.get_all("Customer", fields=["name", "customer_name", "default_price_list"]):
		if not customer.default_price_list:
			ensure_default_price_list("Customer", customer.name, customer.customer_name or customer.name)

	for supplier in frappe.get_all("Supplier", fields=["name", "supplier_name", "default_price_list"]):
		if not supplier.default_price_list:
			ensure_default_price_list("Supplier", supplier.name, supplier.supplier_name or supplier.name)


def backfill_item_default_warehouse():
	"""ensure_item_default_warehouse (utils.py, Item.validate) only fixes up a
	stock Item's Item Defaults on that Item's own next save -- so any stock
	Item created before this fix shipped (or simply never re-saved since)
	still has none, and will trip ERPNext's own "Warehouse is mandatory for
	stock Item" validation the next time it's used with a qty on a Request
	for Quotation, Supplier Quotation, or Purchase Order. Same gap, applied
	directly to every existing stock Item that's missing a default for the
	site's global default Company."""
	from smart_app.smart_app.utils import get_default_warehouse_for_company

	company = frappe.defaults.get_global_default("company")
	if not company:
		return

	warehouse = get_default_warehouse_for_company(company)
	if not warehouse:
		return

	stock_items = frappe.get_all("Item", filters={"is_stock_item": 1, "disabled": 0}, pluck="name")
	for item_code in stock_items:
		if frappe.db.exists("Item Default", {"parent": item_code, "company": company}):
			continue
		item = frappe.get_doc("Item", item_code)
		item.append("item_defaults", {"company": company, "default_warehouse": warehouse})
		item.save(ignore_permissions=True)


def backfill_supplier_bank_details():
	"""ensure_supplier_bank_details (utils.py, Supplier.validate) only fixes
	up a Supplier's structured bank_*/seller_address_display fields on that
	Supplier's own next save -- applies the same parse directly to every
	Supplier that already existed before those fields were added, so all
	345 imported by smart_app.supplier_import get their Indent-ready bank
	details without needing to be individually re-saved first. Only ever
	fills a field that's currently blank."""
	from smart_app.smart_app.utils import parse_supplier_details_text

	bank_fields = ["bank_beneficiary_name", "bank_name", "bank_address", "bank_account_no", "swift_code"]
	fields = ["name", "supplier_details", "seller_address_display", *bank_fields]

	for supplier in frappe.get_all("Supplier", fields=fields):
		parsed = parse_supplier_details_text(supplier.get("supplier_details"))
		for fieldname, value in parsed.items():
			if not supplier.get(fieldname):
				frappe.db.set_value("Supplier", supplier.name, fieldname, value, update_modified=False)


def backfill_convert_inquiry_marketer_to_marketer_doctype():
	"""Inquiry.marketer used to link straight to Employee; it now links to
	this app's own Marketer doctype instead (see setup_customer_marketer_field
	and the Marketer doctype itself), so Customer can share the same field.
	Every distinct Employee an existing Inquiry still names as its Marketer
	gets its own Marketer record (reusing one that already exists for that
	Employee's own linked User, if any -- see ensure_marketer_record_for_user
	in utils.py, which every *new* Employee/User pairing already goes
	through), and every such Inquiry is repointed at it directly via SQL --
	bypassing Inquiry.validate() deliberately, since this is a one-time
	field-target migration, not a real reassignment, and shouldn't log a
	marketer_history entry or ask anyone to update a Customer."""
	if not frappe.get_meta("Inquiry").has_field("marketer_history"):
		return

	old_values = frappe.db.sql(
		"select distinct marketer from `tabInquiry` where marketer is not null and marketer != ''",
		pluck=True,
	)
	if not old_values:
		return

	employee_names = set(frappe.get_all("Employee", pluck="name"))
	marketer_names = set(frappe.get_all("Marketer", pluck="name"))

	for value in old_values:
		if value in marketer_names or value not in employee_names:
			# Already a Marketer record, or not a recognisable Employee
			# reference either -- nothing safe to convert, leave it alone.
			continue

		employee = frappe.db.get_value("Employee", value, ["employee_name", "user_id"], as_dict=True)
		marketer_name = None
		if employee.user_id:
			marketer_name = frappe.db.get_value("Marketer", {"user": employee.user_id}, "name")
		if not marketer_name:
			marketer_name = employee.employee_name or value
			if frappe.db.exists("Marketer", marketer_name):
				marketer_name = f"{marketer_name} ({value})"
			frappe.get_doc(
				{
					"doctype": "Marketer",
					"marketer_name": marketer_name,
					"user": employee.user_id,
					"employee": value,
				}
			).insert(ignore_permissions=True)
			marketer_names.add(marketer_name)

		frappe.db.sql("update `tabInquiry` set marketer = %s where marketer = %s", (marketer_name, value))

	frappe.db.commit()


def backfill_cleanup_stale_employee_marketer_permissions():
	"""The old Marketer -> Employee User Permission (see the since-removed
	sync_marketer_permission_for_employee in utils.py) is inert now that
	Inquiry.marketer links to Marketer, not Employee -- but left in the
	database it's just confusing clutter. The new Marketer -> User
	Permission is maintained separately (sync_marketer_user_permission)."""
	stale = frappe.get_all(
		"User Permission", filters={"allow": "Employee", "applicable_for": "Inquiry"}, pluck="name"
	)
	for name in stale:
		frappe.delete_doc("User Permission", name, ignore_permissions=True)


def backfill_rfq_quotation_links():
	"""The `quotation` traceability field on Request for Quotation (see
	setup_quotation_integration) is new -- any RFQ created before it existed
	only ever got `inquiry` set. Where that Inquiry has exactly one
	Quotation against it, that's unambiguously this RFQ's source -- fill it
	in directly; left blank wherever it's ambiguous (more than one
	Quotation against the same Inquiry) rather than guessing."""
	if not frappe.db.exists("DocType", "Request for Quotation"):
		return
	if not frappe.get_meta("Request for Quotation").has_field("quotation"):
		return

	rfqs = frappe.get_all(
		"Request for Quotation",
		filters={"inquiry": ["is", "set"]},
		fields=["name", "inquiry", "quotation"],
	)
	for rfq in rfqs:
		if rfq.quotation:
			continue
		quotations = frappe.get_all("Quotation", filters={"inquiry": rfq.inquiry}, pluck="name")
		if len(quotations) == 1:
			frappe.db.set_value("Request for Quotation", rfq.name, "quotation", quotations[0])


# ---------------------------------------------------------------------------
# Email branding: replace Frappe/ERPNext's generic footer on outgoing
# emails (used by RFQ supplier emails, among everything else) with a
# placeholder that's obviously meant to be edited — this app has no way to
# know your company's real name/address, so it deliberately does not
# fabricate one. Left alone if you've already customised
# email_footer_address yourself.
# ---------------------------------------------------------------------------


def setup_email_branding():
	settings = frappe.get_single("System Settings")
	changed = False

	if not settings.email_footer_address:
		settings.email_footer_address = (
			"Your Company Name — update this in System Settings > Email > "
			"Email Footer Address"
		)
		changed = True

	if not settings.disable_standard_email_footer:
		settings.disable_standard_email_footer = 1
		changed = True

	if changed:
		settings.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Email Template: a reusable, editable format for the RFQ supplier message
# (Request for Quotation's own message_for_supplier field), rather than
# every Commercial Officer writing that email from scratch each time.
# Edit its wording any time from Settings > Email > Email Template.
# ---------------------------------------------------------------------------

RFQ_EMAIL_TEMPLATE_NAME = "Request for Quotation - Supplier Message"

RFQ_EMAIL_TEMPLATE_SUBJECT = "Request for Quotation - {{ name }}"

# Variables available here come from RequestforQuotation.supplier_rfq_mail in
# ERPNext core (erpnext/buying/doctype/request_for_quotation/
# request_for_quotation.py) -- it renders this against a FLAT dict
# (self.as_dict(), i.e. every RFQ field directly: name, company, items, ...,
# plus supplier/supplier_name/portal_link/update_password_link/user_fullname
# merged in on top) -- there is no "doc" wrapper, so `{{ doc.name }}` would
# silently render blank. portal_link is the supplier's actual way to respond
# (a "Submit your Quotation" button to the RFQ portal) -- the original
# version of this template omitted it entirely, so a supplier receiving that
# email had no way to act on it at all.
RFQ_EMAIL_TEMPLATE_BODY = """
<div style="font-family: Arial, Helvetica, sans-serif; color: #1f2937; max-width: 640px;">
<p>Dear {{ supplier_name or supplier }},</p>
<p>{{ company }} would like to request your best quotation for the item(s) listed below.
Please share your price, lead time, and payment terms at your earliest convenience.</p>
<table style="border-collapse: collapse; width: 100%; margin: 16px 0;">
<thead>
<tr style="background: #0f172a; color: #ffffff;">
<th style="padding: 8px; text-align: left; border: 1px solid #0f172a;">Item</th>
<th style="padding: 8px; text-align: left; border: 1px solid #0f172a;">Qty</th>
<th style="padding: 8px; text-align: left; border: 1px solid #0f172a;">UOM</th>
<th style="padding: 8px; text-align: left; border: 1px solid #0f172a;">Required By</th>
</tr>
</thead>
<tbody>
{% for item in items %}
<tr>
<td style="padding: 8px; border: 1px solid #cbd5e1;">{{ item.item_name or item.item_code }}</td>
<td style="padding: 8px; border: 1px solid #cbd5e1;">{{ item.qty }}</td>
<td style="padding: 8px; border: 1px solid #cbd5e1;">{{ item.uom }}</td>
<td style="padding: 8px; border: 1px solid #cbd5e1;">{{ item.schedule_date }}</td>
</tr>
{% endfor %}
</tbody>
</table>
<p>{{ portal_link }}{% if update_password_link %} {{ update_password_link }}{% endif %}</p>
<p>Thank you,<br>{{ user_fullname }}<br>{{ company }}</p>
</div>
""".strip()


def setup_email_templates():
	"""Self-healing, but only over content this installer generated itself --
	if a Commercial Manager has since edited the wording from Settings >
	Email > Email Template, that customisation is left alone rather than
	silently overwritten on the next migrate."""
	previously_generated_bodies = (
		RFQ_EMAIL_TEMPLATE_BODY,
		# the original template this replaced -- referenced `doc.company`
		# against a flat context (silently rendered blank) and never
		# included a portal_link, so a supplier had no way to actually
		# respond to the RFQ.
		"""<p>Dear Sir/Madam,</p>
<p>We would like to request your best quotation for the items listed below.
Please share your price, lead time, and payment terms at your earliest
convenience.</p>
<p>Thank you,<br>{{ doc.company }}</p>""",
	)

	if frappe.db.exists("Email Template", RFQ_EMAIL_TEMPLATE_NAME):
		template = frappe.get_doc("Email Template", RFQ_EMAIL_TEMPLATE_NAME)
		if template.response.strip() in previously_generated_bodies:
			template.subject = RFQ_EMAIL_TEMPLATE_SUBJECT
			template.response = RFQ_EMAIL_TEMPLATE_BODY
			template.save(ignore_permissions=True)
		return

	frappe.get_doc(
		{
			"doctype": "Email Template",
			"name": RFQ_EMAIL_TEMPLATE_NAME,
			"subject": RFQ_EMAIL_TEMPLATE_SUBJECT,
			"response": RFQ_EMAIL_TEMPLATE_BODY,
		}
	).insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Letter Head: the firm's own corporate letterhead (source PDF at
# D:\Others\smart_chem\Latter Head.pdf), sliced into a header band (top
# colour stripe, logo, tagline, rule) and a footer band (rule, contact
# icons, Lahore/Karachi office addresses) and shipped as static app assets
# (smart_app/public/images/letterhead_{header,footer}.png -- no File
# doctype attachment needed, `image`/Attach fields are just path strings;
# see set_image_as_html in Frappe's own Letter Head controller). Deliberately
# `source="HTML"` / `footer_source="HTML"` with a plain `width: 100%` <img>
# in each, not the built-in `source="Image"` fixed-pixel-width mechanism --
# every print format in this app (and every native ERPNext one) uses a
# different page margin, so a hardcoded pixel width would overflow on some
# and look undersized on others; width:100% always exactly fills whatever
# margin-constrained content width that specific print format ends up with.
#
# `Letter Head.before_insert` unconditionally forces `source = "Image"` on
# first insert ("for better UX, let user set from attachment") -- harmless
# here since it only touches `source`, not `content`/`footer`, but it does
# mean a brand-new site needs one extra save right after insert to put
# `source` back to "HTML" so the Desk form shows the right (editable) HTML
# section afterwards; `changed` reconciles this the same way on every
# later migrate too, self-healing if it's ever out of sync.
# ---------------------------------------------------------------------------

LETTER_HEAD_NAME = "Smart Chemicals Pvt Ltd"

LETTER_HEAD_HEADER_HTML = (
	'<div style="text-align: center;">'
	'<img src="/assets/smart_app/images/letterhead_header.png" '
	'alt="Smart Chemicals Pvt Ltd" style="width: 100%; display: block;">'
	"</div>"
)

LETTER_HEAD_FOOTER_HTML = (
	'<div style="text-align: center;">'
	'<img src="/assets/smart_app/images/letterhead_footer.png" '
	'alt="Smart Chemicals Pvt Ltd" style="width: 100%; display: block;">'
	"</div>"
)


def setup_letter_head():
	if frappe.db.exists("Letter Head", LETTER_HEAD_NAME):
		doc = frappe.get_doc("Letter Head", LETTER_HEAD_NAME)
		is_new = False
	else:
		doc = frappe.new_doc("Letter Head")
		doc.letter_head_name = LETTER_HEAD_NAME
		is_new = True

	changed = (
		is_new
		or doc.source != "HTML"
		or doc.content != LETTER_HEAD_HEADER_HTML
		or doc.footer_source != "HTML"
		or doc.footer != LETTER_HEAD_FOOTER_HTML
		or not doc.is_default
		or doc.disabled
	)

	doc.source = "HTML"
	doc.content = LETTER_HEAD_HEADER_HTML
	doc.footer_source = "HTML"
	doc.footer = LETTER_HEAD_FOOTER_HTML
	doc.is_default = 1
	doc.disabled = 0

	if is_new:
		doc.insert(ignore_permissions=True)
		# before_insert (Frappe core) just forced source back to "Image" --
		# reconcile immediately so the Desk form reflects HTML/HTML, not a
		# half-set Image state.
		doc.reload()
		doc.source = "HTML"
		doc.content = LETTER_HEAD_HEADER_HTML
		doc.footer_source = "HTML"
		doc.footer = LETTER_HEAD_FOOTER_HTML
		doc.is_default = 1
		doc.save(ignore_permissions=True)
	elif changed:
		doc.save(ignore_permissions=True)

	# Both default to checked on a fresh site already, but reconciled
	# explicitly here so a site where either was unchecked by hand still
	# shows the letterhead on every print, every page, going forward.
	print_settings = frappe.get_single("Print Settings")
	settings_changed = False
	if not print_settings.with_letterhead:
		print_settings.with_letterhead = 1
		settings_changed = True
	if not print_settings.repeat_header_footer:
		print_settings.repeat_header_footer = 1
		settings_changed = True
	if settings_changed:
		print_settings.save(ignore_permissions=True)

	# Belt-and-suspenders: Letter Head's own is_default=1 (above) already
	# makes it the site-wide fallback for every document with no letter_head
	# of its own set, but Company's own default_letter_head is what a few
	# core doctypes (e.g. POS, some regional print templates) check first --
	# keep both wired to the same Letter Head rather than leaving a second,
	# separate place this could silently point somewhere else.
	for company in frappe.get_all("Company", pluck="name"):
		if frappe.db.get_value("Company", company, "default_letter_head") != LETTER_HEAD_NAME:
			frappe.db.set_value("Company", company, "default_letter_head", LETTER_HEAD_NAME)
