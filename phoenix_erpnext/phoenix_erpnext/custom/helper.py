import frappe
from frappe import _
import json

def handle_preshipment_batch_creation(doc):
    """Create Stock Entry for Preshipment Batch Creation per DN item"""
    for item in doc.items:
        batch = item.get("custom_preshipment_batch_no")
        if not batch:
            frappe.throw(f"Preshipment Batch not specified for item {item.item_code}")

        # 🧹 Clear any auto-selected batch if different
        if item.batch_no and item.batch_no != batch:
            item.db_set("batch_no", "")

        se = frappe.get_doc({
            "doctype": "Stock Entry",
            "stock_entry_type": "Preshipment Batch Creation",
            "company": doc.company,
            "items": [{
                "item_code": item.item_code,
                "t_warehouse": item.warehouse,
                "qty": item.qty,
                "uom": item.uom,
                "batch_no": batch,
            }]
        })

        se.insert()
        se.submit()
        se.add_tag("System Generated")

        # ✅ Set this batch into DN item for users to generate
        item.db_set("batch_no", batch)


def handle_preshipment_batch_deletion(doc):
    """Delete previously created Preshipment Batch (discard logic)"""
    for item in doc.items:
        batch = item.get("custom_preshipment_batch_no")
        if not batch:
            continue  # Nothing to delete
        item.db_set("batch_no", None)    
        se = frappe.get_doc({
            "doctype": "Stock Entry",
            "stock_entry_type": "Preshipment Batch Deletion",
            "company": doc.company,
            "items": [{
                "item_code": item.item_code,
                "s_warehouse": item.warehouse,
                "qty": item.qty,
                "uom": item.uom,
                "batch_no": batch,
                "is_scrap_item": 1,
            }]
        })

        se.insert()
        se.submit()
        se.add_tag("System Generated")


