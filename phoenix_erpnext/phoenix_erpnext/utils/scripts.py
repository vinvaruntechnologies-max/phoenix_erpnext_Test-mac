import frappe
from frappe.utils import (
    flt,
    now_datetime,
    format_datetime,
    get_time,
    getdate,
    nowdate,
    nowtime,
)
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
            #TODO: check if parent document is not cancelled else make the status Cancelled and item_quantity 0
            if pr_item and flt(pr_item.qty) > 0:  # ignores returned qty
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


def populate_control_number_activity_rows(dry_run=True):
    """This script to be run only once initially to populate the child table as part of migration"""
    logs = []
    updated = 0
    skipped = 0
    failed = 0

    logs.append(f"Script started at {now_datetime()} - Dry Run: {dry_run}")

    cn_list = frappe.get_all(
        "Control Number",
        filters={"child_row_reference_doctype": ["in", ["", None]]},
        fields=[
            "name",
            "item_code",
            "reference_name",
            "reference_doctype",
            "item_quantity",
            "reference_document_status",
            "reference_document_date",
        ],
    )

    logs.append(f"📦 Total CNs to check: {len(cn_list)}")
    logs.append("")

    for cn in cn_list:
        try:
            if not (cn.reference_doctype and cn.reference_name):
                skipped += 1
                logs.append(
                    f"[Skipped] CN `{cn.name}` missing reference_doctype or reference_name"
                )
                continue

            # Fetch PR Item using CN name in custom_control_number
            pr_item = frappe.db.get_value(
                "Purchase Receipt Item",
                filters={"custom_control_number": cn.name},
                fieldname=["name", "qty", "parent", "docstatus"],
                as_dict=True,
            )

            if not pr_item:
                skipped += 1
                logs.append(f"[Skipped] CN `{cn.name}`: No PR Item found")
                continue

            # Get posting date & time
            pr_doc_fields = frappe.db.get_value(
                "Purchase Receipt",
                pr_item.parent,
                ["posting_date", "posting_time", "docstatus", "is_return"],
                as_dict=True,
            )

            if pr_doc_fields.is_return:
                logs.append(
                    f"[SKIPPED] CN `{cn.name}`: PR `{pr_item.parent}` is a return."
                )
                skipped += 1
                continue

            # Check if CN Activity table is empty
            activity_exists = frappe.db.exists(
                "Control Number Activity", {"parent": cn.name}
            )
            if activity_exists:
                logs.append(
                    f"[SKIPPED] CN `{cn.name}`: Activity table already populated."
                )
                skipped += 1
                continue

            # Values to be set in CN
            update_fields = {
                "child_row_reference_doctype": "Purchase Receipt Item",
                "child_row_name": pr_item.name,
                "reference_document_time": get_time(pr_doc_fields.posting_time),
            }

            if not dry_run:
                frappe.db.set_value("Control Number", cn.name, update_fields)

            # Prepare child table row
            child_row = {
                "reference_doctype": cn.reference_doctype,
                "reference_name": cn.reference_name,
                "reference_document_status": cn.reference_document_status,
                "child_row_reference_doctype": "Purchase Receipt Item",
                "child_row_name": pr_item.name,
                "item_code": cn.item_code,
                "in_qty": cn.item_quantity,
                "out_qty": 0,
                "balance_qty": cn.item_quantity,
                "posting_date": getdate(cn.reference_document_date),
                "posting_time": get_time(pr_doc_fields.posting_time),
                "purpose": "Receipt",
                # New fields for tracking
                "activity_created_date": nowdate(),
                "activity_created_time": nowtime(),
                "activity_created_by": frappe.session.user,
            }

            if not dry_run:
                cn_doc = frappe.get_doc("Control Number", cn.name)
                cn_doc.append("control_number_activity", child_row)
                cn_doc.save(ignore_permissions=True)

            logs.append(
                f"[Updated] CN `{cn.name}`: Added row for PR Item `{pr_item.name}` from PR `{pr_item.parent}`"
            )
            updated += 1

        except Exception as e:
            frappe.log_error(
                frappe.get_traceback(), f"CN Activity Migration Error - {cn.name}"
            )
            logs.append(f"[ERROR] CN `{cn.name}`: {str(e)}")
            failed += 1

    if not dry_run:
        frappe.db.commit()

    logs.append(f"Script completed at {now_datetime()}")
    logs.append(f"Summary: Updated: {updated}, Skipped: {skipped}, Failed: {failed}")

    # Save logs
    save_fix_logs_to_custom_doctype(
        "Fix CN Activity Migration" + (" [Dry Run]" if dry_run else ""), logs
    )

    return {"updated": updated, "skipped": skipped, "failed": failed, "log": logs}


#! Run the below script only once as a migration or fix as it will mess up if run mutiple tries due to replacing logic
@frappe.whitelist()
def run_update_cn_qty_script():
    return update_control_number_item_qty_with_logs()


@frappe.whitelist()
def run_cn_activity_migration(dry_run=True):
    return populate_control_number_activity_rows(frappe.parse_json(dry_run))
