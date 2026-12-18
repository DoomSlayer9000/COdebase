{
	 'name'        : 'Comercial - Contract-Crm',
	 'version'     : '1.0',
	 'category'    : 'DesoftERP - Comercial',
	 'description' : '',
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'depends': [
		'df_crm',
		'df_contract'
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		 'wizard/df_crm_make_contract_view.xml',       
        'view/df_contract_crm_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'application': True,
     'auto_install': True,
	 'active': True,
}
