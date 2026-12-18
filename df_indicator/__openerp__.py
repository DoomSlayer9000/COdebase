# -*- coding: utf-8 -*-
#==============================================================================
# Menu:
#   Name: Indicators(df_financial_indicators_group_menu)
#   Father: Companies(base.menu_res_company_global)
#   Action:
#   Description: Group of menus in SETTINGS / COMPANIES that contains the menu
#                of functionalities to manage Indicators.
# Menu:
#   Name: Indicators(df_financial_indicator_list_item_menu)
#   Father: Indicators(df_financial_indicators_group_menu)
#   Action: df_action_indicator_tree
#   Description: Menu to launch the tree view with the list of indicators.
# Menu:
#   Name: Tree indicators(df_financial_indicator_tree_tree_item_menu)
#   Father: Indicators(df_financial_indicators_group_menu)
#   Action: df_action_indicator_tree_tree
#   Description: Menu to launch a view for display the indicators in a tree
#                structure.
# Actions:
#   Action:
#     Name: df_action_indicator_tree
#     Type: ir.actions.act_window
#     Description: Action to launch a tree view for display the list of
#                  indicators
#     Model: df.indicator
#   Action:
#     Name: df_action_indicator_tree_tree
#     Type: ir.actions.act_window
#     Description: Action to launch a tree view for display the list of
#                  indicators in a tree
#     Model: df.indicator
#   Action:
#     Name: df_action_indicator_click_tree
#     Type: ir.actions.act_window
#     Description: Action that launches a view to click an indicator in the
#                  tree to display other indicator data, product in the tree
#                  view displays only the name.
#     Model: df.indicator
#
# Security Roles:
#   Rol:
#     Name: User - Read only
#     Purpose: Users with this role will only have read permissions on
#              Indicators.
#     Access Control List:
#                         df.indicator: read
#                         product.product: read
#                         product.template: read
#     Menus which has access:
#         Indicators(df_financial_indicators_group_menu)
#         Indicators(df_financial_indicator_list_item_menu)
#         Tree indicators(df_financial_indicator_tree_tree_item_menu)
#   Rol:
#     Name: Indicators Manager
#     Purpose: Users with this role will have permissions to read, write,
#              modify and delete on Indicators.
#     Access Control List:
#                         df.indicator: read, write, create, delete
#                         product.product: read, write, create, delete
#                         product.template: read, write, create, delete
#     Menus which has access:
#         Indicators(df_financial_indicators_group_menu)
#         Indicators(df_financial_indicator_list_item_menu)
#         Tree indicators(df_financial_indicator_tree_tree_item_menu)
#==============================================================================

{
    'name': 'INDICATOR',
    'version': '1.0',
    'author': 'DESOFT PRI',
    'category': 'ACCOUNTING & FINANCE',
    'depends': ['df_base'],
    'description': """
Indicators Management.
======================
The module allows to manage all the information related to the indicators used in other process areas such as:
Budget, Procurement, Sales, Purchasing, Finance, Invoicing, Payroll and Accounting.

Covers the following features:
------------------------------------------------------------
* Manage Indicators:
  - Tree Indicators ranked by nature in Income and Expenses.
  - Indicators Type: Normal and View.
* Associate Indicators to Products:
  - Allows associate each product with a income or outcome indicator in depending on whether the product can be sold or purchased respectively.
    """,
    'complexity':'normal',
    'license': 'AGPL-3',
    'init_xml': [
        'data/df_indicator_data.xml',
        'data/df_indicator_product_data.xml',
        ],
    'update_xml': [
         'security/df_indicator_security.xml',
         'security/ir.model.access.csv',
         'view/df_indicator_view.xml',
         'view/main_menu.xml',
         'report/df_indicator_report.xml',
    ],
    'demo_xml': ['demo/df_indicator_demo.xml'],
    'test': [],
    'installable': True,
    'application': False,
    'auto_install': False,
    'active': False,
}
