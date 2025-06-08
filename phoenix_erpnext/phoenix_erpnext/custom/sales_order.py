import frappe
import json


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
        # * for email enable the below lines
        email = frappe.db.get_value("User", user_id, "email")
        # Email
        if email:
            frappe.sendmail(
                recipients=[email],
                subject=subject,
                message=message,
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


def before_insert(doc, method=None):
    if doc.amended_from:
        doc.custom_notified_statuses = json.dumps(
            [
                "Pending Purchase Review",
                "Pending Dir. Review",
                "Pending Production Review",
                "Pending QA Review",
                "Pending Stores Review",
            ]
        )


def on_update(doc, method=None):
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

    role_map = {
        "Pending Purchase Review": "Purchase Approver",
        "Pending Dir. Review": "Final Approver",
        "Pending Production Review": {
            "Puducherry - PBPL": "Production Approver Puducherry - PBPL",
            "Assam - PBPL": "Production Approver Assam - PBPL",
            "Assam - PL": "Production Approver Assam - PL",
        },
        "Pending QA Review": {
            "Puducherry - PBPL": "QA Approver Puducherry - PBPL",
            "Assam - PBPL": "QA Approver Assam - PBPL",
            "Assam - PL": "QA Approver Assam - PL",
        },
        "Pending Stores Review": {
            "Puducherry - PBPL": "Stores Approver Puducherry - PBPL",
            "Assam - PBPL": "Stores Approver Assam - PBPL",
            "Assam - PL": "Stores Approver Assam - PL",
        },
    }

    state = doc.workflow_state
    center = doc.cost_center
    role = None
    sales_order_link = frappe.utils.get_url_to_form("Sales Order", doc.name)
    if state in ["Pending Purchase Review", "Pending Dir. Review"]:
        role = role_map.get(state)
    elif state in role_map:
        center_role_map = role_map[state]
        role = center_role_map.get(center)

    if role:
        subject = f"Approval [Action]: Sales Order {doc.name} - {state}"
        message = (
            f"Hello,<br>"
            f"Approval Action Needed for the Sales Order<br>"
            f"<b>Linked Sales Order:</b> <a href='{sales_order_link}' target='_blank'>{doc.name}</a><br>"
            f"<b>Status:</b> {state}<br>"
        )
        send_notification(doc, role, subject, message)

    # After sending notifications
    if current_status in notified_statuses:
        notified_statuses.remove(current_status)
        doc.db_set(
            "custom_notified_statuses",
            json.dumps(notified_statuses),
            update_modified=False,
        )
