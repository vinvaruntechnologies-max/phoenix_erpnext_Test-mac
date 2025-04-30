// Global map for cost center to billing address
const cost_center_map = {
  "Assam - PBPL": "PBPL - Assam-Billing",
  "Puducherry - PBPL": "PBPL - Pondy-Billing",
  "Assam - PL": "PHOENIX LABORATORIES - Assam-Billing",
};

frappe.ui.form.on("Sales Order", {
  //* can put the common logic similar to india compliance app and reuse in diff sales transactions for tax recalc if needed
  //* create utils for all sales transactions for item table to have only FG in refresh event type script
  cost_center: async function (frm) {
    await load_taxes(frm);
  },
  company: async function (frm) {
    frm.set_value("cost_center", "");
    clear_taxes(frm);
  },
  customer: async function (frm) {
    if (frm.doc.gst_category === "Overseas")
      frm.set_value("custom_domestic_or_export", "Export");
    else frm.set_value("custom_domestic_or_export", "Domestic");
    frm.set_value("cost_center", "");
    clear_taxes(frm);
  },
  customer_address: async function (frm) {
    await load_taxes(frm);
  },
  gst_category: function (frm) {
    if (frm.doc.gst_category === "Overseas")
      frm.set_value("custom_domestic_or_export", "Export");
    else frm.set_value("custom_domestic_or_export", "Domestic");
  },
  is_export_with_gst: async function (frm) {
    if (frm.doc.is_export_with_gst && frm.doc.cost_center)
      await load_taxes(frm);
    else clear_taxes(frm);
  },

  custom_update_mrp: function (frm) {
    refresh_all_mrp(frm);
  },
});

async function load_taxes(frm) {
  const { customer, cost_center, customer_address, gst_category } = frm.doc;
  if (!customer || !cost_center) return;

  clear_taxes(frm);
  frm.set_value("tax_category", "");
  frm.set_value("dispatch_address_name", "");
  frm.set_value("company_address", "");

  const billing_address_name = cost_center_map[cost_center];
  if (!billing_address_name) return;

  try {
    const company_address = await get_address(billing_address_name);
    frm.set_value("company_address", company_address.name);
    if (!frm.doc.dispatch_address_name) {
      frm.set_value("dispatch_address_name", company_address.name);
    }

    if (!customer_address) {
      frappe.throw({
        title: "Missing Address",
        message: __(
          "Customer address not found. Please add address and try again."
        ),
      });
    }

    if (!frm.doc.shipping_address_name) {
      frm.set_value("shipping_address_name", customer_address);
    }

    const customer_addr = await get_address(customer_address);
    const gst_state_customer = customer_addr.gst_state_number;
    const gst_state_company = company_address.gst_state_number;

    if (gst_category === "Registered Regular") {
      //* Always reverse charge is not applicable in Sales cycle
      select_tax_template(
        frm,
        gst_state_customer,
        gst_state_company,
        cost_center,
        false // isReverseCharge
      );
    } else if (gst_category === "Unregistered") {
      frappe.throw({
        title: "Invalid GST Category",
        message: __(
          "Unregistered customer GST category. Update in address and reselect Cost Center."
        ),
        indicator: "red",
      });
    } else if (gst_category === "Overseas") {
      select_tax_template(
        frm,
        "96-Other Countries",
        gst_state_company,
        cost_center,
        false // isReverseCharge
      );
    } else {
      frappe.msgprint({
        title: "GST Category Not Handled",
        message: __(
          "GST category in customer address is not supported. Contact support."
        ),
        indicator: "blue",
      });
    }
  } catch (err) {
    console.error("GST Template Selection Error:", err);
    frappe.msgprint(
      "Failed to select GST tax template. Please try again / contact support"
    );
  }
}

function select_tax_template(
  frm,
  customer_gst_state,
  company_gst_state,
  cost_center,
  isReverseCharge
) {
  if (!customer_gst_state || !company_gst_state) return;

  let tax_template = "";
  let tax_category = "";

  const isInState = customer_gst_state === company_gst_state;
  const prefix = isInState ? "In-state" : "Out-state";
  const rcm_prefix = isReverseCharge ? "RCM " : "";

  if (cost_center === "Assam - PL") {
    tax_template = `Output GST ${rcm_prefix}${prefix} - PL`;
    tax_category = `${isReverseCharge ? "Reverse Charge " : ""}${prefix} - PL`;
  } else if (cost_center === "Puducherry - PBPL") {
    tax_template = `Output GST ${rcm_prefix}${prefix} Pondy - PBPL`;
    tax_category = `${
      isReverseCharge ? "Reverse Charge " : ""
    }${prefix} Pondy - PBPL`;
  } else {
    tax_template = `Output GST ${rcm_prefix}${prefix} Assam - PBPL`;
    tax_category = `${
      isReverseCharge ? "Reverse Charge " : ""
    }${prefix} Assam - PBPL`;
  }

  frm.set_value("tax_category", tax_category);
  frm.set_value("taxes_and_charges", tax_template);
}

