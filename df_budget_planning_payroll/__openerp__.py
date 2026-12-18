# -*- coding: utf-8 -*-

{
	 'name': 'PAYROLL BUDGET PLANNING',
	 'version': '1.0',
	 'author': 'DESOFT GRM & DESOFT PRI',
	 'category': 'HUMAN RESOURCE & BUDGET PLANNIG',
     'website': "http://www.pr.desoft.cu",
	 'description': """
Generic Payroll system.
=======================
    * Allow to integrate Payroll with budget planning
    
=== Functionalities ===
    * Resuming payment information per months in a year
    """,
	 'complexity':'easy',
     'license': 'AGPL-3',
	 'depends': ['df_budget_planning_area','df_payroll'],
	 'init_xml' : [],
	 'update_xml' : ['security/ir.model.access.csv',
					 'view/df_budget_planning_payroll_view.xml',
					 'view/df_budget_planning_payroll_menu.xml'],
	 'demo_xml' : [],
	 'test' : [],
    'installable': True,
    'auto_install': True,
    'application': False,
    'active':False,
}
