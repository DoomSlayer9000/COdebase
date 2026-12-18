# -*- coding: utf-8 -*-

{
	 'name': 'Budget Planning - Contracting',
	 'version': '1.0',
	 'author': 'Desoft Pinar del Río - Desoft La Habana',
	 'category': 'Indicators and Planning',
     'website': "http://www.pr.desoft.cu",
	 'description': 'Module for integration between Budget and Contracting.'\
	 				' It allows get the real executed by the contracting.',
	 'complexity':'normal',
     'license': 'AGPL-3',
	 'depends': ['df_budget_planning_area','df_contract'],
	 'init_xml' : [],
	 'update_xml' : ['security/ir.model.access.csv',
					 'view/df_budget_planning_contract_view.xml',
					 'view/df_budget_planning_contract_menu.xml',],
	 'demo_xml' : [],
	 'test' : [],
	 'installable': True,
	 'auto_install': True,
}
