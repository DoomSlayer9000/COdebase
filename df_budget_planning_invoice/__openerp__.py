# -*- coding: utf-8 -*-

{
	 'name': 'Budget Planning - Invoice',
	 'version': '1.0',
	 'author': 'Desoft Pinar del Río - Desoft La Habana',
	 'category': 'Indicators and Planning',
     'website': "http://www.pr.desoft.cu",
	 'description': 'Module for integration between Budget and Invoice.'\
	 				' It allows get the real executed from Invoicing.',
	 'complexity':'normal',
     'license': 'AGPL-3',
	 'depends': ['df_budget_planning_area','df_invoice'],
	 'init_xml' : [],
	 'update_xml' : ['security/ir.model.access.csv',
					 'view/df_budget_planning_invoice_view.xml',
					 'view/df_budget_planning_invoice_menu.xml',
					],
	 'demo_xml' : [],
	 'test' : [],
	 'installable': True,
	 'auto_install': True,
}
