# Copyright (c) 2026, Smart Chem and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt

APPLICABLE_FOR = "Inquiry"
INQUIRY_ROLES = {"Inquiry Officer", "Marketer", "Inquiry Manager"}
UMBRELLA_ROLE = "Inquiry User"
MODULE_PROFILE_NAME = "Inquiry Team"
# Roles that don't count as "this user also needs access elsewhere" when
# deciding whether to restrict their sidebar to just Smart App.
NON_RESTRICTIVE_ROLES = {"All", "Guest", "Desk User", "Employee", UMBRELLA_ROLE} | INQUIRY_ROLES
# Who needs the Inquiry User umbrella role (see sync_inquiry_user_role) --
# deliberately a SEPARATE set from INQUIRY_ROLES, not a superset of it,
# because INQUIRY_ROLES also drives sync_module_profile (restricted sidebar)
# and auto_assign_marketer_role, and Commercial Manager must never trigger
# either of those, only the workflow-edit gate below.
INQUIRY_USER_ROLE_TRIGGERS = INQUIRY_ROLES | {"Commercial Manager"}


def sync_module_profile(doc, method=None):
	"""User.validate: give users whose roles are *entirely* Inquiry-related a
	focused sidebar (Smart App only) via a shared Module Profile, hiding every
	other workspace. Deliberately skipped for System Manager and for anyone
	who also holds a role outside this app (e.g. Sales User) so their access
	elsewhere is never touched — and only ever applied/removed if this is the
	profile we set in the first place, so a manually chosen Module Profile is
	always left alone."""
	if not frappe.db.exists("Module Profile", MODULE_PROFILE_NAME):
		return

	current_roles = {r.role for r in doc.get("roles")}
	if "System Manager" in current_roles:
		return

	has_inquiry_role = bool(current_roles & INQUIRY_ROLES)
	has_other_roles = bool(current_roles - NON_RESTRICTIVE_ROLES)

	if has_inquiry_role and not has_other_roles:
		if not doc.module_profile:
			doc.module_profile = MODULE_PROFILE_NAME
	elif doc.module_profile == MODULE_PROFILE_NAME and has_other_roles:
		doc.module_profile = None


def sync_inquiry_user_role(doc, method=None):
	"""User.validate: keep the internal "Inquiry User" umbrella role (used
	only to satisfy the Inquiry Workflow's single-role `allow_edit` slot) in
	sync with whether this user needs it -- any of the three real Inquiry
	roles, OR Commercial Manager (who must be able to edit an Inquiry -- to
	set commercial_officer -- no matter what inquiry_status/workflow state
	it's currently in). Runs in `validate` (not `on_update`) so the role
	list is fixed up as part of the same save instead of triggering a
	second, recursive save."""
	if not frappe.db.exists("Role", UMBRELLA_ROLE):
		return

	current_roles = {r.role for r in doc.get("roles")}
	needs_umbrella_role = bool(current_roles & INQUIRY_USER_ROLE_TRIGGERS)
	has_umbrella_role = UMBRELLA_ROLE in current_roles

	if needs_umbrella_role and not has_umbrella_role:
		doc.append("roles", {"role": UMBRELLA_ROLE})
	elif has_umbrella_role and not needs_umbrella_role:
		doc.set("roles", [r for r in doc.get("roles") if r.role != UMBRELLA_ROLE])


def auto_assign_marketer_role(doc, method=None):
	"""Employee.on_update: Employee carries full create+write for Inquiry
	Officer/Marketer/Inquiry Manager so the Marketer link field's own
	"+ Create a New Employee" quick-create works the same way every other
	Link field in this app does — but that generic Employee form has no way
	to also assign a role. So: whenever an Employee gets a `user_id` linked
	by someone holding one of our Inquiry roles, auto-grant that user the
	Marketer role, since linking a user from this app's context only makes
	sense if they're meant to become a Marketer. Left alone for anyone
	editing Employee without any Inquiry role (e.g. HR staff), so this never
	surprises an unrelated Employee edit."""
	if not doc.user_id:
		return

	session_roles = set(frappe.get_roles(frappe.session.user))
	if not (session_roles & INQUIRY_ROLES):
		return

	user = frappe.get_doc("User", doc.user_id)
	if "Marketer" not in [r.role for r in user.roles]:
		user.append("roles", {"role": "Marketer"})
		user.save(ignore_permissions=True)

	ensure_marketer_record_for_user(doc.user_id, doc.employee_name, doc.name)


def ensure_marketer_record_for_user(user, display_name, employee=None):
	"""Give a User who's just become a Marketer (auto_assign_marketer_role
	above) their own Marketer master record if they don't already have
	one -- Inquiry.marketer links to Marketer, not Employee/User directly,
	so without this a brand-new Marketer would have nothing to be assigned
	to Inquiries as. Named after the Employee's own name, falling back to
	appending the User's own name on a collision (two Employees sharing a
	display name)."""
	if frappe.db.exists("Marketer", {"user": user}):
		return

	marketer_name = display_name or user
	if frappe.db.exists("Marketer", marketer_name):
		marketer_name = f"{marketer_name} ({user})"

	frappe.get_doc(
		{
			"doctype": "Marketer",
			"marketer_name": marketer_name,
			"user": user,
			"employee": employee,
		}
	).insert(ignore_permissions=True)


