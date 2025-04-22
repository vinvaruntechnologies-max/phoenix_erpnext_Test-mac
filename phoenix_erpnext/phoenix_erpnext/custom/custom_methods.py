from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
import frappe
from erpnext.controllers.accounts_controller import get_taxes_and_charges


def purchase_order_set_taxes_and_totals(doc, events):
    try:
        # Prevent infinite recursion
        if getattr(doc, "flags", None) and getattr(doc.flags, "ignore_validate", False):
            return

        taxes_and_charges = get_taxes_and_charges(
            master_doctype="Purchase Taxes and Charges Template",
            master_name=doc.taxes_and_charges,
        )

        if taxes_and_charges:
            for row in taxes_and_charges:
                doc.append("taxes", row)

            # Calculate taxes after adding them
            calculate_taxes_and_totals(doc)
            # Set a flag to avoid infinite loop
            doc.flags.ignore_validate = True
            if not frappe.db.exists("Purchase Order", doc.name):
                frappe.db.commit()
    except Exception as e:
        # Log the error to ERPNext's Error Log
        error_message = f"PO {doc.name} failed: {str(e)}"
        frappe.log_error(error_message, "Purchase Order Processing Error")

#TODO:
# Select the inspection type whether Incoming (Purchase), Outgoing (Sales), or In Process (Manufacturing).
# Select the Reference Document Type whether Purchase Receipt, Purchase Invoice, Delivery Note, Sales Invoice, Stock Entry, or Job Card.
# handle above cases for custom abbrev
def set_qi_naming_series(doc, method=None):
    # Fetch company and custom_abbrev in a single DB call
    if doc.reference_name and not doc.company:
        reference_doc = frappe.db.get_value(doc.reference_type, doc.reference_name, ["company", "custom_abbrev"], as_dict=True)
        if reference_doc:
            doc.company = reference_doc.get("company")
            doc.custom_abbrev = reference_doc.get("custom_abbrev")

    # Fetch abbreviation from company only if custom_abbrev is not already set
    if doc.company and not doc.custom_abbrev:
        doc.custom_abbrev = frappe.db.get_value("Company", doc.company, "abbr")

    # Ensure naming series is set correctly before generating the name
    if doc.custom_abbrev:
        doc.naming_series = f".{doc.custom_abbrev}.ARN.MM.YY."