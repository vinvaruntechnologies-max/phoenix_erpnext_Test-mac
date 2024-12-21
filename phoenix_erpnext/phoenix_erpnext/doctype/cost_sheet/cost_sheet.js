// Copyright (c) 2024, Navin R C and contributors
// For license information, please see license.txt
let total_cash_inflow = -1;
let cost_per_unit = 0;
let cost_per_ = 0;
frappe.ui.form.on("Cost Sheet", {
  refresh: function (frm) {
    frm.set_query("item_code", "raw_materials", function (doc, cdt, cdn) {
      return {
        filters: {
          //TODO: add colors, flavours, in active, excipients, solvents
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
    frm.set_df_property(
      "cost_per",
      "label",
      `Cost Per ${frm.doc.unit || ""} ${frm.doc.alternate_batch_size_uom || ""}`
    );
  },
  batch_size(frm) {
    frm.set_value("alternate_batch_size", frm.doc.batch_size);
    frm.set_value("raw_materials", []);
    frm.set_value("packing_materials", []);
    disable_save_button_with_tooltip(frm);
  },
  alternate_batch_size(frm) {
    frm.set_value("raw_materials", []);
    frm.set_value("packing_materials", []);
    frm.set_value("raw_material_qty", 0);
    frm.set_value("packing_material_qty", 0);
    frm.set_value("total_material_qty", 0);
    frm.set_value("raw_material_cost", 0);
    frm.set_value("packing_material_cost", 0);
    frm.set_value("total_material_cost", 0);
    disable_save_button_with_tooltip(frm);
  },
  unit(frm) {
    frm.set_df_property(
      "cost_per",
      "label",
      `Cost Per ${frm.doc.unit || ""} ${frm.doc.alternate_batch_size_uom || ""}`
    );
    disable_save_button_with_tooltip(frm);
  },
  alternate_batch_size_uom(frm) {
    frm.set_df_property(
      "cost_per",
      "label",
      `Cost Per ${frm.doc.unit || ""} ${frm.doc.alternate_batch_size_uom || ""}`
    );
  },
  type_of_formulation(frm) {
    if (
      frm.doc.type_of_formulation === "Tablets" ||
      frm.doc.type_of_formulation === "Capsules"
    ) {
      frm.set_df_property("average_weight", "label", "Average Weight");
    } else {
      frm.set_df_property(
        "average_weight",
        "label",
        "Fill Volume / Fill Weight"
      );
    }
  },
  process_loss_rm_(frm) {
    disable_save_button_with_tooltip(frm);
  },
  process_loss_pm_(frm) {
    disable_save_button_with_tooltip(frm);
  },
  testing_charges_rm(frm) {
    disable_save_button_with_tooltip(frm);
  },
  testing_charges_pm(frm) {
    disable_save_button_with_tooltip(frm);
  },
  testing_charges_finished_goods(frm) {
    disable_save_button_with_tooltip(frm);
  },
  rubber_stereos(frm) {
    disable_save_button_with_tooltip(frm);
  },
  foil_printing_artwork_block_and_film_making(frm) {
    disable_save_button_with_tooltip(frm);
  },
  development_charges(frm) {
    disable_save_button_with_tooltip(frm);
  },
  dpco_conversion_cost(frm) {
    disable_save_button_with_tooltip(frm);
  },
  profit_margin_(frm) {
    disable_save_button_with_tooltip(frm);
  },
  apply_profit_margin(frm) {
    disable_save_button_with_tooltip(frm);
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
      frappe.msgprint({
        message: __("Select an item first"),
        indicator: "red",
      });
      return;
    }

    if (!frm.doc.retrieve_bom_from) {
      frappe.msgprint({
        message: __("Choose 'Retrieve BOM From' first"),
        indicator: "red",
      });
      return;
    }
    const filter_condition =
      frm.doc.retrieve_bom_from === "Costing BOM"
        ? { custom_for_costing_only: "Yes", item: frm.doc.item }
        : { custom_for_costing_only: "No", item: frm.doc.item };

    frm.set_value("raw_materials", []);
    frm.set_value("packing_materials", []);

    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "BOM",
        filters: filter_condition,
        fields: ["name", "custom_is_packing_bom", "quantity"], // Fetch BOM name and packing indicator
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
                "There is no packing material costing BOM present for the selected item"
              )
            );
          } else if (packing_boms.length > 1) {
            frappe.msgprint(
              __(
                "Found multiple packing material costing BOMs for the selected item"
              )
            );
          }

          if (raw_boms.length === 0) {
            frappe.msgprint(
              __(
                "There is no raw material costing BOM present for the selected item"
              )
            );
          } else if (raw_boms.length > 1) {
            frappe.msgprint(
              __(
                "Found multiple raw material costing BOMs for the selected item"
              )
            );
          }

          if (!frm.doc.batch_size) {
            frappe.msgprint({
              message: __("Enter Batch Size for costing"),
              indicator: "red",
            });
            return;
          }

          if (!frm.doc.alternate_batch_size) {
            frm.set_value("alternate_batch_size", frm.doc.batch_size);
          }

          if (frm.doc.batch_size <= 0) {
            frappe.msgprint({
              message: __("Enter valid Batch Size"),
              indicator: "red",
            });
            return;
          }

          if (frm.doc.alternate_batch_size <= 0) {
            frappe.msgprint({
              message: __("Enter valid Alternate Batch Size"),
              indicator: "red",
            });
            return;
          }

          let raw_material_cost = 0;
          let packing_material_cost = 0;
          let total_material_cost = 0;

          let raw_material_qty = 0;
          let packing_material_qty = 0;
          let total_material_qty = 0;
          let average_weight = 0;
          // Fetch and populate child items from each BOM
          const fetch_bom_details = (bom_name, is_packing) => {
            let pm_bom_qty = packing_boms[0].quantity;
            let rm_bom_qty = raw_boms[0].quantity;

            let batch_size_rm_conversion_factor =
              frm.doc.batch_size / rm_bom_qty;
            let batch_size_pm_conversion_factor =
              frm.doc.alternate_batch_size / pm_bom_qty;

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
                    entry.qty =
                      item.qty *
                      (is_packing
                        ? batch_size_pm_conversion_factor
                        : batch_size_rm_conversion_factor);
                    entry.uom = item.uom;
                    entry.rate = item.rate;
                    entry.freight = item.freight;
                    entry.amount = (item.rate + item.freight) * entry.qty;
                    entry.conversion_factor = item.conversion_factor;
                    entry.stock_qty = item.stock_qty;
                    entry.stock_uom = item.stock_uom;
                    entry.operation = item.operation;
                    entry.bom_no = item.bom_no;
                    entry.source_warehouse = item.source_warehouse;
                    entry.do_not_explode = item.do_not_explode;
                    entry.custom_include_in_avg_wt_ =
                      item.custom_include_in_avg_wt_;
                    // calculation for materials summary on retrieval
                    if (is_packing) {
                      packing_material_cost += entry.amount;
                      packing_material_qty += entry.qty;
                    } else {
                      raw_material_cost += entry.amount;
                      raw_material_qty += entry.qty;
                      // average weight / fill wt calculation
                      if (item.custom_include_in_avg_wt_ === 1)
                        average_weight += entry.qty;
                    }
                  });

                  total_material_cost =
                    raw_material_cost + packing_material_cost;
                  total_material_qty = raw_material_qty + packing_material_qty;
                  if (
                    frm.doc.type_of_formulation === "Tablets" ||
                    frm.doc.type_of_formulation === "Capsules"
                  ) {
                    //!Assuming input only KG converting to mg
                    average_weight =
                      (average_weight / bom_data.quantity) * 1000000;
                    //!Assuming input only KG converting to mg - hard coded
                    frm.set_value("average_weight_uom", "mg");
                  } else if (
                    frm.doc.type_of_formulation === "Ointments" ||
                    frm.doc.type_of_formulation === "Creams" ||
                    frm.doc.type_of_formulation === "Gel"
                  ) {
                    average_weight =
                      (bom_data.quantity / frm.doc.alternate_batch_size) * 1000;
                    frm.set_value("average_weight_uom", "KG");
                  } else {
                    average_weight =
                      (bom_data.quantity / frm.doc.alternate_batch_size) * 1000;
                    frm.set_value("average_weight_uom", "Litre");
                  }
                  frm.refresh_field(
                    is_packing ? "packing_materials" : "raw_materials"
                  );

                  frm.set_value("raw_material_qty", raw_material_qty);
                  frm.set_value("packing_material_qty", packing_material_qty);
                  frm.set_value("total_material_qty", total_material_qty);
                  frm.set_value("raw_material_cost", raw_material_cost);
                  frm.set_value("packing_material_cost", packing_material_cost);
                  frm.set_value("total_material_cost", total_material_cost);
                  frm.set_value("average_weight", average_weight);
                }
                if (!is_packing) {
                  frm.set_value("label_claim_type", bom_data.label_claim_type);
                  frm.set_value("label_claim", []);
                  if (
                    bom_data &&
                    bom_data.label_claim_items &&
                    bom_data.label_claim_items.length > 0
                  ) {
                    bom_data.label_claim_items.forEach((item) => {
                      let label_claim_entry = frm.add_child("label_claim");
                      label_claim_entry.item = item.item;
                      label_claim_entry.description = item.description;
                      label_claim_entry.strength = item.strength;
                      label_claim_entry.uom = item.uom;
                    });
                    frm.refresh_field("label_claim");
                  } else {
                    frappe.msgprint(
                      __(
                        "There is no label claim details added for this product's raw material BOM"
                      )
                    );
                  }
                }
              },
            });
          };

          packing_boms.forEach((bom) => fetch_bom_details(bom.name, true));
          raw_boms.forEach((bom) => fetch_bom_details(bom.name, false));
          disable_save_button_with_tooltip(frm);
        } else {
          frappe.msgprint(__("No BOMs found for the selected item."));
        }
      },
    });
  },

  calculate_cost(frm) {
    cash_inflow = 0; // to indicate calculate cost button is clicked
    if (!frm.doc.unit) {
      frappe.msgprint({
        message: __("Enter 'unit' first under Product Details section"),
        indicator: "red",
      });
      return;
    }
    if (!frm.doc.alternate_batch_size_uom) {
      frappe.msgprint({
        message: __("Enter 'Alternate Batch Size UOM' first"),
        indicator: "red",
      });
      return;
    }
    if (
      !(frm.doc.raw_materials && frm.doc.packing_materials) ||
      (frm.doc.raw_materials.length === 0 &&
        frm.doc.packing_materials.length === 0)
    ) {
      frappe.msgprint({
        message: __(
          "BOM Items under Materials section are empty click 'Retrieve From BOM' again"
        ),
        indicator: "red",
      });
      return;
    }

    const field_list = [
      "process_loss_rm_",
      "process_loss_pm_",
      "process_loss_cost",
      "testing_charges_rm",
      "testing_charges_pm",
      "testing_charges_finished_goods",
      "rubber_stereos",
      "foil_printing_artwork_block_and_film_making",
      "development_charges",
      "dpco_conversion_cost",
      "profit_margin_",
      //"no_of_unit_per_pack",
      //"unit",
      "batch_size",
      "alternate_batch_size",
    ];

    let invalidFields = [];

    field_list.forEach((value) => {
      let value_to_check = frm.doc[value];

      // Check if the value is not a number or is less than 0
      if (
        typeof value_to_check !== "number" ||
        !isFinite(value_to_check) ||
        value_to_check < 0
      ) {
        invalidFields.push(value);
      }
    });

    if (invalidFields.length > 0) {
      // Prepare the error message with a list of invalid fields
      let errorMessage =
        "The following fields contain invalid values or are less than 0:<br>";
      invalidFields.forEach((field) => {
        errorMessage += `- ${field}<br>`;
      });

      // Show the error message in a single popup
      frappe.msgprint({ message: __(errorMessage), indicator: "red" });
      return;
    }
    // Call calculate method from BE
    frappe.call({
      method:
        "phoenix_erpnext.phoenix_erpnext.doctype.cost_sheet.cost_sheet.calculate_cost",
      args: {
        data: {
          rm_cost: frm.doc.raw_material_cost,
          pm_cost: frm.doc.packing_material_cost,
          total_material_cost: frm.doc.total_material_cost,
          process_loss_rm: frm.doc.process_loss_rm_,
          process_loss_pm: frm.doc.process_loss_pm_,
          testing_charges_rm: frm.doc.testing_charges_rm,
          testing_charges_pm: frm.doc.testing_charges_pm,
          testing_charges_finished_goods:
            frm.doc.testing_charges_finished_goods,
          rubber_stereos: frm.doc.rubber_stereos,
          foil_printing_artwork_block_and_film_making:
            frm.doc.foil_printing_artwork_block_and_film_making,
          development_charges: frm.doc.development_charges,
          apply_profit_margin: frm.doc.apply_profit_margin,
          profit_margin_: frm.doc.profit_margin_,
          batch_size: frm.doc.batch_size,
          unit: frm.doc.unit,
        },
      },
      callback: (res) => {
        response = res.message;

        if (response) {
          total_cash_inflow = response.cash_inflow;
          const fieldsToUpdate = {
            process_loss_cost: response.process_loss_cost,
            total_cost_after_process_loss:
              response.total_cost_after_process_loss,
            total_before_profit_margin: response.total_before_profit_margin,
            total_before_profit_margin: response.total_before_profit_margin,
            profit_margin_rs: response.profit_margin_rs,
            net_total: response.net_total,
            cost_per_unit: response.cost_per_unit,
            cost_per: response.cost_per,
          };
          cost_per_unit = response.cost_per_unit;
          cost_per_ = response.cost_per;
          for (let field in fieldsToUpdate) {
            if (fieldsToUpdate.hasOwnProperty(field)) {
              frm.set_value(field, fieldsToUpdate[field]);
              frm.refresh_field(field); // Refresh to reflect the change immediately
            }
          }
        }
        frappe.msgprint("Cost Calculated 🤑🎉");
        frm.refresh(); // Refresh the form to fetch updated values
        enable_save_button(frm); // Re-enable the save button
      },
    });
  },
  cash_inflow(frm) {
    if (total_cash_inflow !== -1) {
      frappe.msgprint(
        __(`
        Total Cash Margin for the batch size of <b>${frm.doc.batch_size}</b> is: <b>${total_cash_inflow} ₹</b> derived from
        RM PM Cost, Testing Charges, DPCO, Profit Margin, and Miscellaneous Charges.💰
        `)
      );
    } else {
      frappe.msgprint(
        __(`
          Please recalculate the cost
        `)
      );
    }
  },
  clear(frm) {
    frm.set_value("process_loss_rm_", 0);
    frm.set_value("process_loss_pm_", 0);
    frm.set_value("process_loss_cost", 0);
    frm.set_value("testing_charges_rm", 0);
    frm.set_value("testing_charges_pm", 0);
    frm.set_value("testing_charges_finished_goods", 0);
    frm.set_value("rubber_stereos", 0);
    frm.set_value("foil_printing_artwork_block_and_film_making", 0);
    frm.set_value("development_charges", 0);
    frm.set_value("dpco_conversion_cost", 0);
    frm.set_value("profit_margin_", 0);
    frm.set_value("profit_margin_rs", 0);
    frm.set_value("apply_profit_margin", 0);
    frm.set_value("total_cost_after_process_loss", frm.doc.total_material_cost);
    frm.set_value("total_before_profit_margin", frm.doc.total_material_cost);
    frm.set_value("net_total", frm.doc.total_material_cost);
    frm.set_value("cost_per_unit", cost_per_unit);
    frm.set_value("cost_per", cost_per_);
    frappe.msgprint("Cleared! 🤙");
  },
});