def sync_marketer_user_permission(doc, method=None):
	"""Marketer.on_update: keep a Marketer's own scoped User Permission
	(restricting them, via Inquiry's `marketer` field, to Inquiries they're
	actually assigned to -- see enforce_marketer_restriction in inquiry.py
	for the server-side guard this backs up) in sync with whether the
	linked User still actually holds the Marketer role. Scoped to the
	Inquiry doctype only via `applicable_for`, so it never restricts this
	same User's access elsewhere."""
	existing = frappe.db.get_value(
		"User Permission",
		{"allow": "Marketer", "for_value": doc.name, "applicable_for": APPLICABLE_FOR},
		["name", "user"],
		as_dict=True,
	)
	should_have_permission = (
		doc.user and not doc.is_disabled and "Marketer" in frappe.get_roles(doc.user)
	)

	if should_have_permission:
		if existing and existing.user == doc.user:
			return
		if existing:
			frappe.delete_doc("User Permission", existing.name, ignore_permissions=True)
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": doc.user,
				"allow": "Marketer",
				"for_value": doc.name,
				"applicable_for": APPLICABLE_FOR,
				"apply_to_all_doctypes": 0,
			}
		).insert(ignore_permissions=True)
	elif existing:
		frappe.delete_doc("User Permission", existing.name, ignore_permissions=True)


def sync_marketer_user_permission_for_user(doc, method=None):
	"""User.on_update: role changes may add/remove the Marketer role --
	re-sync every Marketer record linked to this User to match."""
	for marketer in frappe.get_all("Marketer", filters={"user": doc.name}, pluck="name"):
		sync_marketer_user_permission(frappe.get_doc("Marketer", marketer))


COMMERCIAL_STATUS_ORDER = [
	"Unassigned",
	"Assigned",
	"RFQ Created",
	"RFQ Sent",
	"Comparative Statement Completed",
	"Quotation Created",
	"Quotation Approved",
	"Shared to Marketer",
]


def sync_commercial_officer_user_permission(doc, method=None):
	"""User.on_update: a Commercial Officer's `commercial_officer` value on
	Inquiry is a direct Link to User (not via Employee like Marketer), so a
	single standing User Permission — scoped to the Inquiry doctype only via
	`applicable_for`, exactly like the Marketer one — is enough to restrict
	them to Inquiries assigned to themselves. Inquiry's own `inquiry_officer`
	field has `ignore_user_permissions` set specifically so this doesn't
	also filter by that unrelated field."""
	existing = frappe.db.get_value(
		"User Permission",
		{"user": doc.name, "allow": "User", "for_value": doc.name, "applicable_for": APPLICABLE_FOR},
		"name",
	)
	has_role = "Commercial Officer" in [r.role for r in doc.get("roles")]

	if has_role and not existing:
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": doc.name,
				"allow": "User",
				"for_value": doc.name,
				"applicable_for": APPLICABLE_FOR,
				"apply_to_all_doctypes": 0,
			}
		).insert(ignore_permissions=True)
	elif not has_role and existing:
		frappe.delete_doc("User Permission", existing, ignore_permissions=True)


def advance_inquiry_commercial_status(inquiry_name, new_status):
	"""Only ever moves commercial_status forward (Unassigned -> Assigned ->
	RFQ Created -> RFQ Sent -> Comparative Statement Completed -> Quotation
	Created -> Quotation Approved -> Shared to Marketer -- see
	COMMERCIAL_STATUS_ORDER above), never backward -- e.g. a second RFQ
	created after the Comparative Statement is already done shouldn't reset
	the status to "RFQ Created".

	The Quotation is now built from the Comparative Statement, not the
	other way round (Inquiry Manager correction, 2026-10-30: "RFQ ... After
	comparison of prices he will prepare the Quotation that will be
	approved and shared to marketer") -- Quotation Created/Approved/Shared
	to Marketer therefore sit AFTER RFQ Sent/Comparative Statement
	Completed in this order, not before RFQ Created as the original build
	had it."""
	if not inquiry_name:
		return

	current_status = frappe.db.get_value("Inquiry", inquiry_name, "commercial_status")
	if current_status is None:
		return

	try:
		is_forward = COMMERCIAL_STATUS_ORDER.index(new_status) > COMMERCIAL_STATUS_ORDER.index(
			current_status
		)
	except ValueError:
		return

	if is_forward:
		frappe.db.set_value("Inquiry", inquiry_name, "commercial_status", new_status)


def update_inquiry_on_quotation_created(doc, method=None):
	"""Quotation.after_insert: advance the source Inquiry's commercial_status."""
	if doc.get("inquiry"):
		advance_inquiry_commercial_status(doc.inquiry, "Quotation Created")


def update_inquiry_on_rfq_submit(doc, method=None):
	"""Request for Quotation.on_submit: advance the source Inquiry's
	commercial_status once the RFQ is actually submitted (not just drafted),
	since submission is the precondition for send_supplier_emails to work."""
	if doc.get("inquiry"):
		advance_inquiry_commercial_status(doc.inquiry, "RFQ Sent")


def advance_inquiry_on_comparative_statement_submit(doc, method=None):
	"""Supplier Comparative Statement.on_submit: advance the source
	Inquiry's commercial_status once supplier prices have actually been
	compared and a winner picked for every item (before_submit's own gate)
	-- the precondition for preparing the Quotation
	(create_quotation_from_comparative_statement, supplier_comparative_
	statement.py)."""
	if doc.get("inquiry"):
		advance_inquiry_commercial_status(doc.inquiry, "Comparative Statement Completed")


