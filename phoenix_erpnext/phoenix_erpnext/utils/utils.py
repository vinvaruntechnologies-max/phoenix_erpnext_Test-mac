import frappe

def get_env_prefix():
    env = (frappe.conf.get("env") or "").strip().upper()
    if env == "TEST":
        return "[TESTING]"
    return ""  # default: no prefix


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
    # if role == "Billing Recipients":
    #     users = [
    #         "rc@pbpl.net",
    #         "sv@pbpl.net",
    #         "supplychain@pbpl.net",
    #         "accounts@pbpl.net",
    #         "crm1@pbpl.net",
    #         "crm2@pbpl.net",
    #         "crm3@pbpl.net",
    #         "sales@pbpl.net",
    #         "nd@pbpl.net",
    #     ]
    # else:
    #     users = get_active_users_by_role(role)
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
