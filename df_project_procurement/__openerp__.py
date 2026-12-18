{
	 'name': 'Project Procurement',
	 'version': '1.0',
	  'category'   : 'Hidden',
	 'description': """Module to manage procurement in projects.""",
	 'author': 'Desoft',
	 'maintainer': 'Desoft',
	 'website': 'http://www.desoft.cu',
	 'license': '',
	 'installable': True,
	 'auto_install': True,	
	 'depends': ['df_project','df_procurement'],
	 'init_xml': [
     ],
	 'update_xml': ['workflow/df_project_procurement_workflow.xml',
					'wizard/view/df_task_procurement_wizard_view.xml',
					'view/df_project_procurement_view.xml'
					
     ],
	 'demo_xml': [
     ],
	 'test': [
     ]
}