def enforce_single_preferred_supplier(doc, method=None):
	"""Item.validate: an Item can carry several Suppliers on file (see
	setup_item_supplier_customization in install.py, which adds
	`supplier_type` and `is_preferred_supplier` to the native "Supplier
	Items" table) -- only one of them should ever be flagged preferred at a
	time, so there's one unambiguous default to point to. If a user checks
	a second row, silently uncheck the earlier one(s) rather than blocking
	the save with a validation error."""
	seen_preferred = False
	for row in doc.get("supplier_items") or []:
		if row.get("is_preferred_supplier"):
			if seen_preferred:
				row.is_preferred_supplier = 0
			else:
				seen_preferred = True


def get_default_warehouse_for_company(company):
	"""Best-effort resolution of a company's default Warehouse. Used both by
	ensure_item_default_warehouse below and by inquiry.py's RFQ item builder
	(create_request_for_quotation / get_request_for_quotation_data) to fill
	in a row's `warehouse` -- ERPNext's own erpnext.buying.utils.
	validate_stock_item_warehouse throws "Row #{n}: Warehouse is mandatory
	for stock Item {item}" the instant a stock Item's row has a qty but no
	warehouse, on *every* save (not just submit) of Request for Quotation,
	Supplier Quotation, or Purchase Order (see RequestForQuotation.validate /
	SupplierQuotation.validate, both of which call validate_for_items
	unconditionally)."""
	if not company:
		return None

	stock_settings_warehouse = frappe.db.get_single_value("Stock Settings", "default_warehouse")
	if (
		stock_settings_warehouse
		and frappe.db.get_value("Warehouse", stock_settings_warehouse, "company") == company
	):
		return stock_settings_warehouse

	# Every Company gets a "Stores - <abbr>" warehouse created automatically
	# by core ERPNext when the Company itself is created -- the standard
	# default target if Stock Settings doesn't name one explicitly.
	stores = frappe.db.get_value(
		"Warehouse", {"company": company, "warehouse_name": "Stores", "disabled": 0}, "name"
	)
	if stores:
		return stores

	return frappe.db.get_value(
		"Warehouse",
		{"company": company, "is_group": 0, "disabled": 0},
		"name",
		order_by="creation asc",
	)


def ensure_item_default_warehouse(doc, method=None):
	"""Item.validate: give a stock Item a default Warehouse for the site's
	default Company if it doesn't have one, so it never trips ERPNext's own
	"Warehouse is mandatory for stock Item" validation the moment it's used
	with a qty on a Request for Quotation / Supplier Quotation / Purchase
	Order (see get_default_warehouse_for_company above for exactly which
	core check this is).

	Every Item quick-created from an Item Link field in this app (Inquiry
	Item / Quotation Item / RFQ Item -- see grant_master_data_access in
	install.py, "a NPD Inquiry is often about an item that doesn't exist
	yet") defaults "Maintain Stock" ON with an empty Item Defaults table --
	core ERPNext's own backfill for that (update_defaults_from_item_group in
	erpnext/stock/doctype/item/item.py) only pulls from the *current user's*
	personal default warehouse (frappe.defaults.get_defaults()), which no
	Inquiry/Commercial role here has ever had a reason to set. Filled in here
	instead, for the site's global default Company only -- least-surprise,
	and doesn't invent defaults for companies this app was never told about."""
	if not doc.is_stock_item:
		return

	company = frappe.defaults.get_global_default("company")
	if not company:
		return
	if any(d.company == company for d in doc.get("item_defaults") or []):
		return

	warehouse = get_default_warehouse_for_company(company)
	if warehouse:
		doc.append("item_defaults", {"company": company, "default_warehouse": warehouse})


def ensure_default_price_list(party_doctype, party_name, display_name):
	"""Give a Customer/Supplier its own dedicated Price List, so "multiple
	sales and purchase prices for the same item" falls out naturally --
	each party's own Price List holds its own rate for a given Item,
	entirely via native Price List + Item Price (Customer/Supplier both
	already have a `default_price_list` Link field in core ERPNext; nothing
	custom needed there). Idempotent: a party that already has one (set
	manually, or by an earlier run of this same function) is left alone.
	Called both from the Customer/Supplier `after_insert` hooks below (so
	every new party gets one automatically) and from
	backfill_party_price_lists in install.py (so this also applies to every
	party that already existed before this feature was added)."""
	existing = frappe.db.get_value(party_doctype, party_name, "default_price_list")
	if existing:
		return existing

	is_selling = party_doctype == "Customer"
	suffix = "Selling" if is_selling else "Buying"
	price_list_name = f"{display_name} - {suffix}"

	if frappe.db.exists("Price List", price_list_name):
		# Name collision with an unrelated Price List (e.g. two parties that
		# happen to share a display name) -- fall back to a name that's
		# guaranteed unique by including the party's own document name.
		price_list_name = f"{display_name} - {suffix} ({party_name})"

	if not frappe.db.exists("Price List", price_list_name):
		currency = frappe.db.get_single_value("Global Defaults", "default_currency")
		frappe.get_doc(
			{
				"doctype": "Price List",
				"price_list_name": price_list_name,
				"currency": currency,
				"buying": 0 if is_selling else 1,
				"selling": 1 if is_selling else 0,
				"enabled": 1,
			}
		).insert(ignore_permissions=True)

	frappe.db.set_value(party_doctype, party_name, "default_price_list", price_list_name)
	return price_list_name


