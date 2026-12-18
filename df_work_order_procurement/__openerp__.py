{
	 'name': 'Work Order Procurement',
	 'version': '1.0',
	  'category'   : 'Hidden',
	 'description': """Module to manage procurement in work orders.""",
	 'author': 'Desoft',
	 'maintainer': 'Desoft',
	 'website': 'http://www.desoft.cu',
	 'license': '',
	 'installable': True,
	 'auto_install': True,	
	 'depends': ['df_work_order','df_procurement'],
	 'init_xml': [
     ],
	 'update_xml': ['workflow/df_work_order_procurement_workflow.xml',
					'wizard/view/df_work_order_procurement_wizard_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ]
}