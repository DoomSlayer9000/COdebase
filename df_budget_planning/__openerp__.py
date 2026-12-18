# -*- coding: utf-8 -*-
#==============================================================================
# Menu:
#   Name: Budgets(df_budget_top_menu)
#   Father: Finance(df_base.df_finance_top_menu)
#   Action:
#   Description: Menu that belong  to Finance, contain the menus of the 
#                funcionalities for management of Budget.
# Menu:
#   Name: Budget Planning(df_budget_planning_group_menu)
#   Father: Budgets(df_budget_top_menu)
#   Action: 
#   Description: Menu that belong  to Budget, contain the options 
#                for management of Budget Planning.
# Menu:
#   Name: Budget Plan(df_budget_plan_item_menu)
#   Father: Budget Planning(df_budget_planning_group_menu)
#   Action: df_action_budget_plan_form
#   Description: Menu that show  the tree view with the list 
#                of Budget Plans    
# Menu:
#   Name: General Budget Plan(df_general_budget_plan_item_menu)
#   Father: Budget Planning(df_budget_planning_group_menu)
#   Action: df_action_general_budget_plan_form
#   Description: Menu that show  the tree view with the list 
#                of General Budget Plans
# Menu:
#   Name: Import Budget Plan(df_import_budget_plan_item_menu)
#   Father: Budget Planning(df_budget_planning_group_menu)
#   Action: df_action_budget_plan_import_form
#   Description: Menu that show a wizard for import a plan
# 
# Menu:
#   Name: Budgets(df_budget_reporting_group_menu)
#   Father: Reporting(df_base.df_finance_report_group_menu)
#   Action: 
#   Description: Menu that belong  to Reporting, contain the options 
#                budget reports
# Menu:
#   Name: Dashboard(df_budget_dashboard_item_menu)
#   Father: Budgets(df_budget_reporting_group_menu)
#   Action: 
#   Description: Menu that belong  to Budgets of Reporting, contain the options 
#                budget reports
# Menu:
#   Name: Budgets(df_budget_planning_dashboard_item_menu)
#   Father: Dashboard(df_budget_dashboard_item_menu)
#   Action: df_action_budget_board
#   Description: Menu that belong  to Dashboard, contain the view 
#                that show the General Budget Plan of the Company
# 
# Menu:
#   Name: Historics(df_budget_plan_historic_menu)
#   Father: Budgets(df_budget_top_menu)
#   Action: 
#   Description: Menu that belong  to Budget, contain the options 
#                for management of historic of the budgets.
# Menu:
#   Name: Historic of state changes(df_budget_plan_historic_change_state_menu)
#   Father: Historics(df_budget_plan_historic_menu)
#   Action: df_budget_plan_historic_change_state_form
#   Description: Menu that belong  to Historics, show the view state
#                changes of the budget plans 
# Menu:
#   Name: Historic of rejected plans(df_budget_plan_historic_rejected_menu)
#   Father: Dashboard(df_budget_dashboard_item_menu)
#   Action: df_action_budget_board
#   Description: Menu that belong  to Historics, show the view of
#                Historic of rejected plans                
#                
# Actions:
#   Action:
#     Name: df_action_budget_plan_form
#     Type: ir.actions.act_window
#     Description: Action shows a list of the plans also shows the form view 
#                  of the plans and budget
#     Model: df.budget.plan
#
#   Action:
#     Name: df_action_general_budget_plan_form
#     Type: ir.actions.act_window
#     Description: Action shows a view with a list of general plans also 
#                  shows the form view of general plans and budgets
#     Model: df.budget.plan

