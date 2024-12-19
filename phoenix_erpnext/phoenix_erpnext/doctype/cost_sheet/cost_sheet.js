// Copyright (c) 2024, Navin R C and contributors
// For license information, please see license.txt

frappe.ui.form.on("Cost Sheet", {
  refresh: function (frm) {
    frm.set_query("item_code", "raw_materials", function (doc, cdt, cdn) {
      return {
        filters: {
          // colors, flavours, in active, excipients, solvents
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

  /**
   * retrieve_from_bom(frm)
   *
   * This function fetches BOMs related to the selected item and populates the
   * raw materials and packing materials child tables in the Cost Sheet doctype.
   *
   * Workflow:
   * 1. Validate Input:
   *    - Ensure an item is selected before proceeding. Display an error message if no item is selected.
   *
   * 2. Fetch BOMs:
   *    - Use `frappe.client.get_list` to retrieve BOMs for the selected item that are marked with `custom_for_costing_only`.
   *    - Filter BOMs into two categories based on `custom_is_packing_bom`:
   *      a) Packing BOMs (`custom_is_packing_bom === "Yes"`)
   *      b) Raw Material BOMs (`custom_is_packing_bom === "No"`)
   *
   * 3. Validation on Retrieved BOMs:
   *    - Display appropriate messages if:
   *      a) No packing BOMs are found.
   *      b) No raw material BOMs are found.
   *      c) Multiple BOMs are found for either packing or raw materials.
   *
   * 4. Fetch Detailed BOM Data:
   *    - For each BOM retrieved, use `frappe.client.get` to fetch the full BOM details.
   *    - Extract `items` child table from the fetched BOM.
   *
   * 5. Populate Child Tables:
   *    - Populate the `packing_materials` or `raw_materials` child tables in the Cost Sheet doctype
   *      with the data retrieved from the BOM's `items` child table.
   *    - Add fields like `item_code`, `item_name`, `qty`, `uom`, and `rate` for each item.
   *
   * 6. Refresh Fields:
   *    - Use `frm.refresh_field` to ensure the child tables are updated and displayed correctly.
   *
   * Notes:
   * - If no BOMs are found for the selected item, an appropriate error message is displayed.
   * - The function dynamically handles multiple BOMs and ensures correct categorization.
   *
   * Function Dependencies:
   * - Requires Frappe framework methods: `frappe.client.get_list` and `frappe.client.get`.
   */

  retrieve_from_bom(frm) {
    if (!frm.doc.item) {
      frappe.msgprint(__("Select an item first"));
      return;
    }

    frm.set_value("raw_materials", []);
    frm.set_value("packing_materials", []);

    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "BOM",
        filters: {
          custom_for_costing_only: "Yes",
          item: frm.doc.item,
        },
        fields: ["name", "custom_is_packing_bom"], // Fetch BOM name and packing indicator
      },
      callback: function (response) {
        const bom_items = response.message;

        if (bom_items && Array.isArray(bom_items) && bom_items.length) {
          const packing_boms = bom_items.filter(
            (bom) => bom.custom_is_packing_bom === "Yes"
          );
          const raw_boms = bom_items.filter(
            (bom) => bom.custom_is_packing_bom === "No"
          );

          if (packing_boms.length === 0) {
            frappe.msgprint(
              __(
                "There is no packing material BOM for costing present for the selected item"
              )
            );
          } else if (packing_boms.length > 1) {
            frappe.msgprint(
              __(
                "Found multiple packing material BOMs for costing for the selected item"
              )
            );
          }

          if (raw_boms.length === 0) {
            frappe.msgprint(
              __(
                "There is no raw material BOM for costing present for the selected item"
              )
            );
          } else if (raw_boms.length > 1) {
            frappe.msgprint(
              __(
                "Found multiple raw material BOMs for costing for the selected item"
              )
            );
          }

          // Fetch and populate child items from each BOM
          const fetch_bom_details = (bom_name, is_packing) => {
            frappe.call({
              method: "frappe.client.get",
              args: {
                doctype: "BOM",
                name: bom_name,
              },
              callback: function (res) {
                const bom_data = res.message;
                if (bom_data && bom_data.items) {
                  bom_data.items.forEach((item) => {
                    let entry = frm.add_child(
                      is_packing ? "packing_materials" : "raw_materials"
                    );
                    entry.item_code = item.item_code;
                    entry.item_name = item.item_name;
                    entry.qty = item.qty;
                    entry.uom = item.uom;
                    entry.rate = item.rate;
                    entry.amount = item.amount;
                    entry.conversion_factor = item.conversion_factor;
                    entry.stock_qty = item.stock_qty;
                    entry.stock_uom = item.stock_uom;
                    entry.operation = item.operation;
                    entry.bom_no = item.bom_no;
                    entry.source_warehouse = item.source_warehouse;
                    entry.do_not_explode = item.do_not_explode;
                  });

                  frm.refresh_field(
                    is_packing ? "packing_materials" : "raw_materials"
                  );
                }
              },
            });
          };

          packing_boms.forEach((bom) => fetch_bom_details(bom.name, true));
          raw_boms.forEach((bom) => fetch_bom_details(bom.name, false));
        } else {
          frappe.msgprint(__("No BOMs found for the selected item."));
        }
      },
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