def ensure_customer_for_supplier(supplier_name):
	"""Commission Invoice (see that doctype's own submit logic) bills the
	Supplier for this app's actual revenue -- the commission on an Indent
	they fulfilled, not the trade's own full value (that's between Buyer
	and Supplier directly; Smart Chemicals is never paid it). Core
	ERPNext's Sales Invoice always bills a *Customer*, never a Supplier
	directly, so the Supplier needs a matching Customer record to stand in
	as the actual billing party -- created once, reused every time after
	(via the `represents_supplier` Custom Field, setup_commission_invoice
	in install.py), never duplicated."""
	existing = frappe.db.get_value("Customer", {"represents_supplier": supplier_name}, "name")
	if existing:
		return existing

	supplier = frappe.db.get_value(
		"Supplier", supplier_name, ["supplier_name", "supplier_group"], as_dict=True
	)
	customer_name = supplier.supplier_name or supplier_name
	if frappe.db.exists("Customer", customer_name):
		customer_name = f"{customer_name} (Commission)"

	customer = frappe.get_doc(
		{
			"doctype": "Customer",
			"customer_name": customer_name,
			"customer_type": "Company",
			"customer_group": frappe.db.get_single_value("Selling Settings", "customer_group"),
			"territory": frappe.db.get_single_value("Selling Settings", "territory"),
			"represents_supplier": supplier_name,
		}
	)
	customer.insert(ignore_permissions=True, ignore_mandatory=True)
	return customer.name


# ---------------------------------------------------------------------------
# Quotation, Purchase Order and Indent now always transact in US$, never the
# party's/company's own PKR -- an explicit correction (2026-10-30): "Quotation,
# PO and Indents will be in US$ instead PKR." Indent isn't a real accounting
# doctype (no GL, no party-currency check at all), so forcing its currency is
# trivial (see Indent.validate, indent.py). Quotation and Purchase Order both
# extend AccountsController, whose own validate_currency (erpnext.controllers.
# accounts_controller) throws InvalidCurrency the instant `self.currency`
# disagrees with the party's resolved receivable/payable account currency,
# UNLESS that account's own currency already equals the Company's default
# currency -- confirmed against the live site (bench site1.local): Company
# "Smart Chemicals" has `default_currency` = USD, but its default Debtors/
# Creditors accounts ("1310 - Debtors - SC" / "2110 - Creditors - SC") were
# themselves set up in PKR, which is exactly why every Quotation/PO hit
# InvalidCurrency against a PKR-only Customer/Supplier before this fix.
#
# The sanctioned, documented ERPNext mechanism for a party to transact in a
# currency other than its account default is a `Party Account` override row
# (Customer.accounts / Supplier.accounts, one row per Company -- see
# erpnext.accounts.party.get_party_account) pointing at a dedicated account
# in the wanted currency (ensure_usd_trade_account/setup_usd_trade_accounts,
# install.py create the two shared ones this app uses: "Debtors USD"/
# "Creditors USD"). ensure_usd_party_account below adds that override
# row the first time a given Customer/Supplier is used in this app's USD
# workflow, and leaves it alone once it already matches.
#
# One real, unavoidable limit, confirmed against erpnext.accounts.party.
# get_party_account's own source: once ANY GL Entry already exists for a
# party+Company (any submitted Sales/Purchase Invoice against them, in any
# currency), that party is permanently pinned to the currency of its FIRST
# such entry for that Company -- get_party_account calls
# get_party_gle_account instead of honouring the override the moment
# get_party_gle_currency returns anything at all, and Party Account itself
# refuses a second row per Company (DuplicatePartyAccountError). This isn't
# a bug to route around -- it's ERPNext deliberately protecting accounting
# integrity -- so ensure_usd_party_account below checks for this up front
# and leaves a party with existing non-USD GL history exactly as it is,
# letting Frappe's own validate_currency explain the real constraint if a
# USD Quotation/PO is ever attempted against them specifically. A brand new
# Customer/Supplier (the normal case going forward) has no GL history yet,
# so the override always takes effect cleanly for them.
# ---------------------------------------------------------------------------

TRADE_CURRENCY = "USD"


def ensure_usd_trade_account(party_type, company):
	"""Returns (creating once, idempotently, if missing) the one shared
	USD-denominated Receivable/Payable account this app's Quotation/
	Purchase Order workflow points every Customer/Supplier's Party Account
	override at for `company`. A sibling of the Company's own default
	receivable/payable account -- same parent group, same Company, only
	the name and `account_currency` differ."""
	default_account_fieldname = (
		"default_receivable_account" if party_type == "Customer" else "default_payable_account"
	)
	default_account = frappe.get_cached_value("Company", company, default_account_fieldname)
	if not default_account:
		frappe.throw(
			frappe._("Company {0} has no default {1} account set.").format(
				company, "Receivable" if party_type == "Customer" else "Payable"
			)
		)

	label = "Debtors USD" if party_type == "Customer" else "Creditors USD"
	account_name = frappe.db.get_value(
		"Account", {"company": company, "account_name": label}, "name"
	)
	if account_name:
		return account_name

	parent_account = frappe.get_cached_value("Account", default_account, "parent_account")
	account = frappe.get_doc(
		{
			"doctype": "Account",
			"company": company,
			"account_name": label,
			"parent_account": parent_account,
			"account_currency": TRADE_CURRENCY,
			"account_type": "Receivable" if party_type == "Customer" else "Payable",
			"is_group": 0,
		}
	)
	account.insert(ignore_permissions=True)
	return account.name