function clear_taxes(frm) {
  if (!frm.doc.customer) return;

  frm.set_value("tax_category", "");
  frm.set_value("taxes_and_charges", "");
  frm.set_value("taxes", []);
  frm.set_value("total_taxes_and_charges", "");
}

// Utility to fetch GST state number from address name
async function get_address(address_name) {
  const res = await frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Address",
      filters: { name: address_name },
      fields: ["name", "state", "gst_state_number"],
    },
  });

  if (res && res.message && res.message.length > 0) {
    return res.message[0];
  } else {
    throw `Address ${address_name} not found or missing GST details.`;
  }
}

//* mrp update
// frappe.ui.form.on("Sales Order Item", {
//   item_code: async function (frm, cdt, cdn) {
//     let row = frappe.get_doc(cdt, cdn);
//     if (!row.item_code) return;

//     await wait_for_uom_and_fetch(frm, row);
//   },
// });

// // This function waits for UOM to be fetched and then calls fetch_mrp
// async function wait_for_uom_and_fetch(frm, row) {
//   let attempts = 0;

//   while (!row.uom && attempts < 10) {
//     // Try maximum 10 times
//     await frappe.utils.sleep(100); // Wait 100ms
//     attempts++;
//   }

//   fetch_mrp_for_row(frm, row);
// }

// function fetch_mrp_for_row(frm, row) {
//   if (!row.item_code) return;

//   console.log("row snapshot", JSON.parse(JSON.stringify(row)));
//   console.log("uom", row.uom, row.item_code, row.stock_uom);

//   const args = {
//     price_list: frm.doc.selling_price_list,
//     customer: frm.doc.customer,
//     batch_no: row.batch_no,
//     uom: row.uom,
//     transaction_date: frm.doc.transaction_date,
//   };

//   console.log("args", args);

//   frappe.call({
//     method: "phoenix_erpnext.phoenix_erpnext.utils.mrp_utils.fetch_mrp",
//     args: { args, item_code: row.item_code },
//     freeze: true,
//     callback: function (r) {
//       if (r.message) {
//         frappe.model.set_value(
//           row.doctype,
//           row.name,
//           "custom_mrp",
//           r.message.custom_mrp
//         );
//       }
//     },
//   });
// }

// function refresh_all_mrp(frm) {
//   frm.doc.items.forEach((row) => {
//     fetch_mrp_for_row(frm, row);
//   });
// }

//* mrp update
frappe.ui.form.on("Sales Order Item", {
  item_code: function (frm, cdt, cdn) {
    //let row = locals[cdt][cdn];
    let row = frappe.get_doc(cdt, cdn);
    if (!row.item_code) return;

    // setTimeout(() => {
    //   fetch_mrp_for_row(frm, row);
    // }, 300); // 300ms wait for ERPNext to finish fetching UOM
    setTimeout(() => {
      if (!row.uom) {
        // Retry once after another 200ms if uom still not loaded
        setTimeout(() => {
          fetch_mrp_for_row(frm, row);
        }, 200);
      } else {
        fetch_mrp_for_row(frm, row);
      }
    }, 300); // Initial 300ms wait
  },
  // !observe how rate changes and enable below
  // customer: function(frm) {
  //     refresh_all_mrp(frm);
  // },
  // price_list: function(frm) {
  //     refresh_all_mrp(frm);
  // }
});

function fetch_mrp_for_row(frm, row) {
  if (!row.item_code) return;
  const args = {
    price_list: frm.doc.selling_price_list,
    customer: frm.doc.customer,
    batch_no: row.batch_no,
    uom: row.uom,
    transaction_date: frm.doc.transaction_date,
  };

  frappe.call({
    method: "phoenix_erpnext.phoenix_erpnext.utils.mrp_utils.fetch_mrp",
    args: { args, item_code: row.item_code },
    freeze: true,
    callback: function (r) {
      if (r.message) {
        frappe.model.set_value(
          row.doctype,
          row.name,
          "custom_mrp",
          r.message.custom_mrp
        );
      }
    },
  });
}

function refresh_all_mrp(frm) {
  frm.doc.items.forEach((row) => {
    fetch_mrp_for_row(frm, row);
  });
}
