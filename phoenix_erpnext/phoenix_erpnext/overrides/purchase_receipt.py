from erpnext.stock.doctype.purchase_receipt.purchase_receipt import PurchaseReceipt
from phoenix_erpnext.phoenix_erpnext.utils.control_number import upsert_control_number
import frappe


class CustomPurchaseReceipt(PurchaseReceipt):
    def before_save(self):
        for item in self.items:
            try:
                item.custom_control_number = upsert_control_number(
                    item, self, item.get("custom_control_number")
                )
            except Exception as e:
                frappe.log_error(f"Control Number Error for {item.item_code}", str(e))
    
    #to save ARN to the control number doing on_submit
    def on_submit(self):
        super().on_submit()
        for item in self.items:
            control_number_name = item.custom_control_number or None
            upsert_control_number(item, self, control_number_name)