def ensure_usd_party_account(party_type, party, company):
	"""Idempotently points `party`'s Party Account override for `company` at
	the shared USD trade account (ensure_usd_trade_account above) -- called
	from Quotation/Purchase Order's own validate (see force_trade_currency_
	quotation/force_trade_currency_purchase_order below) right before their
	own `currency` is forced to USD, so erpnext.controllers.accounts_
	controller.validate_currency never has anything to object to for a
	party with no existing GL history. See the module comment above this
	section for the one case (a party with existing non-USD GL Entries)
	where this deliberately does nothing, by design."""
	if not (party_type and party and company):
		return

	from erpnext.accounts.party import get_party_gle_currency

	existing_gle_currency = get_party_gle_currency(party_type, party, company)
	if existing_gle_currency and existing_gle_currency != TRADE_CURRENCY:
		return

	usd_account = ensure_usd_trade_account(party_type, company)

	party_doc = frappe.get_doc(party_type, party)
	row = next((r for r in party_doc.get("accounts") or [] if r.company == company), None)
	if row:
		if row.account == usd_account:
			return
		row.account = usd_account
	else:
		party_doc.append("accounts", {"company": company, "account": usd_account})

	party_doc.save(ignore_permissions=True)


def force_trade_currency_quotation(doc, method=None):
	"""Quotation.before_validate (hooks.py -- deliberately before_validate,
	not validate: see the comment there on why validate is one step too
	late) -- always US$, regardless of the Customer's own default
	currency. Only meaningful for a Quotation addressed to a Customer
	(quotation_to == "Customer", this app's only real use of Quotation); a
	Lead has no account/GL currency to reconcile against at all, so
	there's nothing to force there."""
	if doc.quotation_to != "Customer" or not doc.party_name:
		return
	ensure_usd_party_account("Customer", doc.party_name, doc.company)
	doc.currency = TRADE_CURRENCY


def force_trade_currency_purchase_order(doc, method=None):
	"""Purchase Order.before_validate (hooks.py) -- always US$, regardless
	of the Supplier's own default currency. See the module comment above
	this section for the full reasoning (identical mechanism to Quotation,
	mirrored for Supplier/payable instead of Customer/receivable), and the
	before_validate-not-validate comment on Quotation's hooks.py entry."""
	if not doc.supplier:
		return
	ensure_usd_party_account("Supplier", doc.supplier, doc.company)
	doc.currency = TRADE_CURRENCY


def create_default_price_list_for_customer(doc, method=None):
	"""Customer.after_insert."""
	ensure_default_price_list("Customer", doc.name, doc.customer_name or doc.name)


def create_default_price_list_for_supplier(doc, method=None):
	"""Supplier.after_insert."""
	ensure_default_price_list("Supplier", doc.name, doc.supplier_name or doc.name)


def _upsert_item_price(item_code, price_list, rate):
	"""Keep at most one current Item Price per (item, price_list) pair --
	update its rate in place rather than inserting a new dated row every
	time, since Item Price's own duplicate check (same item/price
	list/UOM/valid-from/customer/supplier) would otherwise throw on a
	same-day repeat and interrupt whatever submit triggered this."""
	if not item_code or not price_list or rate in (None, 0):
		return

	name = frappe.db.get_value(
		"Item Price", {"item_code": item_code, "price_list": price_list}, "name"
	)
	if name:
		item_price = frappe.get_doc("Item Price", name)
		if item_price.price_list_rate != rate:
			item_price.price_list_rate = rate
			item_price.save(ignore_permissions=True)
	else:
		frappe.get_doc(
			{
				"doctype": "Item Price",
				"item_code": item_code,
				"price_list": price_list,
				"price_list_rate": rate,
			}
		).insert(ignore_permissions=True)


def sync_item_prices_from_quotation(doc, method=None):
	"""Quotation.on_submit: the selling side of automated multi-price
	management -- once a Quotation to a Customer is submitted, push each
	item's quoted rate into that Customer's own dedicated Price List (see
	ensure_default_price_list), so their current selling price is always
	up to date with no manual Item Price entry required."""
	if doc.quotation_to != "Customer" or not doc.party_name:
		return

	customer_name = frappe.db.get_value("Customer", doc.party_name, "customer_name")
	price_list = ensure_default_price_list("Customer", doc.party_name, customer_name or doc.party_name)
	for row in doc.get("items") or []:
		_upsert_item_price(row.item_code, price_list, row.rate)


def sync_item_prices_from_supplier_quotation(doc, method=None):
	"""Supplier Quotation.on_submit: the buying side -- once a supplier's
	reply to an RFQ is submitted, push each item's quoted rate into that
	Supplier's own dedicated Price List, so "last quoted buying price" is
	always current without manual entry."""
	if not doc.supplier:
		return

	supplier_name = frappe.db.get_value("Supplier", doc.supplier, "supplier_name")
	price_list = ensure_default_price_list("Supplier", doc.supplier, supplier_name or doc.supplier)
	for row in doc.get("items") or []:
		_upsert_item_price(row.item_code, price_list, row.rate)


