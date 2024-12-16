// Copyright (c) 2024, Navin R C and contributors
// For license information, please see license.txt

frappe.ui.form.on("Cost Sheet", {
  refresh: function (frm) {
    frm.set_query("item_code", "raw_materials", function (doc, cdt, cdn) {
      return {
        filters: {
          item_group: "RM",
        },
      };
    });
    frm.set_query("item_code", "packing_materials", function (doc, cdt, cdn) {
      return {
        filters: {
          item_group: "PM",
        },
      };
    });
  },
});
