app_name = "phoenix_erpnext"
app_title = "Phoenix Erpnext"
app_publisher = "Navin R C"
app_description = "Customizations for Phoenix Erpnext"
app_email = "navinrc98@gmail.com"
app_license = "mit"

fixtures = [
    {
        "doctype": "Custom Field",
        "filters": [
            [
                "dt",
                "in",
                [
                    "BOM",
                    "BOM Item",
                    "BOM Operation",
                    "Item",
                    "Item Group",
                    "Manufacturer",
                    "Supplier",
                    "Address",
                    "Item Manufacturer",
                    "Purchase Order",
                    "Purchase Order Item",
                    "Purchase Receipt",
                    "Purchase Receipt Item",
                    "Purchase Invoice",
                    "Quality Inspection",
                    "Item Quality Inspection Parameter",
                    "Quality Inspection Reading",
                    "Quality Inspection Parameter",
                    "Quality Inspection Parameter Group",
                    "Control Number",
                    "Sales Order",
                    "Sales Order Item",
                    "Sales Invoice",
                    "Sales Invoice Item",
                    "Work Order",
                    "Work Order Item",
                    "Stock Entry",
                    "Stock Entry Detail",
                    "Delivery Note ",
                    "Pick List",
                    "Delivery Note Item",
                    "Packing Slip Item",
                    "Packing Slip",
                    "Company",
                    "Job Card",
                    "Warehouse",
                    "Material Request",
                    "Workstation",
                    "Production Plan",
                    "Item Price",
                    "Batch",
                ],
            ]
        ],
    },
    {
        "doctype": "Client Script",
        "filters": [
            [
                "dt",
                "in",
                [
                    "BOM",
                    "Item",
                    "Item Manufacturer",
                    "Purchase Order",
                    "Quality Inspection",
                    "Purchase Receipt",
                    "Item Group",
                ],
            ]
        ],
    },
    {
        "doctype": "Property Setter",
        "filters": [
            [
                "doc_type",
                "in",
                [
                    "BOM",
                    "BOM Item",
                    "BOM Operation",
                    "Cost Sheet",
                    "Item",
                    "Item Group Counter",
                    "Item Group",
                    "Manufacturer",
                    "Item Manufacturer",
                    "Purchase Order",
                    "Purchase Order Item",
                    "Address",
                    "Supplier",
                    "Quality Inspection",
                    "Item Quality Inspection Parameter",
                    "Quality Inspection Reading",
                    "Quality Inspection Parameter",
                    "Quality Inspection Parameter Group",
                    "Purchase Invoice",
                    "Purchase Receipt",
                    "Purchase Receipt Item",
                    "Control Number",
                    "Sales Order",
                    "Sales Order Item",
                    "Sales Invoice",
                    "Sales Invoice Item",
                    "Work Order",
                    "Work Order Item",
                    "Stock Entry",
                    "Stock Entry Detail",
                    "Delivery Note ",
                    "Pick List",
                    "Delivery Note Item",
                    "Packing Slip Item",
                    "Packing Slip",
                    "Company",
                    "Job Card",
                    "Warehouse",
                    "Material Request",
                    "Workstation",
                    "Production Plan",
                    "Item Price",
                    "Batch",
                ],
            ]
        ],
    },
    {
        "doctype": "Server Script",
        "filters": [
            ["reference_doctype", "in", ["BOM", "Manufacturer", "Quality Inspection"]]
        ],
    },
    {"doctype": "Label Contains"},  # Ensure these are custom Doctypes
    {"doctype": "Type Of Pack"},
    {"doctype": "Type Of Formulation"},
    {"doctype": "Pack Style"},
    {"doctype": "Port"},
    {
        "doctype": "Notification",
        "filters": [
            [
                "document_type",
                "in",
                [
                    "Purchase Receipt",
                    "Purchase Invoice",
                    "Purchase Order",
                    "Sales order",
                ],
            ]
        ],
    },
    {
        "doctype": "Workflow",
        "filters": [
            [
                "name",
                "in",
                [
                    "PO Approval V1",
                    "Purchase invoice Approval V1",  # disabled
                    "Purchase Receipt Approval V1",  # disabled
                    "Purchase invoice Approval V2",  # disabled
                    "Purchase Receipt Approval V2",  # disabled
                    "Purchase Receipt Approval V3",  # disabled
                    "Purchase Receipt Approval V4",  # disabled
                    "Purchase Receipt Approval V5",  # disabled
                    "Purchase Receipt Approval V6",
                    "Purchase invoice Approval V3",
                    "SO Approval V1",
                    "Stock Entry V1",  # disabled
                    "Preshipment Workflow V1",  # disabled
                    "Stock Entry V2",
                    "BOM Approval V1",
                ],
            ]
        ],
    },
    {
        "doctype": "Workflow Action Master",
    },
    {
        "doctype": "Print Format",
        "filters": [
            [
                "name",
                "in",
                ["PO Print Format V3", "RM/PM COA V2", "Debit Note V2"],
            ]
        ],
    },
    {
        "doctype": "Workflow State",
    },
    {
        "doctype": "Role",
    },
    {"doctype": "Address Template"},
    {"doctype": "Stock Entry Type"},
    # {"doctype": "Item Group"}
]

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "phoenix_erpnext",
# 		"logo": "/assets/phoenix_erpnext/logo.png",
# 		"title": "Phoenix Erpnext",
# 		"route": "/phoenix_erpnext",
# 		"has_permission": "phoenix_erpnext.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/phoenix_erpnext/css/phoenix_erpnext.css"
# app_include_js = "/assets/phoenix_erpnext/js/phoenix_erpnext.js"

