import frappe
import json


def fetch_fields_from_sales_order_item(doc, method):
    if doc.sales_order and doc.production_item:
        # Fetch from Sales Order Item
        sales_order_item = frappe.get_value(
            "Sales Order Item",
            {"parent": doc.sales_order, "item_code": doc.production_item},
            ["uom", "conversion_factor", "custom_mrp", "stock_qty", "qty", "rate"],
            as_dict=True,
        )

        if sales_order_item:
            doc.custom_sale_uom = sales_order_item.uom
            doc.custom_uom_conversion_factor = sales_order_item.conversion_factor
            doc.custom_mrp = sales_order_item.custom_mrp
            doc.custom_stock_qty = sales_order_item.stock_qty
            doc.custom_sale_qty = sales_order_item.qty
            doc.custom_rate = sales_order_item.rate


def get_users_by_role(role):
    return frappe.get_all(
        "Has Role", filters={"role": role}, fields=["parent as user"], distinct=True
    )


def get_active_users_by_role(role):
    users = get_users_by_role(role)
    return [
        user["user"]
        for user in users
        if frappe.db.get_value("User", user["user"], "enabled") == 1
    ]


def send_notification(doc, role, subject, message):
    # users = get_active_users_by_role(role)
    # TODO: before live comment below and uncommenty above
    users = ["navinrc98@icloud.com", "navintheboss1998@gmail.com"]
    for user_id in users:
        # * for email
        email = frappe.db.get_value("User", user_id, "email")
        # Email
        if email:
            frappe.sendmail(
                recipients=[email], subject=subject, message=message, delayed=False
            )
        # Avoid duplicate system notifications
        if not frappe.db.exists(
            "Notification Log",
            {"subject": subject, "document_name": doc.name, "for_user": user_id},
        ):
            frappe.get_doc(
                {
                    "doctype": "Notification Log",
                    "subject": subject,
                    "email_content": message,
                    "type": "Alert",
                    "document_type": doc.doctype,
                    "document_name": doc.name,
                    "for_user": user_id,
                }
            ).insert(ignore_permissions=True)


def on_change(doc, method=None):
    # Load notified statuses from custom field
    notified_statuses = []
    if doc.custom_notified_statuses:
        try:
            notified_statuses = json.loads(doc.custom_notified_statuses)
        except Exception:
            pass  # Ignore malformed JSON

    current_status = doc.status
    if current_status in notified_statuses:
        return  # Status already notified

    # Notify QA, prod, stores users based on cost center of Work Order
    qa_role_map = {
        "Puducherry - PBPL": "QA Approver Puducherry - PBPL",
        "Assam - PBPL": "QA Approver Assam - PBPL",
        "Assam - PL": "QA Approver Assam - PL",
    }

    production_role_map = {
        "Puducherry - PBPL": "Production Approver Puducherry - PBPL",
        "Assam - PBPL": "Production Approver Assam - PBPL",
        "Assam - PL": "Production Approver Assam - PL",
    }

    stores_role_map = {
        "Puducherry - PBPL": "Stores Approver Puducherry - PBPL",
        "Assam - PBPL": "Stores Approver Assam - PBPL",
        "Assam - PL": "Stores Approver Assam - PL",
    }

    work_order_link = frappe.utils.get_url_to_form("Work Order", doc.name)
    sales_order_link = frappe.utils.get_url_to_form("Sales Order", doc.sales_order)
    cost_center = doc.custom_cost_center
    if doc.docstatus == 1 and doc.status == "Not Started":
        if cost_center:
            # Notify Stores
            stores_role = stores_role_map.get(cost_center)
            if stores_role:
                stores_subject = f"Stores [Action]: Work Order {doc.name} Submitted for the SO {doc.sales_order}"
                stores_message = (
                    f"Hello Stores Team,<br>"
                    f"Work Order has been submitted by the QA team, Kindly issue materials required for production<br>"
                    f"<b>Work Order:</b> <a href='{work_order_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.status}<br>"
                    f"<b>Item To Mfg.:</b> {doc.production_item}: {doc.item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{doc.sales_order}</a><br>"
                    f"<b>Type:</b> {doc.custom_domestic__export_order}<br>"
                )
                send_notification(doc, stores_role, stores_subject, stores_message)

            # Notify Production Approver
            prod_role = production_role_map.get(cost_center)
            if prod_role:
                prod_subject = f"Production [Info]: Work Order {doc.name} Submitted for the SO {doc.sales_order}"
                prod_message = (
                    f"Hello Production Team,<br>"
                    f"Work Order has been submitted by the QA team, Kindly verify the same and prepare the production activities<br>"
                    f"<b>Work Order:</b> <a href='{work_order_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.status}<br>"
                    f"<b>Item To Mfg.:</b> {doc.production_item}: {doc.item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{doc.sales_order}</a><br>"
                    f"<b>Type:</b> {doc.custom_domestic__export_order}<br>"
                )
                send_notification(doc, prod_role, prod_subject, prod_message)

    if doc.docstatus == 1 and doc.status == "In Process":
        if cost_center:
            # Notify QA
            qa_role = qa_role_map.get(cost_center)
            if qa_role:
                stores_subject = f"QA [Info]: Required Materials are received for production for the Work Order {doc.name}"
                stores_message = (
                    f"Hello QA Team,<br>"
                    f"Required materials have been received for production, Kindly verify if everything looks good.<br>"
                    f"<b>Work Order:</b> <a href='{work_order_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.status}<br>"
                    f"<b>Item To Mfg.:</b> {doc.production_item}: {doc.item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{doc.sales_order}</a><br>"
                    f"<b>Type:</b> {doc.custom_domestic__export_order}<br>"
                )
                send_notification(doc, qa_role, stores_subject, stores_message)

            # Notify Production Approver
            prod_role = production_role_map.get(cost_center)
            if prod_role:
                prod_subject = f"Production [Action]: Required Materials are received for production for the Work Order {doc.name}"
                prod_message = (
                    f"Hello Production Team,<br>"
                    f"Required materials have been received for production, Kindly proceeed with batch production by executing the generated Job cards<br>"
                    f"<b>Work Order:</b> <a href='{work_order_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.status}<br>"
                    f"<b>Item To Mfg.:</b> {doc.production_item}: {doc.item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{doc.sales_order}</a><br>"
                    f"<b>Type:</b> {doc.custom_domestic__export_order}<br>"
                )
                send_notification(doc, prod_role, prod_subject, prod_message)

    if doc.docstatus == 1 and doc.status == "Completed":
        if cost_center:
            # Notify QA
            qa_role = qa_role_map.get(cost_center)
            if qa_role:
                stores_subject = f"QA [Info]: Batch execution completed by the production team for the Work Order {doc.name}"
                stores_message = (
                    f"Hello QA Team,<br>"
                    f"All the Job cards for the batch & Work Order is completed by production and sent for QC COA, Kindly verify if everything looks good.<br>"
                    f"<b>Work Order:</b> <a href='{work_order_link}' target='_blank'>{doc.name}</a><br>"
                    f"<b>Status:</b> {doc.status}<br>"
                    f"<b>Item To Mfg.:</b> {doc.production_item}: {doc.item_name}<br>"
                    f"<b>Batch:</b> {doc.custom_batch_no}<br>"
                    f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{doc.sales_order}</a><br>"
                    f"<b>Type:</b> {doc.custom_domestic__export_order}<br>"
                )
                send_notification(doc, qa_role, stores_subject, stores_message)

    # After sending notifications
    notified_statuses.append(current_status)
    doc.db_set(
        "custom_notified_statuses",
        json.dumps(notified_statuses),
        update_modified=False,
    )
