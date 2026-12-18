{
	 'name'        : 'Comercial - Contract-Finance',
	 'version'     : '1.0',
	 'category'    : 'DesoftERP - Comercial',
	 'description' : '',
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'depends': [		
		'df_contract',
		'df_finance'
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		       
        'view/df_contract_finance_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'application': True,
     'auto_install': True,
	 'active': True,
}
