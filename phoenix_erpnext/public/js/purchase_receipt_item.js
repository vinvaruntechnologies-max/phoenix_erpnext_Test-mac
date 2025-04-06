frappe.ui.form.on("Purchase Receipt Item", {
  custom_print_label: function (frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    if (!row.custom_control_number) {
      frappe.msgprint("Unable to print: Control Number not available.");
      return;
    }

    const control_number = row.custom_control_number || "";
    const label_type = "quarantine";
    const no_of_containers = row.custom__no_of_containers || "";
    const receipt_date = frm.doc.posting_date || "";
    if (!no_of_containers || no_of_containers <= 0) {
      frappe.msgprint(
        "Unable to print: No. of containers must be greater than 0."
      );
      return;
    }
    // DB existence check
    frappe.db
      .exists("Control Number", control_number)
      .then((exists) => {
        if (exists) {
          const url =
            `/api/method/phoenix_erpnext.phoenix_erpnext.utils.label_utils.print_label` +
            `?control_number_name=${encodeURIComponent(control_number)}` +
            `&no_of_containers=${encodeURIComponent(no_of_containers)}` +
            `&label_type=${encodeURIComponent(label_type)}` +
            `&date=${encodeURIComponent(receipt_date)}`;
          window.open(url);
        } else {
          frappe.msgprint("Unable to print: Control Number does not exist.");
        }
      })
      .catch(() => {
        frappe.msgprint("Error checking Control Number in the system.");
      });
  },
});
