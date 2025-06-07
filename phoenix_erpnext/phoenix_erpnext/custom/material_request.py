import frappe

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
    if doc.material_request_type != "Purchase":
        return  # Only trigger for Purchase type

    material_request_link = frappe.utils.get_url_to_form("Material Request", doc.name)
    if doc.docstatus == 1 and doc.status == "Pending":
        # Notify Purchase Users on submission
        subject = f"Purchase Action: Material Request {doc.name} Submitted"
        message = (
            f"Hello,<br>"
            f"please process the Material Request and kindly procure the items requested.<br>"
            f"<b>Material Request:</b> <a href='{material_request_link}' target='_blank'>{doc.name}</a><br>"
            f"<b>Title:</b> {doc.title}<br>"
            f"<b>Status:</b> Pending"
        )
        send_notification(doc, "Purchase Approver", subject, message)

    elif doc.docstatus == 1 and doc.status == "Received":
        # Notify QA users based on cost center of Sales Order
        role_map = {
            "Puducherry - PBPL": "QA Approver Puducherry - PBPL",
            "Assam - PBPL": "QA Approver Assam - PBPL",
            "Assam - PL": "QA Approver Assam - PL",
        }

        for item in doc.items:
            if item.sales_order:
                cost_center = frappe.db.get_value(
                    "Sales Order", item.sales_order, "cost_center"
                )
                if cost_center:
                    role = role_map.get(cost_center)
                    if role:
                        sales_order_link = frappe.utils.get_url_to_form(
                            "Sales Order", item.sales_order
                        )
                        subject = f"QA Action: Material Request {doc.name} Received"
                        message = (
                            f"Hello,<br>"
                            f"Materials have been procured. Ready to create Work order/s from the SO,<br>"
                            f"<b>Material Request:</b> <a href='{material_request_link}' target='_blank'>{doc.name}</a><br>"
                            f"<b>Title:</b> {doc.title}<br>"
                            f"<b>Status:</b> Received<br>"
                            f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{item.sales_order}</a>"
                        )
                        send_notification(doc, role, subject, message)
                break  # Notify only once for first valid sales order
