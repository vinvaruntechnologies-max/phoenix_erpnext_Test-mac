import frappe
from frappe import _

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)

    return columns, data

def get_columns():
    return [
        {"label": _("Date"), "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
        {"label": _("Item Code"), "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 150},
        {"label": _("Warehouse"), "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
        {"label": _("Control Number"), "fieldname": "custom_control_number", "fieldtype": "Link", "options": "Control Number", "width": 150},
        {"label": _("Voucher Type"), "fieldname": "voucher_type", "fieldtype": "Data", "width": 120},
        {"label": _("Voucher No"), "fieldname": "voucher_no", "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 150},
        {"label": _("Quantity"), "fieldname": "actual_qty", "fieldtype": "Float", "width": 100},
        #{"label": _("Balance Qty"), "fieldname": "bal_qty", "fieldtype": "Float", "width": 100},
        {"label": _("Incoming Rate"), "fieldname": "incoming_rate", "fieldtype": "Currency", "width": 120},
        {"label": _("Stock Value"), "fieldname": "stock_value", "fieldtype": "Currency", "width": 120},
    ]

def get_data(filters):
    conditions = "1=1"
    values = {}

    if filters.get("item_code"):
        conditions += " AND sle.item_code = %(item_code)s"
        values["item_code"] = filters["item_code"]

    if filters.get("warehouse"):
        conditions += " AND sle.warehouse = %(warehouse)s"
        values["warehouse"] = filters["warehouse"]

    if filters.get("custom_control_number"):
        conditions += " AND sle.custom_control_number = %(custom_control_number)s"
        values["custom_control_number"] = filters["custom_control_number"]

    data = frappe.db.sql(f"""
        SELECT 
            sle.posting_date, sle.item_code, sle.warehouse, sle.custom_control_number, 
            sle.voucher_type, sle.voucher_no, sle.actual_qty,
            sle.incoming_rate, sle.stock_value
        FROM `tabStock Ledger Entry` sle
        WHERE {conditions}
        ORDER BY sle.posting_date DESC
    """, values, as_dict=True)

    return data