# ---------------------------------------------------------------------------
# Indent: Supplier bank details, and Sales Invoice -> Inquiry traceability.
# ---------------------------------------------------------------------------

# The pipe-delimited "Key: Value | Key: Value" shape smart_app.supplier_import
# writes into Supplier.supplier_details, e.g. "Contact Person: X | Office
# Address: Y | Beneficiary Name: Z | Bank Name: W | Bank Address: V |
# Account No: U | SWIFT Code: T" -- and that manually-entered Suppliers tend
# to follow too, since it's what this app's own Customer Details section
# shows as an example. Keys are matched case-insensitively.
BANK_DETAIL_KEYS = {
	"beneficiary name": "bank_beneficiary_name",
	"bank name": "bank_name",
	"bank address": "bank_address",
	"account no": "bank_account_no",
	"swift code": "swift_code",
}
ADDRESS_KEYS = ("office address", "factory address")


def parse_supplier_details_text(text):
	"""Best-effort parse of Supplier.supplier_details' free text (see
	BANK_DETAIL_KEYS above) into the structured bank_*/seller_address_display
	fields Indent fetches from directly (see setup_supplier_bank_fields in
	install.py). Returns only the keys it actually found -- never guesses,
	never overwrites (see ensure_supplier_bank_details below, which only
	fills a field that's still blank)."""
	result = {}
	if not text:
		return result

	for segment in text.split("|"):
		if ":" not in segment:
			continue
		key, _, value = segment.partition(":")
		key = key.strip().lower()
		value = value.strip()
		if not value:
			continue
		if key in BANK_DETAIL_KEYS:
			result[BANK_DETAIL_KEYS[key]] = value
		elif key in ADDRESS_KEYS and "seller_address_display" not in result:
			result["seller_address_display"] = value

	return result


def ensure_supplier_bank_details(doc, method=None):
	"""Supplier.validate: self-healing fill of the structured bank_*/
	seller_address_display fields from supplier_details' free text,
	whenever one of them is still blank -- covers both the bulk import
	(supplier_import.py, which writes exactly this pipe-delimited shape) and
	anyone typing a new Supplier's details by hand the same way. Only ever
	fills a blank field; a value entered directly (by import backfill or by
	hand) always wins and is never overwritten."""
	parsed = parse_supplier_details_text(doc.get("supplier_details"))
	for fieldname, value in parsed.items():
		if not doc.get(fieldname):
			doc.set(fieldname, value)


def set_inquiry_from_quotation(doc, method=None):
	"""Sales Order.validate: best-effort carry-over of the `inquiry` Custom
	Field (see setup_sales_pipeline_integration in install.py) from
	whichever Quotation this Sales Order was created from. Sales Order is
	deliberately built from Quotation, not Inquiry directly -- core
	ERPNext already provides that completely natively, both directions
	(Quotation's own "Create > Sales Order" button, and the reverse "Get
	Items From > Quotation" on a blank Sales Order) -- but neither knows
	about a Custom Field added after the fact, so `inquiry` never carries
	over on its own. The native mapper does set `prevdoc_docname` on each
	Sales Order Item to the source Quotation's name regardless (see
	erpnext.selling.doctype.quotation.quotation._make_sales_order's
	field_map), which is enough to look `inquiry` up from there."""
	if doc.get("inquiry"):
		return

	quotation = next(
		(d.prevdoc_docname for d in doc.get("items") or [] if d.get("prevdoc_docname")), None
	)
	if quotation:
		doc.inquiry = frappe.db.get_value("Quotation", quotation, "inquiry")


def set_inquiry_from_sales_order(doc, method=None):
	"""Sales Invoice.validate: best-effort carry-over of the `inquiry`
	Custom Field (see setup_sales_pipeline_integration in install.py) from
	whichever Sales Order this Sales Invoice's items were raised against --
	core ERPNext's own Sales Order -> Sales Invoice mapper
	(erpnext.selling.doctype.sales_order.sales_order.make_sales_invoice) has
	a fixed field_map we can't edit and doesn't know about a Custom Field we
	added after the fact, so it never carries `inquiry` over on its own.
	Needed so Indent (built from a submitted Sales Invoice) can still trace
	all the way back to the originating Inquiry, the same way Request for
	Quotation's own `inquiry` field does for the buying side."""
	if doc.get("inquiry"):
		return

	sales_order = next((d.sales_order for d in doc.get("items") or [] if d.get("sales_order")), None)
	if sales_order:
		doc.inquiry = frappe.db.get_value("Sales Order", sales_order, "inquiry")


def _close_commission_invoices_for_sales_invoice(sales_invoice_name):
	"""Shared by both close_indents_on_full_payment (Payment Entry.on_submit
	-- see its own docstring for why that's the trigger that actually
	fires) and close_indents_on_sales_invoice_update (Sales Invoice.
	on_update -- kept as a defensive fallback for any other path that
	might fully settle a Sales Invoice via a genuine document save, e.g. a
	manual outstanding_amount correction). Re-reads outstanding_amount
	fresh from the database rather than trusting a passed-in doc, since
	the two callers hand this two different kinds of document."""
	outstanding = frappe.db.get_value("Sales Invoice", sales_invoice_name, "outstanding_amount")
	if outstanding is None or flt(outstanding) != 0:
		return

	for ci in frappe.get_all(
		"Commission Invoice",
		filters={"sales_invoice": sales_invoice_name, "docstatus": 1, "commission_status": ["!=", "Received"]},
		fields=["name", "indent"],
	):
		frappe.db.set_value("Commission Invoice", ci.name, "commission_status", "Received")
		if ci.indent:
			frappe.db.set_value(
				"Indent",
				ci.indent,
				"indent_status",
				"Closed",
				update_modified=False,
			)


