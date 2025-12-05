import frappe
from frappe import _
import json
from phoenix_erpnext.phoenix_erpnext.custom.helper import (
    load_exploded_se_items,
    update_exploded_items_in_work_order,
    load_issued_items_from_work_order,
)
from phoenix_erpnext.phoenix_erpnext.utils.control_number import (
    update_control_number_from_exploded_items,
)
from phoenix_erpnext.phoenix_erpnext.utils.utils import (
    get_env_prefix,
    send_notification,
)


def before_insert(doc, method=None):
    if doc.amended_from:
        doc.custom_notified_statuses = json.dumps(
            [
                "Pending Quality Review",
                "Pending QA Review",
                # "Pending Stores Review",     #* Removed the pending stores review from stock entry as its not needed anymore
                "Approved",
            ]
        )

    if doc.stock_entry_type in ["Manufacture","Repack"]:
        doc.inspection_required = 1


def on_update(doc, method=None):
    if doc.stock_entry_type == "Manufacture":
        # Load notified statuses from custom field
        notified_statuses = []
        if doc.custom_notified_statuses:
            try:
                notified_statuses = json.loads(doc.custom_notified_statuses)
            except Exception:
                pass  # Ignore malformed JSON

        current_status = doc.workflow_state
        if current_status not in notified_statuses:
            return  # Status already notified

        if not doc.custom_cost_center:
            frappe.throw(
                "Cost Center is mandatory to send notifications in stock entry. Please set the Cost Center before proceeding, else contact support"
            )
        # Get Sales Order from Work Order (if available)
        sales_order = None
        if doc.work_order:
            sales_order = frappe.db.get_value(
                "Work Order", doc.work_order, "sales_order"
            )
            sales_order_link = (
                frappe.utils.get_url_to_form("Sales Order", sales_order)
                if sales_order
                else None
            )
            stock_entry_link = frappe.utils.get_url_to_form("Stock Entry", doc.name)
            cost_center = doc.custom_cost_center

        fg_item_code = None
        fg_item_name = None
        fg_warehouse = None
        for item in doc.items:
            if item.is_finished_item == 1:
                fg_item_code = item.item_code
                fg_item_name = item.item_name
                fg_warehouse = item.t_warehouse

        if not fg_item_code:
            frappe.throw(
                "Finished Item not found in Stock Entry, recheck the items table as per correct format else contact support"
            )

        if not fg_warehouse:
            frappe.throw(
                "FG / SFG warehouse not found in Stock Entry, recheck the items table as per correct format else contact support"
            )

        # warehouse_type check for billing notif.
        warehouse_type = frappe.db.get_value(
            "Warehouse", fg_warehouse, "warehouse_type"
        )

        qa_role_map = {
            "Puducherry - PBPL": "QA Approver Puducherry - PBPL",
            "Assam - PBPL": "QA Approver Assam - PBPL",
            "Assam - PL": "QA Approver Assam - PL",
        }

        qc_role_map = {
            "Puducherry - PBPL": "QC Approver Puducherry - PBPL",
            "Assam - PBPL": "QC Approver Assam - PBPL",
            "Assam - PL": "QC Approver Assam - PL",
        }

        stores_role_map = {
            "Puducherry - PBPL": "Stores Approver Puducherry - PBPL",
            "Assam - PBPL": "Stores Approver Assam - PBPL",
            "Assam - PL": "Stores Approver Assam - PL",
        }

        if doc.workflow_state == "Pending Quality Review":
            qc_role = qc_role_map.get(cost_center)
            # Notify QC
            if qc_role:
                qc_subject = f"{get_env_prefix()} QC [Action]: QC Tests needed for Manufacture Stock Entry {doc.name}"
                qc_message = (
                    f"Hello QC Team,<br>"
                    f"Please raise Quality Inspection and generate FP COA for stock entry type Manufacture.<br>"
                    f"<b>Stock Entry:</b> <a href='{stock_entry_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.workflow_state}<br>"
                    f"<b>Item:</b> {fg_item_code}: {fg_item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Sales Order URL:</b> <a href='{sales_order_link}' target='_blank'>{sales_order}</a><br>"
                )
                send_notification(doc, qc_role, qc_subject, qc_message)

        if doc.workflow_state == "Pending QA Review":
            qa_role = qa_role_map.get(cost_center)
            # Notify QA Users
            if qa_role:
                qa_subject = f"{get_env_prefix()} QA [Action]: Stock Entry Type Manufacture {doc.name}, Please approve this request after reviewing."
                qa_message = (
                    f"Hello QA Team,<br>"
                    f"Please verify if FP or SFP COA is generated by QC team & other details and move this request to issue / move the batch to FG / SFG stores.<br>"
                    f"<b>Stock Entry:</b> <a href='{stock_entry_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.workflow_state}<br>"
                    f"<b>Item:</b> {fg_item_code}: {fg_item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Warehouse:</b> {fg_warehouse}<br>"
                    f"<b>Sales Order URL:</b> <a href='{sales_order_link}' target='_blank'>{sales_order}</a><br>"
                )
                send_notification(doc, qa_role, qa_subject, qa_message)

        if doc.workflow_state == "Approved" and warehouse_type == "Billing":
            stores_role = stores_role_map.get(cost_center)
            # Notify Stores Users on submission
            if stores_role:
                stores_subject = f"{get_env_prefix()} Stores [Action]: Stock Entry Type Manufacture {doc.name}, Finished Product transferred to FG warehouse & proceed for billing"
                stores_message = (
                    f"Hello Stores Team,<br>"
                    f"The Batch is ready for billing with qty mentioned in the Manufacture type stock entry, Please proceed with logistics & billing.<br>"
                    f"<b>Stock Entry:</b> <a href='{stock_entry_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.workflow_state}<br>"
                    f"<b>Item:</b> {fg_item_code}: {fg_item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>FG Warehouse:</b> {fg_warehouse}<br>"
                    f"<b>Sales Order URL:</b> <a href='{sales_order_link}' target='_blank'>{sales_order}</a><br>"
                )
                send_notification(doc, stores_role, stores_subject, stores_message)

    elif doc.stock_entry_type == "Repack":
        # Load notified statuses from custom field
        notified_statuses = []
        if doc.custom_notified_statuses:
            try:
                notified_statuses = json.loads(doc.custom_notified_statuses)
            except Exception:
                pass  # Ignore malformed JSON

        current_status = doc.workflow_state
        if current_status not in notified_statuses:
            return  # Status already notified

        if not doc.custom_cost_center:
            frappe.throw(
                "Cost Center is mandatory to send notifications in stock entry. Please set the Cost Center before proceeding, else contact support"
            )

        stock_entry_link = frappe.utils.get_url_to_form("Stock Entry", doc.name)
        cost_center = doc.custom_cost_center

        fg_item_code = None
        fg_item_name = None
        for item in doc.items:
            if item.is_finished_item == 1:
                fg_item_code = item.item_code
                fg_item_name = item.item_name

        if not fg_item_code:
            frappe.throw(
                "recheck the items table as per correct format else contact support"
            )

        qa_role_map = {
            "Puducherry - PBPL": "QA Approver Puducherry - PBPL",
            "Assam - PBPL": "QA Approver Assam - PBPL",
            "Assam - PL": "QA Approver Assam - PL",
        }

        qc_role_map = {
            "Puducherry - PBPL": "QC Approver Puducherry - PBPL",
            "Assam - PBPL": "QC Approver Assam - PBPL",
            "Assam - PL": "QC Approver Assam - PL",
        }

        if doc.workflow_state == "Pending Quality Review":
            qc_role = qc_role_map.get(cost_center)
            # Notify QC
            if qc_role:
                qc_subject = f"{get_env_prefix()} QC [Action]: QC Tests needed for Repack Stock Entry {doc.name}"
                qc_message = (
                    f"Hello QC Team,<br>"
                    f"Please raise Quality Inspection for stock entry type Repack.<br>"
                    f"<b>Stock Entry:</b> <a href='{stock_entry_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.workflow_state}<br>"
                    f"<b>Item:</b> {fg_item_code}: {fg_item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                )
                send_notification(doc, qc_role, qc_subject, qc_message)

        if doc.workflow_state == "Pending QA Review":
            qa_role = qa_role_map.get(cost_center)
            # Notify QA Users
            if qa_role:
                qa_subject = f"{get_env_prefix()} QA [Action]: Stock Entry Type Repack {doc.name}, Please approve this request after reviewing."
                qa_message = (
                    f"Hello QA Team,<br>"
                    f"Please verify and approve this repack stock entry<br>"
                    f"<b>Stock Entry:</b> <a href='{stock_entry_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.workflow_state}<br>"
                    f"<b>Item:</b> {fg_item_code}: {fg_item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                )
                send_notification(doc, qa_role, qa_subject, qa_message)

    # After sending notifications
    if current_status in notified_statuses:
        notified_statuses.remove(current_status)
        doc.db_set(
            "custom_notified_statuses",
            json.dumps(notified_statuses),
            update_modified=False,
        )


# call the method which will load the exploded items table in stock entry based on the batch and qty
def before_validate(doc, method=None):
    # Run only for Repack

    def checked_label(flag):
        # Convert 0/1 or False/True to user-friendly label
        return _("Checked") if flag else _("Unchecked")

    # Run only for Repack
    if doc.purpose == "Repack":
        items = doc.items or []

        # 1. Only 2 rows allowed
        if len(items) != 2:
            frappe.throw(
                _(
                    "Exactly 2 rows must be present in the Items table for Repack entries."
                )
            )

        row1, row2 = items[0], items[1]

        # 2. s_warehouse only in row 1, t_warehouse only in row 2, both same

        # Row 1 checks
        if not row1.s_warehouse:
            frappe.throw(_("Row 1 must have a Source Warehouse."))

        if row1.t_warehouse:
            frappe.throw(
                _(
                    "Row 1 should not have a Target Warehouse."
                    "Please clear the Target Warehouse in Row 1."
                )
            )

        # Row 2 checks
        if not row2.t_warehouse:
            frappe.throw(_("Row 2 must have a Target Warehouse."))

        if row2.s_warehouse:
            frappe.throw(
                _(
                    "Row 2 should not have a Source Warehouse."
                    "Please clear the Source Warehouse in Row 2."
                )
            )

        # Warehouses must match
        if row1.s_warehouse != row2.t_warehouse:
            frappe.throw(
                _(
                    "Source Warehouse in Row 1 and Target Warehouse in Row 2 must be the same.<br><br>"
                    "Row 1 - Source Warehouse: {0}<br>"
                    "Row 2 - Target Warehouse: {1}"
                ).format(row1.s_warehouse, row2.t_warehouse)
            )

        # 3. qty and UOM should be same in both rows

        if row1.uom != row2.uom:
            frappe.throw(
                _(
                    "UOM must be the same in both rows.<br><br>"
                    "Row 1 - Item {0}: UOM {1}<br>"
                    "Row 2 - Item {2}: UOM {3}"
                ).format(row1.item_code, row1.uom, row2.item_code, row2.uom)
            )

        if row1.qty != row2.qty:
            frappe.throw(
                _(
                    "Quantity must be the same in both rows.<br><br>"
                    "Row 1 - Item {0}: Qty {1}<br>"
                    "Row 2 - Item {2}: Qty {3}"
                ).format(row1.item_code, row1.qty, row2.item_code, row2.qty)
            )

        # 4. Default UOM, has_batch_no, has_expiry_date, and quality inspection settings must match

        item_codes = [row1.item_code, row2.item_code]
        item_map = {
            d.name: d
            for d in frappe.get_all(
                "Item",
                filters={"name": ["in", item_codes]},
                fields=[
                    "name",
                    "stock_uom",
                    "has_batch_no",
                    "has_expiry_date",
                    "inspection_required_before_purchase",  # QI before purchase
                    "item_group",
                    "gst_hsn_code",
                ],
                as_list=False,
            )
        }

        item1 = item_map.get(row1.item_code)
        item2 = item_map.get(row2.item_code)

        if not item1 or not item2:
            frappe.throw(_("Both items must exist in the Item master."))

        # Default UOM
        if item1.stock_uom != item2.stock_uom:
            frappe.throw(
                _(
                    "Default UOM (Stock UOM) must be the same for both items.<br><br>"
                    "{0}: {1}<br>"
                    "{2}: {3}"
                ).format(
                    item1.name,
                    item1.stock_uom,
                    item2.name,
                    item2.stock_uom,
                )
            )

        # Item Group
        if item1.item_group != item2.item_group:
            frappe.throw(
                _(
                    "Item Group must be the same for both items.<br><br>"
                    "{0}: {1}<br>"
                    "{2}: {3}"
                ).format(
                    item1.name,
                    item1.item_group,
                    item2.name,
                    item2.item_group,
                )
            )

        # HSN/SAC – if not set, show 'Not Set'
        hsn1 = item1.gst_hsn_code or _("Not Set")
        hsn2 = item2.gst_hsn_code or _("Not Set")

        if hsn1 != hsn2:
            frappe.throw(
                _(
                    "HSN/SAC Code must be the same for both items.<br><br>"
                    "{0}: {1}<br>"
                    "{2}: {3}"
                ).format(
                    item1.name,
                    hsn1,
                    item2.name,
                    hsn2,
                )
            )

        # Has Batch
        batch1 = checked_label(item1.has_batch_no)
        batch2 = checked_label(item2.has_batch_no)

        if item1.has_batch_no != item2.has_batch_no:
            frappe.throw(
                _(
                    "Has Batch setting must be the same for both items.<br><br>"
                    "{0}: {1}<br>"
                    "{2}: {3}"
                ).format(
                    item1.name,
                    batch1,
                    item2.name,
                    batch2,
                )
            )

        # Has Expiry
        exp1 = checked_label(item1.has_expiry_date)
        exp2 = checked_label(item2.has_expiry_date)

        if item1.has_expiry_date != item2.has_expiry_date:
            frappe.throw(
                _(
                    "Has Expiry Date setting must be the same for both items.<br><br>"
                    "{0}: {1}<br>"
                    "{2}: {3}"
                ).format(
                    item1.name,
                    exp1,
                    item2.name,
                    exp2,
                )
            )

        # Quality Inspection before Purchase
        qi1 = checked_label(item1.inspection_required_before_purchase)
        qi2 = checked_label(item2.inspection_required_before_purchase)

        if (
            item1.inspection_required_before_purchase
            != item2.inspection_required_before_purchase
        ):
            frappe.throw(
                _(
                    "Quality Inspection Required Before Purchase must be the same for both items.<br><br>"
                    "{0}: {1}<br>"
                    "{2}: {3}"
                ).format(
                    item1.name,
                    qi1,
                    item2.name,
                    qi2,
                )
            )

        # Stop here for Repack
        return
    # If manual selection is ON, skip auto loading
    if doc.get("custom_select_arn_manually"):
        return
    # * check if it is not is_return and stock entry type material transfer for manufacture,
    # * return_to_store_from_production_wip = doc.is_return and doc.stock_entry_type == "Material Transfer for Manufacture"
    # * else if it is other fn to fetch from the work order based on the item and batch if available from issued qty child table
    # * do not load the exploded table in stock entry type manufacture, at the customize form level add it and code level to if possible
    return_to_store_from_production_wip = (
        doc.is_return and doc.stock_entry_type == "Material Transfer for Manufacture"
    )
    if not return_to_store_from_production_wip:
        load_exploded_se_items(doc)
    else:
        load_issued_items_from_work_order(doc)


def on_submit(doc, method):
    # reduce the qty of CN on submit from exploded items table
    update_control_number_from_exploded_items(doc, reverse=False)
    update_exploded_items_in_work_order(doc)


def on_cancel(doc, method):
    # adds the qty of CN on cancel into exploded items table
    update_control_number_from_exploded_items(doc, reverse=True)
    update_exploded_items_in_work_order(doc)
