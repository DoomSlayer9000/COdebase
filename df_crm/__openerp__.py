{
	 'name'        : 'Comercial - CRM',
	 'version'     : '1.0',
	 'category'    : 'DesoftERP - Comercial',
	 'sequence'    : 150,
	 'description' : '',
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'active'      : False,
	 'depends': [
		'crm',
		'df_base',
	 ],
    'images': [
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		'view/df_crm_lead_view.xml',
		'view/df_crm_lead_menu.xml',
		'view/df_res_partner_view.xml',
		'view/df_crm_meeting_view.xml',
		'view/df_res_currency_view.xml',
		'view/df_crm_phonecall_view.xml',
		'security/df_crm_security.xml',
		'security/ir.model.access.csv'
			
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'application': True,
     'auto_install': True,
}
