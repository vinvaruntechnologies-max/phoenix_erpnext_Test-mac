import frappe
from frappe import _
import json
from frappe.utils import flt


def handle_preshipment_batch_creation(doc):
    """Create Stock Entry for Preshipment Batch Creation per DN item"""
    for item in doc.items:
        batch = item.get("custom_preshipment_batch_no")
        if not batch:
            frappe.throw(f"Preshipment Batch not specified for item {item.item_code}")

        # 🧹 Clear any auto-selected batch if different
        if item.batch_no and item.batch_no != batch:
            item.db_set("batch_no", "")

        se = frappe.get_doc(
            {
                "doctype": "Stock Entry",
                "stock_entry_type": "Preshipment Batch Creation",
                "company": doc.company,
                "items": [
                    {
                        "item_code": item.item_code,
                        "t_warehouse": item.warehouse,
                        "qty": item.qty,
                        "uom": item.uom,
                        "batch_no": batch,
                    }
                ],
            }
        )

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
        se = frappe.get_doc(
            {
                "doctype": "Stock Entry",
                "stock_entry_type": "Preshipment Batch Deletion",
                "company": doc.company,
                "items": [
                    {
                        "item_code": item.item_code,
                        "s_warehouse": item.warehouse,
                        "qty": item.qty,
                        "uom": item.uom,
                        "batch_no": batch,
                        "is_scrap_item": 1,
                    }
                ],
            }
        )

        se.insert()
        se.submit()
        se.add_tag("System Generated")


@frappe.whitelist()
def load_exploded_se_items(doc):
    """
    Populates the `custom_exploded_items` child table in Stock Entry
    based on Control Number allocations using FIFO on reference_document_date & then on arn_date,
    where CN's reference_document_status is 'Submitted' and ARN is accepted if exists.
    Ignores shortfalls (partial allocation only).
    """
    if isinstance(doc, str):
        doc = frappe.parse_json(doc)
    if isinstance(doc, dict):
        doc = frappe.get_doc(doc)

    doc.custom_exploded_items = []  # Clear previous data if any

    for item in doc.items:
        remaining_qty = flt(item.qty)
        if remaining_qty <= 0:
            continue

        filters = {
            "item_code": item.item_code,
            "reference_document_status": "Submitted",
            "arn_number": ["not in", ["", None]],
            "arn_date": ["not in", ["", None]],
            "arn_status": "Accepted",
            "item_quantity": [">", 0],
        }

        if item.batch_no:
            filters["batch"] = item.batch_no

        # Fetch eligible CNs FIFO by reference_document_date & then on arn_date
        cn_records = frappe.get_all(
            "Control Number",
            filters=filters,
            fields=[
                "name",
                "item_name",
                "item_quantity",
                "item_uom",
                "batch",
                "assay",
                "lod",
                "arn_number",
                "retest_date",
                "arn_date",
                "reference_document_date",
            ],
            order_by="reference_document_date asc, arn_date asc",
        )

        for cn in cn_records:
            available_qty = flt(cn.item_quantity)
            if available_qty <= 0 or remaining_qty <= 0:
                continue

            allocated_qty = min(remaining_qty, available_qty)

            doc.append(
                "custom_exploded_items",
                {
                    "item_code": item.item_code,
                    "item_name": cn.item_name,
                    "available_qty": flt(cn.item_quantity),
                    "issued_qty": allocated_qty,
                    "uom": cn.item_uom,
                    "batch": cn.batch,
                    "assay": cn.assay,
                    "lod": cn.lod,
                    "arn": cn.arn_number,
                    "retest_date": cn.retest_date,
                    "control_number": cn.name,
                    "total_required_qty": flt(item.qty),
                },
            )

            remaining_qty -= allocated_qty

        # If CN qty is insufficient, silently skip the remaining quantity
    return doc
