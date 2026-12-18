# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

#==============================================================================
# Menu:
#   Name: Warehouse(menu_stock_root)
#   Father:
#   Action:
#   Description: Contain the menus of the functionalists for management of Warehouse.
#
# Menu:
#   Name: Stock Operations(menu_stock_warehouse_mgmt)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the functionalists for management of
#                   stock operation.
#
# Menu:
#   Name: Pickings(menu_action_picking_tree)
#   Father: Stock Operations(menu_stock_warehouse_mgmt)
#   Action: action_picking_tree
#   Description: Menu that show  the tree view with the list
#                of Pickings.
#
# Menu:
#   Name: Traceability(menu_traceability)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the functionalists for management of
#                   traceability.
#
# Menu:
#   Name: Production Lots(menu_action_production_lot_form)
#   Father: Traceability(menu_traceability)
#   Action: action_production_lot_form
#   Description: Menu that show  the tree view with the list
#                of Production Lots.
#
# Menu:
#   Name: Packs(menu_action_tracking_form)
#   Father: Traceability(menu_traceability)
#   Action: action_tracking_form
#   Description: Menu that show  the tree view with the list
#                of Packs.
#
# Menu:
#   Name: Inventory Control(menu_stock_inventory_control)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the functionalists for management of
#                   inventory control.
#
# Menu:
#   Name: Location Structure(menu_action_location_tree)
#   Father: Inventory Control(menu_stock_inventory_control)
#   Action: action_location_tree
#   Description: Menu that show  the tree view with the list
#                of Location Structure.
#
# Menu:
#   Name: Physical Inventories(menu_action_inventory_form)
#   Father: Inventory Control(menu_stock_inventory_control)
#   Action: action_inventory_form
#   Description: Menu that show  the tree view with the list
#                of Physical Inventories.
#
# Menu:
#   Name: Accounting Processing(menu_stock_accounting_processing)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the functionalists for management of
#                   Accounting Processing.
#
# Menu:
#   Name: Close Initial Loading...(menu_stock_accounting_processing_close_initial_loading)
#   Father: Accounting Processing(menu_stock_accounting_processing)
#   Action: action_stock_close_initial_loading
#   Description: Action showing a wizard that allows you to close
#                  the initial load.
#
# Menu:
#   Name: Products(menu_stock_product)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the functionalists for management of
#                   Products.
#
# Menu:
#   Name: Products by Category(menu_product_by_category_stock_form)
#   Father: Products(menu_stock_product)
#   Action: product_category_action
#   Description: Menu that show  the tree view with the list
#                of Products by category.
#
# Menu:
#   Name: Products(menu_stock_products_menu)
#   Father: Products(menu_stock_product)
#   Action: product_normal_action
#   Description: Menu that show  the tree view with the list
#                of Products.
#
# Menu:
#   Name: Reporting(next_id_61)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the reports.
#
#
# Menu:
#   Name: Dashboard(menu_dashboard_stock)
#   Father: Reporting(next_id_61)
#   Action:
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   Dashboard.
#
# Menu:
#   Name: Warehouse Dashboard(menu_board_warehouse)
#   Father: Dashboard(menu_dashboard_stock)
#   Action: open_board_warehouse
#   Description:  Menu that belong  to Warehouse Dashboard, contain the view
#                that show the Warehouse Dashboard.
#
# Menu:
#   Name: Last Product Inventories(menu_report_stock_line_date)
#   Father: Reporting(next_id_61)
#   Action: action_stock_line_date
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   report of Last Product Inventories.
#
# Menu:
#   Name: Moves Analysis(menu_action_stock_move_report)
#   Father: Reporting(next_id_61)
#   Action: action_stock_move_report
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   report of Moves Analysis.
#
# Menu:
#   Name: Inventory Analysis(menu_action_stock_inventory_report)
#   Father: Reporting(next_id_61)
#   Action: action_stock_inventory_report
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   report of Inventory Analysis.
#
# Menu:
#   Name: Slow Move Inventories(menu_action_stock_slow_move_report)
#   Father: Reporting(next_id_61)
#   Action: action_stock_slow_move_report
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   report of Slow Move Inventories.
#
# Menu:
#   Name: Active Products Stock Moves(menu_action_active_product_moves_report)
#   Father: Reporting(next_id_61)
#   Action: action_active_product_moves
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   report of Active Products Stock Moves.
#
# Menu:
#   Name: Account Daily Control(menu_action_account_daily_control_report)
#   Father: Reporting(next_id_61)
#   Action: action_account_daily_control
#   Description: Menu that belong  to Reporting of Warehouse, contain the
#                   report of Account Daily Control.
#
# Menu:
#   Name: Configuration(menu_stock_configuration)
#   Father: Warehouse(menu_stock_root)
#   Action:
#   Description: Menu that belong  to Warehouse, contain the configurations.
#
#
# Menu:
#   Name: Warehouse Management(menu_warehouse_config)
#   Father: Configuration(menu_stock_configuration)
#   Action:
#   Description: Menu that belong  to Configuration, contain the
#                   Warehouse Management.
#
# Menu:
#   Name: Move Types(df_stock_move_type_item_menu)
#   Father: Warehouse Management(menu_warehouse_config)
#   Action: df_action_stock_move_type_form
#   Description:  Menu that show  the tree view with the list
#                of Move Types.
#
# Menu:
#   Name: Stock Locations(menu_action_location_form)
#   Father: Warehouse Management(menu_warehouse_config)
#   Action: action_location_form
#   Description:  Menu that show  the tree view with the list
#                of Stock Locations.
#
# Menu:
#   Name: Warehouses(menu_action_warehouse_form)
#   Father: Warehouse Management(menu_warehouse_config)
#   Action: action_warehouse_form
#   Description:  Menu that show  the tree view with the list
#                of Warehouse.
#
# Menu:
#   Name: Products(menu_product_in_config_stock)
#   Father: Configuration(menu_stock_configuration)
#   Action:
#   Description: Menu that belong  to Warehouse Management, contain the
#                   configurations of Products.
#
# Menu:
#   Name: Products Categories(menu_product_category_config_stock)
#   Father: Products(menu_product_in_config_stock)
#   Action: product_category_action_form
#   Description: Menu that show  the tree view with the list
#                of Products Categories.
#
# Menu:
#   Name: Units of Measure(menu_stock_unit_measure_stock)
#   Father: Products(menu_product_in_config_stock)
#   Action:
#   Description: Menu that belong  to Products, contain the
#                   configurations of Units of Measure.
#
# Menu:
#   Name: Uom Categories(menu_stock_uom_categ_form_action)
#   Father: Units of Measure(menu_stock_unit_measure_stock)
#   Action: product_uom_categ_form_action
#   Description: Menu that show  the tree view with the list
#                of Uom Categories.
#
# Menu:
#   Name: Units of Measure(menu_stock_uom_form_action)
#   Father: Units of Measure(menu_stock_unit_measure_stock)
#   Action: product_uom_form_action
#   Description: Menu that show  the tree view with the list
#                of Units of Measure.
#
# Menu:
#   Name: Packagings(menu_product_packaging_stock_action)
#   Father: Products(menu_product_in_config_stock)
#   Action: product_ul_form_action
#   Description: Menu that show  the tree view with the list
#                of Packaging.
#
# Menu:
#   Name: Report Settings(df_stock_report_setting_item_menu)
#   Father: Configuration(menu_stock_configuration)
#   Action:
#   Description: Menu that belong  to Configuration, contain the
#                   Report Settings.
#
# Menu:
#   Name: Slow Move Inventories(menu_stock_slow_move_config)
#   Father: Report Settings(df_stock_report_setting_item_menu)
#   Action: action_stock_slow_move_report_config
#   Description: Menu that show the tree view with the list
#                of Slow Move Inventories.
#
# Actions:
#   Action:
#     Name: action_picking_tree
#     Type: ir.actions.act_window
#     Description: Action shows a list of the picking also shows the form view
#                  of the picking.
#     Model: stock.picking
#
#   Action:
#     Name: action_production_lot_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the production lot also shows the form view
#                  of the production lot.
#     Model: stock.production.lot
#
#   Action:
#     Name: action_tracking_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the packs also shows the form view
#                  of the pack.
#     Model: stock.tracking
#
#   Action:
#     Name: action_location_tree
#     Type: ir.actions.act_window
#     Description: Action shows a list of the location structure also shows the form view
#                  of the location.
#     Model: stock.location
#
#   Action:
#     Name: action_inventory_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the inventories also shows the form view
#                  of the inventory.
#     Model: stock.inventory
#
#   Action:
#     Name: action_stock_close_initial_loading
#     Type: ir.actions.act_window
#     Description: Action showing a wizard that allows you to close
#                  the initial load.
#     Model: df.stock.close.initial.loading
#
#   Action:
#     Name: product_category_action
#     Type: ir.actions.act_window
#     Description: Action shows a list of the product categories.
#     Model: product.category
#
#   Action:
#     Name: product_normal_action
#     Type: ir.actions.act_window
#     Description: Action shows a list of the products also shows the form view
#                  of the product.
#     Model: product.product
#
#   Action:
#     Name: open_board_warehouse
#     Type: ir.actions.act_window
#     Description: Action shows a warehouse dashboard.
#     Model: board.board
#
#   Action:
#     Name: action_stock_line_date
#     Type: ir.actions.act_window
#     Description: Action shows a report of last product inventories.
#     Model: report.stock.lines.date
#
#   Action:
#     Name: action_stock_move_report
#     Type: ir.actions.act_window
#     Description: Action shows a report of moves analysis.
#     Model: report.stock.move
#
#   Action:
#     Name: action_stock_inventory_report
#     Type: ir.actions.act_window
#     Description: Action shows a report of inventory analysis.
#     Model: report.stock.inventory
#
#   Action:
#     Name: action_stock_slow_move_report
#     Type: ir.actions.act_window
#     Description: Action shows a report of slow move inventory.
#     Model: df.stock.slow.move.report
#
#   Action:
#     Name: action_active_product_moves
#     Type: ir.actions.act_window
#     Description: Action shows a report of active products stock moves.
#     Model: product.product
#
#   Action:
#     Name: action_account_daily_control
#     Type: ir.actions.act_window
#     Description: Action shows a report of account daily control.
#     Model: account.account
#
#   Action:
#     Name: df_action_stock_move_type_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the stock move types also shows the form view
#                  of the stock move type.
#     Model: df.stock.move.type
#
#   Action:
#     Name: action_location_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the locations also shows the form view
#                  of the location.
#     Model: stock.location
#
#   Action:
#     Name: action_warehouse_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the warehouses also shows the form view
#                  of the warehouse.
#     Model: stock.warehouse
#
#   Action:
#     Name: product_category_action_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the product categories also shows the form view
#                  of the product category.
#     Model: product.category
#
#   Action:
#     Name: product_uom_categ_form_action
#     Type: ir.actions.act_window
#     Description: Action shows a list of the uom categories also shows the form view
#                  of the uom category.
#     Model: product.uom.categ
#
#   Action:
#     Name: product_uom_form_action
#     Type: ir.actions.act_window
#     Description: Action shows a list of the uom also shows the form view
#                  of the uom.
#     Model: product.uom
#
#   Action:
#     Name: product_ul_form_action
#     Type: ir.actions.act_window
#     Description: Action shows a list of the packagings also shows the form view
#                  of the packaging.
#     Model: product.ul
#
#   Action:
#     Name: action_stock_slow_move_report_config
#     Type: ir.actions.act_window
#     Description: Action shows a list of the configuration of slow move report also shows the form view
#                  of the slow move report configuration.
#     Model: df.stock.slow.move.report.config
#
# Security Roles:
#   Rol:
#     Name: User - Read, Write, Create, Unlink
#     Purpose: Users with this role have Read, Write, Create, Unlink in the Warehouse.
#
#     Access Control List:
#                           stock.picking : Read, Create, Write, Unlink
#                           stock.move : Read, Create, Write, Unlink
#                           stock.production.lot : Read
#                           stock.tracking : Read, Create, Write, Unlink
#                           stock.location : Read, Create, Write, Unlink
#                           stock.inventory : Read, Create, Write, Unlink
#                           df.stock.close.initial.loading
#                           product.category : Read
#                           product.product : Read, Create, Write, Unlink
#                           board.board : Read
#                           report.stock.lines.date : Read
#                           report.stock.move : Read
#                           report.stock.inventory : Read
#                           df.stock.slow.move.report : Read
#                           df.stock.move.type : Read
#                           stock.location : Read
#                           stock.warehouse : Read
#                           product.uom.categ : Read
#                           product.uom : Read
#                           product.ul : Read
#                           df.stock.slow.move.report.config : Read
#
#   Rol:
#     Manager: Warehouse Manager
#     Purpose: Users with this role have permission to read, create, write and unlink.
#
#     Access Control List:
#                           stock.picking : Read, Create, Write, Unlink
#                           stock.move : Read, Create, Write, Unlink
#                           stock.production.lot : Read, Create, Write, Unlink
#                           stock.tracking : Read, Create, Write, Unlink
#                           stock.location : Read, Create, Write, Unlink
#                           stock.inventory : Read, Create, Write, Unlink
#                           df.stock.close.initial.loading : Read, Create, Write, Unlink
#                           product.category : Read, Create, Write, Unlink
#                           product.product : Read, Create, Write, Unlink
#                           board.board : Read
#                           report.stock.lines.date : Read
#                           report.stock.move : Read
#                           report.stock.inventory : Read
#                           df.stock.slow.move.report : Read
#                           df.stock.move.type : Read, Create, Write, Unlink
#                           stock.location : Read, Create, Write, Unlink
#                           stock.warehouse : Read, Create, Write, Unlink
#                           product.uom.categ : Read, Create, Write, Unlink
#                           product.uom : Read, Create, Write, Unlink
#                           product.ul : Read, Create, Write, Unlink
#                           df.stock.slow.move.report.config : Read, Create, Write, Unlink
#
#==============================================================================


