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
