// Copyright (c) 2024, Navin R C and contributors
// For license information, please see license.txt

frappe.ui.form.on("Cost Sheet", {
  refresh: function (frm) {
    frm.set_query("item_code", "raw_materials", function (doc, cdt, cdn) {
      return {
        filters: {
          item_group: ["in", ["RM", "Active"]],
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
  retrieve_from_bom(frm) {
    console.log("Item", frm.doc.item)
    if(!frm.doc.item) {
      frappe.msgprint(__("Select an item first"));
    }
    frm.set_value("raw_materials", []);
    frm.set_value("packing_materials", []);
    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "BOM",
        filters: {
          "custom_for_costing_only": "Yes",
          "item": frm.doc.item
        },
        fields: ["name", "custom_bom_no", "custom_for_costing_only", "custom_is_packing_bom"],
        as_list: true  // Return the results as a list
      },
      callback: function(response) {
        if (response.message) {
          // Handle the response here
          console.log('BOM fetched>>>>>>>>',JSON.stringify(response.message));  // Print the results to the console
        }
      }
    });
    
  },
});

// 1) get the items in PM and RM table respectfully on item selection on button click,
// 2) display message if no item is selected - Select Item for costing first - done
// 3) if custom_for_costing_only == "Yes":
//  i) if custom_packing_material_bom == "No" load it into Raw Materials table,
//      else display message - There is no Raw material BOM for costing present for the selected item
//  ii) if custom_packing_material_bom == "Yes" then load it into Packing Materials table,
//      else display message - There is no packing material BOM for costing present for the selected item
// calculate cost_of_packing_materials, cost_of_raw_materials and cost_of_all_materials
// adding new item should reflect in all three variables above as well on save

// Add on - client script to BOM doctype with set_query filters
// if custom_packing_material_bom = "Yes" then only Items with PM should come in dropdown
// if custom_packing_material_bom = "No" then only Items with RM, "Active"  should come in dropdown
// else by default only RM, PM, Active should come if custom_packing_material_bom is not selected ( initial form load )