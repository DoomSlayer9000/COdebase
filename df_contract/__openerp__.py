{
	 'name'        : 'Comercial - Contract',
	 'version'     : '1.0',
	 'category'    : 'DesoftERP - Comercial',
	 'description' : '',
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'active'      : False,
	 'depends': [
		'df_hr_base',
		'product',
#		'project',
		'df_crm',
		'analytic',
     ],
	 'init_xml': [
		
     ],
	 'update_xml': [
		'view/df_contract_view.xml',
		'data/df_contract_data.xml',
        'data/df_contract_sequence.xml',
		'df_contract_config/view/df_contract_config_view.xml',		
		'security/df_comercial_contract_security.xml',
		'security/ir.model.access.csv'
     ],
	 'demo_xml': [
		'demo/df_contract_demo.xml'
     ],
	 'test': [
     ],
     'application': True
}
#probando git
