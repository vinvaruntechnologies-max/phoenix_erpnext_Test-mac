import frappe

def fetch_fields_from_sales_order_item(doc, method):
    if doc.sales_order and doc.production_item:
        # Fetch from Sales Order Item
        sales_order_item = frappe.get_value(
            "Sales Order Item",
            {
                "parent": doc.sales_order,
                "item_code": doc.production_item
            },
            ["uom", "conversion_factor", "custom_mrp", "stock_qty", "qty", "rate"],
            as_dict=True
        )

        if sales_order_item:
            doc.custom_sale_uom = sales_order_item.uom
            doc.custom_uom_conversion_factor = sales_order_item.conversion_factor
            doc.custom_mrp = sales_order_item.custom_mrp
            doc.custom_stock_qty = sales_order_item.stock_qty
            doc.custom_sale_qty = sales_order_item.qty
            doc.custom_rate = sales_order_item.rate