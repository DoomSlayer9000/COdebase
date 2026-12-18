# -*- coding: utf-8 -*-

{
	 'name': 'Budget Planning - Accounting',
	 'version': '1.0',
	 'author': 'Desoft Pinar del Río - Desoft La Habana',
	 'category': 'Indicators and Planning',
     'website': "http://www.pr.desoft.cu",
	 'description': 'Module for integration between Budget and Accounting.'\
	 				' It allows get the real executed from Accounting.',
	 'complexity':'normal',
     'license': 'AGPL-3',
	 'depends': ['df_budget_planning_area','df_account'],
	 'init_xml' : [],
	 'update_xml' : ['security/ir.model.access.csv',
					 'view/df_budget_planning_accounting_view.xml',
					 'view/df_budget_planning_accounting_menu.xml',
					 'wizard/df_account_financial_accounting_bp_report_view.xml',
					 'view/df_indicator_account_view.xml'],
	 'demo_xml' : [],
	 'test' : [],
	 'installable': True,
	 'auto_install': True,
}