{
    'name': 'Stock and Warehouse Management',
    'version': '1.0',
    'author': 'Desoft VCL',
    'category': 'Warehouse Management',
    'complexity': 'normal',
    "website": "http://www.desoft.cu",
    "depends": ['df_hr_base', 'df_base', 'df_base_web', 'stock', 'df_invoice'],
    'images': ['images/df_stock.png', 'images/df_stock-hover.png'],
    "description": """ ERP enterprise solutions application on Cuba perspective """,
    "init_xml": [                 
                 'data/df_stock_sequence.xml',
                 'data/df_stock_data.xml',
                 'data/df_stock_data_update.xml'
                 ],
    "demo_xml": [],
    "update_xml": [
	     'view/df_stock_delete_menu.xml',
         'security/ir.model.access.csv',
         'report/df_stock_slow_move_report_view.xml',
         'report/df_stock_move_report_view.xml',
         'report/df_stock_picking_reports.xml',
         'report/df_stock_inventory_reports.xml',
         'report/df_stock_product_reports.xml',
         'report/report_stock_view.xml',
         'view/df_stock_picking_view.xml',
         'view/df_stock_view.xml',
         'view/df_stock_inventory_view.xml',
         'wizard/stock_change_product_qty_view.xml',
         'wizard/stock_change_standard_price_view.xml',
         'wizard/stock_return_picking_view.xml',
         'wizard/stock_close_initial_loading_view.xml',         
         'wizard/stock_fill_inventory_view.xml',
         'wizard/df_stock_product_moves_view.xml',
         'wizard/df_stock_active_product_moves_view.xml',
         'wizard/df_stock_account_daily_control_view.xml',
         'wizard/df_stock_picking_change_quantities_view.xml',
         'wizard/stock_invoice_onshipping_view.xml',
         'workflow/df_stock_picking_workflow.xml',
         'view/df_stock_board_warehouse_view.xml',
         "demo/df_stock_demo.xml",
         ],
    'demo_xml': [],
    'test':[],
    'installable': True,
    'active': False,
    'application': True

}

