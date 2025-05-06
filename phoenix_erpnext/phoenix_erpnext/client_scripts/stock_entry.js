const valid_purposes_for_work_order = [
  "Material Transfer for Manufacture",
  "Manufacture",
  "Material Consumption for Manufacture",
  "Disassemble",
];

frappe.ui.form.on("Stock Entry", {
  onload: function (frm) {
    if (
      frm.doc.work_order &&
      valid_purposes_for_work_order.includes(frm.doc.purpose)
    ) {
      frappe.db.get_value(
        "Work Order",
        frm.doc.work_order,
        ["custom_cost_center", "custom_batch_no", "production_item"]
      ).then((r) => {
        const work_order = r.message;

        // Set cost center if not already set
        if (!frm.doc.custom_cost_center && work_order.custom_cost_center) {
          frm.set_value("custom_cost_center", work_order.custom_cost_center);
          set_cost_center_in_items(frm, work_order.custom_cost_center);
        }

        // Set batch from work order
        if (work_order.custom_batch_no) {
          frm.set_value("custom_batch_no", work_order.custom_batch_no);
          set_batch_for_fg_from_work_order(
            frm,
            work_order.custom_batch_no,
            work_order.production_item
          );
        }
      });
    } else if (frm.doc.custom_cost_center) {
      set_cost_center_in_items(frm, frm.doc.custom_cost_center);
    }
  },

  custom_cost_center: function (frm) {
    set_cost_center_in_items(frm, frm.doc.custom_cost_center);
  },
});

function set_cost_center_in_items(frm, cost_center) {
  if (!cost_center) return;

  frm.doc.items.forEach((row) => {
    row.cost_center = cost_center;
  });

  frm.refresh_field("items");
}

function set_batch_for_fg_from_work_order(frm, batch_no, item) {
  if (!batch_no) return;

  if (
    frm.doc.purpose === "Manufacture" ||
    frm.doc.purpose === "Material Transfer for Manufacture"
  ) {
    frm.doc.items.forEach((row) => {
      if (row.item_code === item) {
        row.batch_no = batch_no;
      }
    });

    frm.refresh_field("items");
  }
}
