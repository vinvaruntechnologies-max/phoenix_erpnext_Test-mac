frappe.ui.form.on("Quality Inspection", {
  custom_print_label: function (frm) {
    if (!frm.doc.custom_control_number) {
      frappe.msgprint(
        "Unable to print: Control Number not available, please save once and retry."
      );
      return;
    }

    const control_number = frm.doc.custom_control_number || "";
    const label_type = frm.doc.custom_label_to_print || "";
    const no_of_containers = frm.doc.custom_number_of_containers || "";
    const sample_size = frm.doc.sample_size || "";
    const arn_status = frm.doc.status || "";
    const arn_date = frm.doc.report_date || "";
    const arn_no = frm.doc.name || "";
    const analysed_by = frm.doc.custom_analysed_by || "";

    if (!no_of_containers || no_of_containers <= 0) {
      frappe.msgprint(
        "Unable to print: No. of containers must be greater than 0."
      );
      return;
    }

    if (label_type === "Approved" && frm.doc.docstatus !== 1) {
      frappe.msgprint(
        "The Quality Inspection must be submitted before printing 'Approved' label"
      );
      return;
    }

    if (label_type === "Approved" && arn_status !== "Accepted") {
      frappe.msgprint(
        "The Quality Inspection status must be 'Accepted' before printing 'Approved' label"
      );
      return;
    }

    // DB existence check
    frappe.db
      .exists("Control Number", control_number)
      .then((exists) => {
        if (exists) {
          const url =
            `/api/method/phoenix_erpnext.phoenix_erpnext.utils.label_utils.print_label?` +
            `control_number_name=${encodeURIComponent(control_number)}` +
            `&no_of_containers=${encodeURIComponent(no_of_containers)}` +
            `&label_type=${encodeURIComponent(label_type)}` +
            `&date=${encodeURIComponent(arn_date)}` +
            `&sample_size=${encodeURIComponent(sample_size)}` +
            `&arn_status=${encodeURIComponent(arn_status)}` +
            `&analysed_by=${encodeURIComponent(analysed_by)}` +
            `&arn_no=${encodeURIComponent(arn_no)}`;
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