# include js, css files in header of web template
# web_include_css = "/assets/phoenix_erpnext/css/phoenix_erpnext.css"
# web_include_js = "/assets/phoenix_erpnext/js/phoenix_erpnext.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "phoenix_erpnext/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
    # "Purchase Receipt": "public/js/purchase_receipt_item.js", migrated to new folder
    # "Quality Inspection": "public/js/quality_inspection.js", migrated to new folder
    # "Purchase Invoice": "public/js/purchase_invoice.js", migrated to new folder
    "Sales Order": "phoenix_erpnext/client_scripts/sales_order.js",
    "Work Order": "phoenix_erpnext/client_scripts/work_order.js",
    "Stock Entry": "phoenix_erpnext/client_scripts/stock_entry.js",
    "Delivery Note": "phoenix_erpnext/client_scripts/delivery_note.js",
    "Sales Invoice": "phoenix_erpnext/client_scripts/sales_invoice.js",
    "BOM": "phoenix_erpnext/client_scripts/bom.js",
    "Job Card": "phoenix_erpnext/client_scripts/job_card.js",
    "Packing Slip": "phoenix_erpnext/client_scripts/packing_slip.js",
    "Production Plan": "phoenix_erpnext/client_scripts/production_plan.js",
    "Quality Inspection": "phoenix_erpnext/client_scripts/quality_inspection.js",
    "Purchase Receipt": "phoenix_erpnext/client_scripts/purchase_receipt.js",
    "Purchase Order": "phoenix_erpnext/client_scripts/purchase_order.js",
    "Purchase Invoice": "phoenix_erpnext/client_scripts/purchase_invoice.js",
    "Material Request": "phoenix_erpnext/client_scripts/material_request.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "phoenix_erpnext/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "phoenix_erpnext.utils.jinja_methods",
