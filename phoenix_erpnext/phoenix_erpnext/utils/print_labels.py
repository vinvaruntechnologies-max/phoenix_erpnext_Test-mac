import frappe
from frappe.utils.pdf import get_pdf
from frappe.www.printview import get_print_format

@frappe.whitelist()
def generate_label(control_number, label_type, no_of_containers=1):
    no_of_containers = int(no_of_containers) or 1

    control_doc = frappe.get_doc("Control Number", control_number)

    label_format_map = {
        "Quarantine": "Quarantine Label Format",
        "Sample": "Sample Label Format",
        "Under Test": "Under Test Label Format",
        "Approved": "Approved Label Format"
    }

    print_format_name = label_format_map.get(label_type)
    if not print_format_name:
        frappe.throw(f"Unsupported label type: {label_type}")

    html_pages = []
    for i in range(no_of_containers):
        html = frappe.get_print(
            "Control Number",
            control_doc.name,
            print_format=print_format_name,
            as_pdf=False
        )
        html_pages.append(html)

    pdf = get_pdf("\n<div style='page-break-after: always'></div>\n".join(html_pages))

    file_name = f"{label_type}_Label_{control_number}.pdf"
    file_doc = frappe.get_doc({
        "doctype": "File",
        "file_name": file_name,
        "is_private": 0,
        "content": pdf,
        "attached_to_doctype": "Control Number",
        "attached_to_name": control_number
    })
    file_doc.save(ignore_permissions=True)

    return file_doc.name