// Function to disable the save button and add a tooltip
function disable_save_button_with_tooltip(frm) {
  const saveButton = document.querySelector('.btn-primary[data-label="Save"]');
  if (saveButton) {
    saveButton.disabled = true; // Disable the button
    saveButton.style.opacity = "0.6"; // Visual indication of being disabled
    saveButton.title = 'Save is disabled, "Calculate Cost" to enable it.'; // Tooltip message
  }
}

// Function to enable the save button and remove the tooltip
function enable_save_button(frm) {
  const saveButton = document.querySelector('.btn-primary[data-label="Save"]');
  if (saveButton) {
    saveButton.disabled = false; // Re-enable the button
    saveButton.style.opacity = "1"; // Restore original style
    saveButton.title = ""; // Remove the tooltip
  }
}

//TODO: make dpco a data field - done
//TODO: change unit label dynamically and move it below materials summary - done
//TODO: label claim dt new, should be a child table in cost sheet pulled from BOM - done
//TODO: for label claim - done
/**
 * Each tablets contains
 * and table below with item, strength, uom
 */
//TODO: make all rows read only except check box in pm and rm table, calculate avg weight - done
//TODO: average weight if type of forumlation is tablets or capsules else fill weight / fill volume will be selected - done
//TODO: create link fields for others in product details - done
//TODO: add checkbox to allow production BOM in cost sheet also and retrieve it, have to change the get query condition based on this in main frappe call - done
//TODO: actual earnings to company calculation shown with fields and values - can we show it in a table as key values and total? - done
//TODO: good to have is a clear button which clears the cost section fields, subtract the values in Toatal fields and reset entry fields to 0 - done
//TODO: form validation client side to be added for manual entry fields - done
//TODO: recalculate cost counter which increases if dependant fields are changed and clears on each button click to get latest cost - on_save - done
//---------------------------------------------------

//TODOs: for future enhancements v2
//TODO: CCPC list and group dt to be created for DPCO conversion factor calculation
//TODO: future DPCO - rm and pm separate
//TODO: Add on - client script to BOM doctype with set_query filters
// if custom_packing_material_bom = "Yes" then only Items with PM should come in dropdown
// if custom_packing_material_bom = "No" then only Items with RM, "Active"  should come in dropdown
// else by default only RM, PM, Active should come if custom_packing_material_bom is not selected ( initial form load )
//TODO: need script to add freight cost to amount in BOM dt row-wise
//TODO: highlight the missing mandatory field in the form for better ux
//TODO: Average wt conversion factor to change based on item level uom to mg