# 	"filters": "phoenix_erpnext.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "phoenix_erpnext.install.before_install"
# after_install = "phoenix_erpnext.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "phoenix_erpnext.uninstall.before_uninstall"
# after_uninstall = "phoenix_erpnext.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "phoenix_erpnext.utils.before_app_install"
# after_app_install = "phoenix_erpnext.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "phoenix_erpnext.utils.before_app_uninstall"
# after_app_uninstall = "phoenix_erpnext.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "phoenix_erpnext.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
    "Purchase Receipt": "phoenix_erpnext.phoenix_erpnext.overrides.purchase_receipt.CustomPurchaseReceipt"
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
    "Quality Inspection": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_qi_naming_series"
    },
    "Work Order": {
        "before_save": "phoenix_erpnext.phoenix_erpnext.custom.work_order.fetch_fields_from_sales_order_item",
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_wo_naming_series",
        "on_change": "phoenix_erpnext.phoenix_erpnext.custom.work_order.on_change",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.work_order.before_insert",
    },
    "Packing Slip": {
        "on_submit": "phoenix_erpnext.phoenix_erpnext.custom.packing_slip.on_submit",
        "on_cancel": "phoenix_erpnext.phoenix_erpnext.custom.packing_slip.on_cancel",
    },
    "Sales Order": {
        "on_update": "phoenix_erpnext.phoenix_erpnext.custom.sales_order.on_update",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.sales_order.before_insert",
        "on_submit": "phoenix_erpnext.phoenix_erpnext.custom.sales_order.on_submit",
    },
    "Stock Entry": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_se_naming_series",
        "on_update": "phoenix_erpnext.phoenix_erpnext.custom.stock_entry.on_update",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.stock_entry.before_insert",
        "before_validate": "phoenix_erpnext.phoenix_erpnext.custom.stock_entry.before_validate",
        "on_submit": "phoenix_erpnext.phoenix_erpnext.custom.stock_entry.on_submit",
        "on_cancel": "phoenix_erpnext.phoenix_erpnext.custom.stock_entry.on_cancel",
    },
    "Material Request": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_mr_naming_series",
        "on_change": "phoenix_erpnext.phoenix_erpnext.custom.material_request.on_change",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.material_request.before_insert",
    },
    "Sales Invoice": {
        "on_update": "phoenix_erpnext.phoenix_erpnext.custom.sales_invoice.on_update",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.sales_invoice.before_insert",
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_si_naming_series",
    },
    "BOM": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_bom_naming_series",
        "on_update": "phoenix_erpnext.phoenix_erpnext.custom.bom.on_update",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.bom.before_insert",
    },
    "Job Card": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_jc_naming_series"
    },
    "Pick List": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_pl_naming_series"
    },
    "Production Plan": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_pp_naming_series",
        "on_update": "phoenix_erpnext.phoenix_erpnext.custom.production_plan.on_update",
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.production_plan.before_insert",
    },
    "Delivery Note": {
        "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_dn_naming_series"
    },
    "Purchase Receipt": {
        "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.purchase_receipt.before_insert",
        "on_update": "phoenix_erpnext.phoenix_erpnext.custom.purchase_receipt.on_update",
    },
    # "Batch": {
    #     "autoname": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.set_batch_naming_series",
    # },#! revert batch naming by item - batch id as its causing complications in link fields
    #  "Delivery Note": {
    #     "on_update": "phoenix_erpnext.phoenix_erpnext.custom.delivery_note.on_update",
    #     "before_insert": "phoenix_erpnext.phoenix_erpnext.custom.delivery_note.before_insert",
    #     "validate": "phoenix_erpnext.phoenix_erpnext.custom.delivery_note.validate"
    # },
    # "Purchase Order": {
    #     "validate": "phoenix_erpnext.phoenix_erpnext.custom.custom_methods.purchase_order_set_taxes_and_totals"
    # }
    # "*": {
    # 	"on_update": "method",
    # 	"on_cancel": "method",
    # 	"on_trash": "method"
    # }
}

# Scheduled Tasks
# ---------------

scheduler_events = {
    # "all": [
    # 	"phoenix_erpnext.tasks.all"
    # ],
    # "daily": [
    # 	"phoenix_erpnext.tasks.daily"
    # ],
    # "hourly": [
    # 	"phoenix_erpnext.tasks.hourly"
    # ],
    # "weekly": [
    # 	"phoenix_erpnext.tasks.weekly"
    # ],
    # "monthly": [
    # 	"phoenix_erpnext.tasks.monthly"
    # ],
    "daily_long": [
        "phoenix_erpnext.phoenix_erpnext.custom.work_order.notify_returnable_work_orders"
    ],
    #     "cron": {"*/2 * * * *": ["phoenix_erpnext.phoenix_erpnext.custom.work_order.notify_returnable_work_orders"]},
}

# Testing
# -------

# before_tests = "phoenix_erpnext.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "phoenix_erpnext.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "phoenix_erpnext.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["phoenix_erpnext.utils.before_request"]
# after_request = ["phoenix_erpnext.utils.after_request"]

# Job Events
# ----------
# before_job = ["phoenix_erpnext.utils.before_job"]
# after_job = ["phoenix_erpnext.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"phoenix_erpnext.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }
