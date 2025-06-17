import frappe
from frappe.utils import flt, now_datetime, format_datetime
import time


def update_control_number_item_qty_with_logs():
    logs = []
    updated = 0
    failed = 0
    start_time = time.time()
    script_start = now_datetime()

    logs.append(f"🔧 Script Start Time: {format_datetime(script_start)}")
    logs.append("------------------------------------------------------")

    # Get all Control Numbers with zero item_quantity
    cn_list = frappe.get_all(
        "Control Number", filters={"item_quantity": 0}, fields=["name", "item_code"]
    )

    logs.append(f"📦 Total CNs to check: {len(cn_list)}")
    logs.append("")

    for cn in cn_list:
        timestamp = format_datetime(now_datetime(), "HH:mm:ss")

        try:
            # Find matching Purchase Receipt Item
            pr_item = frappe.db.get_value(
                "Purchase Receipt Item",
                filters={"custom_control_number": cn.name},
                fieldname=["qty", "name", "parent"],
                as_dict=True,
            )

            if pr_item and flt(pr_item.qty) > 0:
                # Update the item_quantity
                frappe.db.set_value(
                    "Control Number", cn.name, "item_quantity", flt(pr_item.qty)
                )
                updated += 1
                logs.append(
                    f"[{timestamp}]: (Success) CN `{cn.name}` updated to `{pr_item.qty}` from PR `{pr_item.parent}` (Item: `{pr_item.name}`)"
                )
            else:
                failed += 1
                reason = "No matching PR Item found" if not pr_item else "Invalid qty"
                logs.append(
                    f"[{timestamp}]: (Failed) CN `{cn.name}` not updated: {reason}"
                )
        except Exception as e:
            failed += 1
            error_msg = (
                f"[{timestamp}]: (Error) CN `{cn.name}` failed with error: {str(e)}"
            )
            logs.append(error_msg)
            frappe.log_error(frappe.get_traceback(), f"Fix CN Qty Error - {cn.name}")

    frappe.db.commit()

    duration = time.time() - start_time
    logs.append("")
    logs.append("------------------------------------------------------")
    logs.append(f"📈 Total Updated: {updated}")
    logs.append(f"⚠ Total Failed: {failed}")
    logs.append(f"⏱️ Duration: {round(duration, 2)} seconds")

    # Save to custom log doctype
    save_fix_logs_to_custom_doctype("Fix CN Item Qty", logs)

    return {"updated": updated, "failed": failed, "log": logs}


def save_fix_logs_to_custom_doctype(title, log_lines):
    """Save logs to a custom doctype for persistent tracking"""
    try:
        log_doc = frappe.get_doc(
            {
                "doctype": "Custom Script Log",
                "title": title,
                "log": "\n".join(log_lines),
            }
        )

        log_doc.insert(ignore_permissions=True)
        frappe.db.commit()

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Log Save Failure - Fix CN Qty")


@frappe.whitelist()
def run_update_cn_qty_script():
    return update_control_number_item_qty_with_logs()
