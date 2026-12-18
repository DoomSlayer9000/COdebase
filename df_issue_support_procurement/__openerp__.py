{
	 'name': 'Issue Support Procurement',
	 'version': '1.0',
	 'category'   : 'Hidden',
	 'description': """Module to manage procurement in issue service orders.""",
	 'author': 'Desoft',
	 'maintainer': 'Desoft',
	 'website': 'http://www.desoft.cu',
	 'license': '',
	 'installable': True,
	 'auto_install': True,	
	 'depends': ['df_work_order_procurement','df_issue_support'],
	 'init_xml': [
     ],
	 'update_xml': ['view/df_issue_support_serv_order_procurement_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ]
}