def close_indents_on_full_payment(doc, method=None):
	"""Payment Entry.on_submit -- the one place this actually needs to be
	hooked, confirmed live. An Indent's `indent_status` is entirely
	automatic (see Indent.on_submit in indent.py) -- the only thing that
	ever moves it on to "Closed" is its own Commission Invoice's Sales
	Invoice (the commission amount -- this app's actual revenue, never
	the trade's own full value, see Commission Invoice) being paid in
	full.

	This was originally hooked on Sales Invoice's own `on_update`, on the
	assumption that a Payment Entry reconciling against a Sales Invoice
	re-saves it, re-firing that hook. Confirmed live that this is wrong:
	ERPNext's own payment reconciliation
	(PaymentEntry.on_submit -> update_outstanding_amounts/make_gl_entries)
	updates a referenced Sales Invoice's `outstanding_amount`/`status`
	via a direct, surgical database write, not a full `Document.save()`
	of the Sales Invoice -- so a doc_events hook registered on Sales
	Invoice's own `on_update` never actually fires for the one real path
	a Commission Invoice ever gets paid through ("Create > Payment" in
	commission_invoice.js, i.e. exactly this). No manual "mark as" button
	for this path -- keeps the lifecycle tied to real payment status; a
	Commercial Officer/Manager can still write off a stalled balance and
	close both manually (Commission Invoice.write_off_and_close) for the
	"unlikely to ever be received" case."""
	if not frappe.db.exists("DocType", "Commission Invoice"):
		return
	if doc.docstatus != 1:
		return

	sales_invoice_names = {
		ref.reference_name
		for ref in doc.get("references") or []
		if ref.reference_doctype == "Sales Invoice"
	}
	for si_name in sales_invoice_names:
		_close_commission_invoices_for_sales_invoice(si_name)


def close_indents_on_sales_invoice_update(doc, method=None):
	"""Sales Invoice.on_update -- defensive fallback for any path other
	than a Payment Entry (see close_indents_on_full_payment, the trigger
	that actually matters for the normal "Create > Payment" flow) that
	might still fully settle a Sales Invoice via a genuine document save
	-- e.g. a manual correction from Desk. Harmless no-op the rest of the
	time."""
	if not frappe.db.exists("DocType", "Commission Invoice"):
		return
	if doc.docstatus != 1:
		return
	_close_commission_invoices_for_sales_invoice(doc.name)


def send_commission_reminder_email(commission_invoice):
	"""Emails the Supplier's default contact about an outstanding
	commission -- used both by the manual "Send Reminder" button
	(commission_invoice.py, on demand) and send_overdue_commission_reminders
	below (the daily scheduled sweep). Returns False rather than throwing
	when there's simply no contact/email on file, since the scheduled sweep
	calls this in a loop and one missing contact shouldn't stop the rest."""
	from frappe.contacts.doctype.contact.contact import get_default_contact

	if not commission_invoice.supplier:
		return False

	contact_name = get_default_contact("Supplier", commission_invoice.supplier)
	email = frappe.db.get_value("Contact", contact_name, "email_id") if contact_name else None
	if not email:
		return False

	frappe.sendmail(
		recipients=[email],
		subject=frappe._("Commission payment reminder — {0}").format(commission_invoice.name),
		message=frappe.render_template(
			"""
			<p>Dear {{ supplier_name }},</p>
			<p>This is a reminder that a commission of {{ currency }} {{ "%.2f"|format(outstanding) }}
			is outstanding against Indent {{ indent }}{% if due_date %} (due {{ due_date }}){% endif %}.</p>
			<p>Please arrange payment at your earliest convenience.</p>
			""",
			{
				"supplier_name": commission_invoice.supplier_name,
				"currency": commission_invoice.currency,
				"outstanding": flt(commission_invoice.outstanding_amount),
				"indent": commission_invoice.indent,
				"due_date": frappe.utils.formatdate(commission_invoice.due_date)
				if commission_invoice.due_date
				else None,
			},
		),
		reference_doctype="Commission Invoice",
		reference_name=commission_invoice.name,
	)
	return True


def send_overdue_commission_reminders():
	"""Scheduled daily (see hooks.py scheduler_events) -- emails a reminder
	for every submitted, not-yet-Received/Written-Off Commission Invoice
	whose due date has passed and still has an outstanding balance. The
	manual "Send Reminder" button (commission_invoice.py) uses the same
	underlying email for an on-demand nudge."""
	if not frappe.db.exists("DocType", "Commission Invoice"):
		return

	overdue = frappe.get_all(
		"Commission Invoice",
		filters={
			"docstatus": 1,
			"commission_status": ["not in", ["Received", "Written Off"]],
			"due_date": ["<", frappe.utils.today()],
		},
		pluck="name",
	)
	for name in overdue:
		doc = frappe.get_doc("Commission Invoice", name)
		if flt(doc.outstanding_amount) > 0:
			send_commission_reminder_email(doc)


