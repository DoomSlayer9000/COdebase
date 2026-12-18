{
	 'name': 'Problem Procurement',
	 'version': '1.0',
	  'category'   : 'Hidden',
	 'description': """Module to manage procurement in problems.""",
	 'author': 'Desoft',
	 'maintainer': 'Desoft',
	 'website': 'http://www.desoft.cu',
	 'license': '',
	 'installable': True,
	 'auto_install': True,	
	 'depends': ['df_issue_problem','df_procurement'],
	 'init_xml': [
     ],
	 'update_xml': ['workflow/df_issue_problem_procurement_workflow.xml',
					'wizard/view/df_issue_problem_procurement_wizard_view.xml',
					'view/df_issue_problem_procurement_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ]
}
