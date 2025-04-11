from erpnext.stock.doctype.purchase_receipt.purchase_receipt import PurchaseReceipt
from phoenix_erpnext.phoenix_erpnext.utils.control_number import upsert_control_number
import frappe

ALLOWED_ITEM_GROUPS = {"RM", "PM", "Active"}

class CustomPurchaseReceipt(PurchaseReceipt):
    def before_save(self):
        # Set QC flag based on return status and item requirements
        if self.is_return:
            self.custom_requires_quality_inspection = 0
        else:
            self.custom_requires_quality_inspection = any(
                frappe.db.get_value(
                    "Item", item.item_code, "inspection_required_before_purchase"
                )
                for item in self.items
            )

        for item in self.items:
            item_group = frappe.db.get_value("Item", item.item_code, "item_group")
            if item_group in ALLOWED_ITEM_GROUPS:
                try:
                    item.custom_control_number = upsert_control_number(
                        item, self, item.get("custom_control_number")
                    )
                except Exception as e:
                    frappe.log_error(
                        f"Control Number Error for {item.item_code}", str(e)
                    )

    # to save ARN to the control number doing on_submit
    # * Note: From QI server script "Update Assay, LOD, retest date in CN" to update assay and lod to control number
    def on_submit(self):
        super().on_submit()
        for item in self.items:
            item_group = frappe.db.get_value("Item", item.item_code, "item_group")
            if item_group in ALLOWED_ITEM_GROUPS:
                try:
                    control_number_name = item.custom_control_number or None
                    upsert_control_number(item, self, control_number_name)
                except Exception as e:
                    frappe.log_error(
                        f"Control Number Error for {item.item_code}", str(e)
                    )
