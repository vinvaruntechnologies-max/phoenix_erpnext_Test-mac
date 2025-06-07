frappe.ui.form.on("BOM", {
  refresh(frm) {
    //for items table
    frm.set_query("item_code", "items", function (doc, cdt, cdn) {
      // Define item filter based on 'custom_is_packing_bom' value
      let item_filter = {
        item_group: ["in", ["RM", "Active", "PM", "SEMI FINISHED", "Finished Product"]],
      };

      return {
        filters: item_filter,
      };
    });

    //for item selection
    frm.set_query("item", () => {
      return {
        filters: {
          item_group: ["in", ["Finished Product", "SEMI FINISHED"]],
        },
      };
    });

    frm.fields_dict["operations"].grid.get_field("workstation").get_query =
      function (doc, cdt, cdn) {
        let row = locals[cdt][cdn];
        return {
          filters: {
            custom_company: doc.company,
          },
        };
      };
  },
});
