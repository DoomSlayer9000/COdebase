{
	 'name'        : 'Approval Committe - Purchase Order',
	 'version'     : '1.0.0',
	 'category'    : 'Approval Committe',
	 'description' : 'Integration between Approval Committe and Purchase',
	 'author'      : 'Desoft',
	 'maintainer'  : 'Desoft',
	 'website'     : 'www.desoft.cu',
	 'license'     : '',
	 'depends': [
		'df_approval_committee', 'df_purchase'
     ],
	 'init_xml': [
		'security/ir.model.access.csv'
     ],
	 'update_xml': [
#		'view/main_menu.xml',
		'view/df_purchase_approval_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'auto_install': True,
     'installable' : True,
}
