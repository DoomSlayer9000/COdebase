# -*- coding: utf-8 -*-

#==============================================================================
# Menu:
#   Name: Budget Plan from areas(df_budget_plan_area_item_menu)
#   Father: Budget Planning(df_budget_planning.df_budget_planning_group_menu)
#   Action: df_action_budget_plan_area_wizard_form
#   Description: Menu to launch the wizard for create Budget Plan from areas.
# Menu:
#   Name: Analysis(df_budget_plan_report)
#   Father: Budget Planning(df_budget_planning.df_budget_reporting_group_menu)
#   Action:
#   Description: Group of menus that includes the corresponding menu for the
#                functionalities for the analytic views of the budget execution
#                from areas.
# Menu:
#   Name: Models(df_budget_plan_model_report)
#   Father: Budget Planning(df_budget_planning.df_budget_reporting_group_menu)
#   Action:
#   Description: Group of menus that includes the corresponding menu for the
#                reports of the budget execution from areas.
# Menu:
#   Name: Execution of budget(df_budget_plan_real_area_item_menu)
#   Father: Models(df_budget_plan_model_report)
#   Action: df_action_plan_real_area_wizard_form
#   Description: Menu to launch the wizard for display reports of the budget
#                execution from areas.
# Actions:
#   Action:
#     Name: df_action_budget_plan_area_wizard_form
#     Type: ir.actions.act_window
#     Description: Action to launch the wizard for create Budget Plan from
#                  areas from the real of execution of indicators in this areas
#                  in before years.
#     Model: df.budget.plan.area.wizard
#   Action:
#     Name: df_action_plan_real_area_wizard_form
#     Type: ir.actions.act_window
#     Description: Action to launch from menu the wizard for display reports
#                  of the budget execution(Real) from areas.
#     Model: df.budget.plan.real.area.wizard
#   Action:
#     Name: df_action_plan_real_area_wizard_form_01
#     Type: ir.actions.act_window
#     Description: Action to launch from button the wizard for display reports
#                  of the budget execution(Real) from areas.
#     Model: df.budget.plan.real.area.wizard
#   Action:
#     Name: df_action_plan_real_projected_wizard_form
#     Type: ir.actions.act_window
#     Description: Action to launch the wizard for display report
#                  of the budget projection. The menu that launch the action is
#                  in df_budget_planning_account module.
#     Model: df.budget.plan.real.projected.wizard
#
# Security Roles:
#   Rol:
#     Name: User - Read only
#     Purpose: Users with this role will only have read permissions.
#     Menus which has access:
#         Analysis(df_budget_plan_report)
#         Models(df_budget_plan_model_report)
#         Execution of budget(df_budget_plan_real_area_item_menu)
#   Rol:
#     Name: Budget Manager
#     Purpose: Users with this role will have permissions to read, write,
#              modify and delete.
#     Menus which has access:
#         Budget Plan from areas(df_budget_plan_area_item_menu)
#         Analysis(df_budget_plan_report)
#         Models(df_budget_plan_model_report)
#         Execution of budget(df_budget_plan_real_area_item_menu)
#==============================================================================

{
    'name': 'BUDGET INTEGRATION WITH OTHER AREAS',
    'version': '1.0',
    'author': 'DESOFT PRI',
    'category': 'BUDGET PLANNING',
    'description': """
BUDGET INTEGRATION WITH OTHER AREAS
====================================
Module base for the integration of Budget Planning with areas: 
Procurement, Purchases, Sales, Invoices, Finance, Payroll and Accounting.
It allows get the real executed of budget from this areas.

Covers the following features:
------------------------------------------------------------
* Get the real executed of budget from areas.
* Create the Budget Plan from Real from areas.
* Reports:
  - Analytic Report for view Plan - Real by Indicators.
  - Report in pdf format for view Plan - Real by Indicators for a month, a year, a quarter and all month.
    """,
    'complexity':'normal',
    'license': 'AGPL-3',
    'depends': ['df_budget_planning'],
    'init_xml': [],
    'update_xml': ['security/df_budget_planning_area_security.xml',
                   'security/ir.model.access.csv',
                   'wizard/df_budget_planning_area_wizard_view.xml',
                   'wizard/df_budget_plan_real_area_wizard_view.xml',
                   'wizard/df_budget_plan_real_projected_wizard_view.xml',
                   'view/df_budget_planning_area_menu.xml',
                   'view/df_budget_planning_area_view.xml',
                   'report/df_budget_planning_area_report.xml'],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False
}
