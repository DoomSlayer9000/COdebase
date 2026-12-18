# -*- coding: utf-8 -*-

{
	 'name': 'Budget Planning - Purchases',
	 'version': '1.0',
	 'author': 'Desoft Pinar del Río - Desoft La Habana',
	 'category': 'Indicators and Planning',
     'website': "http://www.pr.desoft.cu",
	 'description': 'Module for integration between Budget and Purchases.'\
	 				' It allows get the real executed from Purchases.',
	 'complexity':'normal',
     'license': 'AGPL-3',
	 'depends': ['df_budget_planning_area','df_purchase'],
	 'init_xml' : [],
	 'update_xml' : [
			'security/ir.model.access.csv',
			'view/df_budget_planning_purchase_view.xml',
			'view/df_budget_planning_purchase_menu.xml',
			'report/report_plan_purchase_budget_view.xml',
	 ],
	 'demo_xml' : [],
	 'test' : [],
	 'installable': True,
	 'auto_install': True,
}
