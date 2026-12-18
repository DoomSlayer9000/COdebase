{
	 'name' : 'PAYROLL PAYMENT ORDERS',
	 'version' : '1.0.0',
	 'author' : 'DESOFT GRM',
	 'maintainer' : 'Desoft',
	 'website' : 'www.desoft.cu',
	 'category' : 'HUMAN RESOURCE & FINANCE',
     'complexity': "normal",
	 'description' : '''
Generic Payroll system.
=======================
    * Allow to integrate payroll with finance department, 
    * configuring and generating payment orders.
    
=== Functionalities ===
    * Configuring payment orders to generate from payroll.
    * Generating payment orders on closed pay cycles.
	 ''',
	 'depends' : [
				'df_payroll_account',
				'df_payment_order',
     ],
	 'init_xml' : [],
	 'update_xml' : [
        'security/ir.model.access.csv',
		'view/df_payment_order_payroll_view.xml',
		#'view/df_payment_order_payroll_config_view.xml',
     ],
	 'demo_xml' : [],
	 'test' : [],
    'installable': True,
    'auto_install': True,
    'application': False,
    'active':False,
}
