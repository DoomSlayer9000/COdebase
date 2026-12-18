# -*- coding: utf-8 -*-

{
    'name': 'BUDGET PLANNING & MULTI COMPANY',
    'version': '1.0',
    'author': 'DESOFT PRI',
    'category': 'BUDGET PLANNING',
    "depends": ['df_budget_planning', 'multi_company'],
    'description': """
BUDGET PLANNING & MULTI COMPANY
===============================
The module allows to manage Budget Planning in Multi Company.

Covers the following features:
------------------------------------------------------------
* Create Consolidated General Budget Plan:
  - Grouping or consolidation of the General Budget Plans of the base units or childs companies.
    """,
    'complexity': 'normal',
    'license': 'AGPL-3',
    'init_xml': [],
    'update_xml': [
         'view/df_budget_planning_multi_company_view.xml',
         ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': True
}