#   Action:
#     Name: df_action_budget_board
#     Type: ir.actions.act_window
#     Description: Action shows a board with an general budget
#                  of income and expenses the company.
#     Model: board.board
#
#   Action:
#     Name: df_action_budget_plan_import_form
#     Type: ir.actions.act_window
#     Description: Action showing a wizard that allows you to import 
#                  plans and budgets  
#     Model: df.budget.plan.import
#   Action:
#     Name: df_action_budget_plan_export_form
#     Type: ir.actions.act_window
#     Description: Action showing a wizard that allows you to export 
#                  plans and budgets 
#     Model: df.budget.plan.export
#
#   Action:
#     Name: df_budget_plan_historic_rejected_form
#     Type: ir.actions.act_window
#     Description: Action shows a view with the list of plans rejected
#                  by the upper level
#     Model: df.budget.plan.historic.rejected
#
#   Action:
#     Name: df_budget_plan_historic_change_state_form
#     Type: ir.actions.act_window
#     Description: Action shows a view with all plans and 
#                  state changes by passing plans     
#     Model: df.budget.plan.historic.change.state 
#
# Global rules:
#   Rule:
#     Name: Company of User
#     Model: df.budget.plan
#     Rule expression: ['|',('company_id','=',False),
#                           ('company_id','child_of',[user.company_id.id])]
# Global rules:
#   Rule:
#     Name: Company of User
#     Model: df.budget.plan.historic.rejected
#     Rule expression: ['|',('company_id','=',False),
#                           ('company_id','child_of',[user.company_id.id])]
# Global rules:
#   Rule:
#     Name: Company of User
#     Model: df.budget.plan.historic.change.state
#     Rule expression: ['|',('company_id','=',False),
#                           ('company_id','child_of',[user.company_id.id])]
# Security Roles:
#   Rol:
#     Name: User - Read only
#     Purpose: Users with this role  only have Read permissions on budget 

#     Access Control List:
#                         df.df.budget.plan: read
#                         df.budget.plan.indicator: read
#                         df.budget.plan.historic.change.state: read
#                         df.budget.plan.historic.rejected: read
#                         df.budget.plan.historic.rejected.indicator: read
#                         df.budget.plan.restore.historic.rejected: read
#                         df.budget.plan.export: read
#                         df.budget.plan.import: read
#                         account.analytic.account: read
#                         res.partner: read   
#     Menus which has access:
#         Budgets(df_budget_top_menu)
#         Budget Planning(df_budget_planning_group_menu)
#         Budget Plan(df_budget_plan_item_menu)
#         General Budget Plan(df_general_budget_plan_item_menu)
#         Import Budget Plan(df_import_budget_plan_item_menu)
#         Dashboard(df_budget_dashboard_item_menu)
#         Budgets(df_budget_planning_dashboard_item_menu)
#         Historics(df_budget_plan_historic_menu)
#         Historic of state changes(df_budget_plan_historic_change_state_menu)
#         Historic of rejected plans
#       
#     Rules associated to the role: df_rule_budget_planning_user
#                                   df_rule_budget_plan_historic_rejected
#                                   df_rule_budget_plan_historic_change_state 
#
#   Rol:
#     Name: Budget Manager
#     Purpose: Users with this role They handle the budgetary management. 
#              Have permission to read, create, modify and delete. 
#              this rol can not approve or reject Budget Plans.
#     Access Control List:
#                         df.df.budget.plan: read,write,create,delete
#                         df.budget.plan.indicator: read,write,create,delete
#                         df.budget.plan.historic.change.state: read,write,
#                                                               create,delete
#                         df.budget.plan.historic.rejected: read,write,
#                                                           create,delete
#                         df.budget.plan.historic.rejected.indicator: read,
#                                                                     write, 
#                                                                     create,
#                                                                     delete
#                         df.budget.plan.restore.historic.rejected: read,write,
#                                                                 create,delete
#                         df.budget.plan.export: read,write,create,delete
#                         df.budget.plan.import: read,write,create,delete
#                         account.analytic.account: read,write,create,delete
#                         res.partner: read
#     Menus which has access:
#         Budgets(df_budget_top_menu)
#         Budget Planning(df_budget_planning_group_menu)
#         Budget Plan(df_budget_plan_item_menu)
#         General Budget Plan(df_general_budget_plan_item_menu)
#         Import Budget Plan(df_import_budget_plan_item_menu)
#         Dashboard(df_budget_dashboard_item_menu)
#         Budgets(df_budget_planning_dashboard_item_menu)
#         Historics(df_budget_plan_historic_menu)
#         Historic of state changes(df_budget_plan_historic_change_state_menu)
#         Historic of rejected plans
       
