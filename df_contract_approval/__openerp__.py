{
	 'name'        : 'Approval Committe - Contract',
	 'version'     : '1.0.0',
	 'category'    : 'Approval Committe',
	 'description' : '',
	 'author'      : 'Desoft',
	 'maintainer'  : 'Desoft',
	 'website'     : 'www.desoft.cu',
	 'license'     : '',	 
	 'depends': [
		'df_approval_committee', 'df_contract'
     ],
	 'init_xml': [
		'security/ir.model.access.csv',
     ],
	 'update_xml': [
		'view/df_contract_approval_view.xml',
#        'view/main_menu.xml',
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'auto_install': True,
     'installable' : True,
}
