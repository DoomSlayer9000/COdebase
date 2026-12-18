{
	 'name'        : 'Support - Contract',
	 'version'     : '1.0',
	 'category'    : 'DesoftERP - Comercial',
	 'description' : '',
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'active'      : False,
	 'depends': ['df_contract'
     ],
	 'init_xml': [
     ],
	 'update_xml': [
	    'view/df_contract_view.xml',
	    'view/df_issue_configuration_view.xml'
		
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'application': True,
     'js':[
		"static/src/js/df_contract.js"
		]
}