# ---------------------------------------------------------------------------
# Supplier Quotation trading fields -- Customer, HS Code, Manufacturer (BRD
# "Inquiry to Supplier Quotation Enhancements", Dec 12 2026, Hamza Hamdani).
# See setup_supplier_quotation_trading_fields (install.py) for the Custom
# Fields/property setters/client script this backs.
# ---------------------------------------------------------------------------


def _matching_manufacturer_names(item_code, customer):
	"""Every Manufacturer on file for this (Item, Customer) pair, per the
	Customer Item Manufacturer master (FR-15/FR-18 to FR-22) -- shared by
	the Link-field query (get_manufacturers_for_item_customer) and the
	single-match auto-fill (get_supplier_quotation_row_defaults,
	validate_supplier_quotation_trading_fields)."""
	if not (item_code and customer):
		return []
	return frappe.get_all(
		"Customer Item Manufacturer",
		filters={"item": item_code, "customer": customer},
		pluck="manufacturer",
		order_by="manufacturer",
	)


@frappe.whitelist()
def get_manufacturers_for_item_customer(doctype, txt, searchfield, start, page_len, filters):
	"""Link-field query for Supplier Quotation Item's own (core ERPNext)
	`manufacturer` field (FR-14/FR-15) -- reused as-is rather than adding a
	second, parallel Manufacturer field (see Customer Item Manufacturer's
	own field description for why). Registered via
	SUPPLIER_QUOTATION_CLIENT_SCRIPT_JS's frm.set_query, scoped to that
	row's own item_code and the parent document's customer -- an
	Item/Customer pair with no Customer Item Manufacturer records on file
	yet correctly shows an empty list; that gap is what that master data
	is for, not a bug here."""
	import json

	if isinstance(filters, str):
		filters = json.loads(filters)
	filters = filters or {}

	names = _matching_manufacturer_names(filters.get("item_code"), filters.get("customer"))
	if not names:
		return []

	return frappe.db.sql(
		"""
		select name, full_name
		from `tabManufacturer`
		where name in %(names)s
			and (name like %(txt)s or full_name like %(txt)s)
		order by name
		limit %(page_len)s offset %(start)s
		""",
		{"names": names, "txt": f"%{txt}%", "start": start, "page_len": page_len},
	)


@frappe.whitelist()
def get_supplier_quotation_row_defaults(item_code, customer=None):
	"""Called from SUPPLIER_QUOTATION_CLIENT_SCRIPT_JS whenever a Supplier
	Quotation Item row's item_code changes -- best-effort HS Code (FR-12,
	same `_best_effort_hs_code` helper Indent/Supplier Comparative
	Statement already use) plus the Manufacturer, auto-filled only when
	exactly one match exists for this (Item, Customer) pair (FR-16); two or
	more matches are left for the user to pick via the Link field's own
	query instead of guessing which one is meant."""
	from smart_app.smart_app.doctype.indent.indent import _best_effort_hs_code

	names = _matching_manufacturer_names(item_code, customer)
	return {
		"hs_code": _best_effort_hs_code(item_code),
		"manufacturer": names[0] if len(names) == 1 else None,
	}


def validate_supplier_quotation_trading_fields(doc, method=None):
	"""Supplier Quotation.validate (hooks.py). Enforces FR-08 (Customer
	mandatory), FR-11 (HS Code mandatory, named row+item in the message per
	FR-13) and FR-17 (Manufacturer mandatory) as real, un-skippable checks
	-- the Custom Field/property-setter `reqd` flags (setup_supplier_
	quotation_trading_fields, install.py) are a defensive backstop only,
	since a plain `reqd` failure on a child table doesn't name the specific
	row/item the way FR-13 asks for.

	Fetching `customer` here (not just via the generic doc-mapper +
	fetch_from on Make-from-RFQ, which already covers the normal path --
	see _build_rfq_from_inquiry's own docstring, inquiry.py) is the
	defensive fallback for whenever that doesn't happen to fire -- a
	Supplier Quotation created some other way than the standard "Make"
	button, for instance."""
	if not doc.customer:
		rfq_name = next((row.request_for_quotation for row in doc.items if row.request_for_quotation), None)
		if rfq_name:
			doc.customer = frappe.db.get_value("Request for Quotation", rfq_name, "customer")

	if not doc.customer:
		frappe.throw(
			frappe._(
				"Customer could not be determined. Create this Supplier Quotation from a Request "
				"for Quotation that traces back to an Inquiry with a Customer."
			)
		)

	from smart_app.smart_app.doctype.indent.indent import _best_effort_hs_code

	for idx, row in enumerate(doc.items, start=1):
		if not row.item_code:
			continue

		if not row.hs_code:
			row.hs_code = _best_effort_hs_code(row.item_code)
		if not row.hs_code:
			frappe.throw(
				frappe._("Row #{0}: HS Code is required for item {1}.").format(idx, row.item_code)
			)

		if not row.manufacturer:
			matches = _matching_manufacturer_names(row.item_code, doc.customer)
			if len(matches) == 1:
				row.manufacturer = matches[0]
		if not row.manufacturer:
			frappe.throw(
				frappe._("Row #{0}: Manufacturer is required for item {1}.").format(idx, row.item_code)
			)
