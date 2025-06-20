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
        # * for email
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
        doc.custom_notified_statuses = json.dumps([["Pending Quality Review"]])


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

    if not doc.cost_center:
        frappe.throw(
            "Cost Center is mandatory to send notifications. Please set the Cost Center before proceeding, else contact support"
        )
    cost_center = doc.cost_center

    qc_role_map = {
        "Puducherry - PBPL": "QC Approver Puducherry - PBPL",
        "Assam - PBPL": "QC Approver Assam - PBPL",
        "Assam - PL": "QC Approver Assam - PL",
    }
    pr_link = frappe.utils.get_url_to_form("Purchase Receipt", doc.name)
    if doc.workflow_state == "Pending Quality Review":
        qc_role = qc_role_map.get(cost_center)
        # Notify QC
        if qc_role:
            qc_subject = f"QC [Action]: QC Tests needed for  Purchase Receipt: {doc.name} with status {doc.workflow_state}"
            qc_message = (
                f"Hello QC Team,<br>"
                f"Please raise Quality Inspection and generate RM/PM COA for Purchase Receipt. Once generated kindly approve the request / contact purchase in case of over receipt.<br>"
                f"<b>Purchase Receipt:</b> <a href='{pr_link}' target='_blank'>{doc.name}</a><br>"
                f"<b>Status:</b> {doc.workflow_state}<br>"
                f"<b>Company:</b> {doc.company}<br>"
                f"<b>Supplier:</b> {doc.supplier}<br>"
            )
            send_notification(doc, qc_role, qc_subject, qc_message)

    # After sending notifications
    if current_status in notified_statuses:
        notified_statuses.remove(current_status)
        doc.db_set(
            "custom_notified_statuses",
            json.dumps(notified_statuses),
            update_modified=False,
        )
