import frappe
from frappe import _


def get_label_context(
    control_number_name: str,
    label_type: str,
    no_of_containers: int,
):
    control = frappe.get_doc("Control Number", control_number_name)

    context = {
        "label_type": label_type,
        "control_number": control.name,
        "item_name": control.item_name,
        "batch": control.batch,
        "mfg_date": control.mfg_date,
        "expiry_date": control.expiry_date,
        "quantity": control.item_quantity,
        "uom": control.item_uom,
        "no_of_containers": no_of_containers,
        "company": control.company,
        "doc_no": control.reference_name,
        "date": control.reference_document_date,
        "supplier": control.supplier,
        "manufacturer": control.manufacturer,
    }
    return context


@frappe.whitelist()
def print_label(
    control_number_name: str, no_of_containers: int, label_type: str = "quarantine"
):  # based on label_type change dimensions and context
    html = frappe.render_template(
        f"templates/includes/{label_type}.html",
        get_label_context(
            control_number_name,
            label_type,
            no_of_containers,
        ),
    )
    frappe.local.response.filename = f"{label_type}_label_{control_number_name}.pdf"
    frappe.local.response.filecontent = frappe.utils.pdf.get_pdf(
        html,
        options={
            "margin-top": "0mm",
            "margin-bottom": "0mm",
            "margin-left": "0mm",
            "margin-right": "0mm",
            "page-width": "100mm",  # true 10 cm
            "page-height": "50mm",  # true 5 cm
            "encoding": "UTF-8",
        },
    )

    frappe.local.response.type = "pdf"