#     Rules associated to the role: df_rule_budget_planning_user
#                                   df_rule_budget_plan_historic_rejected
#                                   df_rule_budget_plan_historic_change_state
#
#   Rol:
#     Name: Budget Supervisor
#     Purpose: Users with this role They handle the budgetary management. 
#              Have permission to read, create, modify and delete. 
#              this rol can approve or reject Budget Plans.
#     Access Control List:
#                         df.df.budget.plan: read,write,create,delete
#                         df.budget.plan.indicator: read,write,create,delete
#                         df.budget.plan.historic.change.state: read,write,
#                                                               create,delete
#                         df.budget.plan.historic.rejected: read,write,
#                                                           create,delete
#                         df.budget.plan.historic.rejected.indicator: read,
#                                                                     write, 
#                                                                     create,
#                                                                     delete
#                         df.budget.plan.restore.historic.rejected: read,write,
#                                                                 create,delete
#                         df.budget.plan.export: read,write,create,delete
#                         df.budget.plan.import: read,write,create,delete
#                         account.analytic.account: read,write,create,delete
#                         res.partner: read
#     Menus which has access:
#         Budgets(df_budget_top_menu)
#         Budget Planning(df_budget_planning_group_menu)
#         Budget Plan(df_budget_plan_item_menu)
#         General Budget Plan(df_general_budget_plan_item_menu)
#         Import Budget Plan(df_import_budget_plan_item_menu)
#         Dashboard(df_budget_dashboard_item_menu)
#         Budgets(df_budget_planning_dashboard_item_menu)
#         Historics(df_budget_plan_historic_menu)
#         Historic of state changes(df_budget_plan_historic_change_state_menu)
#         Historic of rejected plans
       
#     Rules associated to the role: df_rule_budget_planning_user
#                                   df_rule_budget_plan_historic_rejected
#                                   df_rule_budget_plan_historic_change_state
#==============================================================================
             
{
    'name': 'BUDGET PLANNING',
    'version': '1.0',
    'author': 'DESOFT PRI',
    'category': 'BUDGET PLANNING',
    'depends': ['df_base','df_indicator','analytic'],
    'description': """
BUDGET PLANNING
=================
The module allows to manage the Budget Planning of the company.
Can create Budget Plans of cost centers, customers and suppliers and company generally.
The General Budget Plan of the company can be formed from the grouping of budgets of cost centers.

Covers the following features:
------------------------------------------------------------
* Manage Budget Plan:
  - Creation of Budget Plan by groups of Indicators(sales, purchases, etc.) for cost centers, customers and suppliers.
  - The Budget Plan can be annual or monthly.
  - State of Budget Plan: Model, Draft, Displayed, Approved, Rejected.
  - Breakdown of Budget Plan.
  - Form a plan from the grouping of other plans.
  - Readjustment Plan.
* Manage General Budget Plan:
  - Creation of General Budget Plan of the company from the grouping of approved plans.
  - No Consolidated: Group the plans(by group of Indicators) of self company.
  - State of General Budget Plan: Model, Draft, Displayed, Approved, Rejected.
  - Readjustment Plan.
* Historic of states changes:
  - Enables tracking of state changes for Plans.
  - Who makes the change and at what time.
* Historic of rejected plans:
  - In rejecting or readjust a plan a copy is saved in the history.
  - Allows restore a plan from the copy that was saved to reset or reject.
* Export Budget Plan
* Import Budget Plan
* Reports:
  - Budget
  - Tight budget
  - Disaggregated budget by quarter
* Dashboard that show approved budget for the company.
    """,
    'complexity':'normal',
    'license': 'AGPL-3',
    "init_xml": [],
    "update_xml": [
         'data/df_budget_planning_data.xml',
         'security/df_budget_planning_security.xml',
         'security/ir.model.access.csv',
         'df_historic/wizard/df_budget_plan_restore_historic_rejected_view.xml',
         'view/df_indicator_view.xml',
         'view/df_budget_plan_view.xml',
         'view/df_general_budget_plan_view.xml',
         'wizard/df_budget_plan_export_import_view.xml',
         'workflow/df_budget_plan_workflow.xml',
         'df_historic/view/df_historic_view.xml',
         'report/df_budget_planning_report.xml',
         'view/df_budget_planning_board_view.xml',
         'view/main_menu.xml',
         'df_historic/view/df_historic_menu.xml',
         ],
    'demo_xml': ['demo/df_budget_planning_demo.xml'],
    'test':[],
    'installable': True,
    'application': False,
    'auto_install': False,
    'active': False,
}

