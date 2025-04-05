from erpnext.stock.doctype.purchase_receipt.purchase_receipt import PurchaseReceipt
from phoenix_erpnext.phoenix_erpnext.utils.control_number import upsert_control_number
import frappe
import traceback

class CustomPurchaseReceipt(PurchaseReceipt):
    def before_save(self):
        print("overrided=====")
        # Call default logic first to avoid breaking core ERPNext behavior
        #super().before_save()

        for item in self.items:
            try:
                item.custom_control_number = upsert_control_number(item, self, item.get("custom_control_number"))
                print("control number====", item.custom_control_number)
            except Exception as e:
                frappe.log_error(f"Control Number Error for {item.item_code}", str(e))
