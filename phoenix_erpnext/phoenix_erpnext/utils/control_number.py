import frappe


def upsert_control_number(item, parent_doc, control_number_name=None):
    """
    Create or update a Control Number document based on a line item and its parent document.

    This function is used during Purchase Receipt or Purchase Invoice workflows to:
      - Create a new Control Number for each item if it's the first save.
      - Update the existing Control Number on subsequent saves with any new/edited data.
      - Automatically link the Control Number back to the item row.

    Parameters:
        item (dict or Document): The child row (item) from the parent document.
        parent_doc (Document): The parent document, e.g., Purchase Receipt or Purchase Invoice.
        control_number_name (str, optional): If provided, updates the existing Control Number with this name.

    Returns:
        str: The name of the created or updated Control Number document.

    Example:
        upsert_control_number(item=row, parent_doc=doc)

    Notes:
        - For Purchase Receipts, it expects `custom_abbrev` field.
        - For Purchase Invoices, it expects `custom_abbr` field.
        - If custom abbreviations are not found, falls back to `Company.abbr`.
    """

    # Determine correct abbreviation field based on document type
    if parent_doc.doctype == "Purchase Receipt":
        abbr_field = "custom_abbrev"
    elif parent_doc.doctype == "Purchase Invoice":
        abbr_field = "custom_abbr"
    else:
        abbr_field = "abbr"  # Default to standard abbreviation field

    # Fetch abbreviation, fallback to Company abbr if missing
    abbr_value = getattr(parent_doc, abbr_field, None) or frappe.db.get_value(
        "Company", parent_doc.company, "abbr"
    )

    # Validation for Quality Inspection (ARN)
    arn_no = item.get("quality_inspection")
    arn_date, arn_status, arn_sample_size = None, None, None  # Default values
    print("ARN========", arn_no)
    if arn_no:
        arn_date = frappe.db.get_value("Quality Inspection", arn_no, "report_date")
        arn_status = frappe.db.get_value("Quality Inspection", arn_no, "status")
        arn_sample_size = frappe.db.get_value(
            "Quality Inspection", arn_no, "sample_size"
        )
    print("line53")
    # Validation for Batch
    batch_no = item.get("batch_no")
    batch_mfg, batch_exp = None, None  # Default values
    print("line57")
    if batch_no and frappe.db.exists("Batch", batch_no):
        batch_mfg = frappe.db.get_value("Batch", batch_no, "manufacturing_date")
        batch_exp = frappe.db.get_value("Batch", batch_no, "expiry_date")
    print("line61")
    docstatus_map = {0: "Draft", 1: "Submitted", 2: "Cancelled"}
    control_number_data = {
        "company": parent_doc.company,
        "abbr": abbr_value,
        "reference_doctype": parent_doc.doctype,
        "reference_name": parent_doc.name,
        "reference_document_status": docstatus_map.get(parent_doc.docstatus),
        "reference_document_date": parent_doc.posting_date,
        "supplier": getattr(parent_doc, "supplier", None),
        "item_code": item.item_code,
        "item_quantity": item.qty,
        "item_uom": item.uom,
        # "container_quantity": item.get("container_quantity"), #custom field in purchase receipt item
        "manufacturer": item.get("manufacturer"),
        "custom__no_of_containers": item.get("custom__no_of_containers"),
        "arn_number": arn_no,
        "arn_date": arn_date,
        "arn_status": arn_status,
        "sample_size": arn_sample_size,
        "batch": batch_no,
        "mfg_date": batch_mfg,
        "expiry_date": batch_exp,
    }
    print("control number dictionary========", control_number_data)

    # 🆕 If this is an amended doc, clear the control number and create a new one
    #! confirm if amended doc needs new control number or same
    # if getattr(parent_doc, "amended_from", None) and item.get("custom_clear_control__amended", 0) == 0:
    #     control_number_name = None  # Force creation of new Control Number
    #     item.custom_control_number = None  # Clear old reference
    #     # Optional if item already exists in DB:
    #     # item.db_set("custom_clear_control__amended", 1)

    if not control_number_name:
        # Create a new Control Number
        print("inserting new ctrl")
        control_number_doc = frappe.get_doc(
            {"doctype": "Control Number", **control_number_data}
        )
        control_number_doc.insert(ignore_permissions=True)
        return control_number_doc.name
    else:
        # Update the existing Control Number
        print("updating values========", control_number_name)
        control_doc = frappe.get_doc("Control Number", control_number_name)

        if getattr(parent_doc, "is_return", False):
            # Increment returned_quantity and preserve item_quantity
            # existing_returned_qty = control_doc.get("returned_quantity")
            # current_returned_qty = item.qty
            # control_doc.returned_quantity = (
            #     existing_returned_qty + current_returned_qty
            # )  #! due to double save its adding ret qty twice, will be fixed with the other double save issue ideally
            control_doc.returned_quantity = item.qty # assumes full return
            # Remove item_quantity from update dict to preserve original received qty
            control_number_data.pop("item_quantity", None)

        for key, value in control_number_data.items():
            setattr(control_doc, key, value)
        control_doc.save(ignore_permissions=True)
        return control_number_name
