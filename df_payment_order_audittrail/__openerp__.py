{
	 'name'        : 'Audit Trail - Payment Order',
     'version'     : '1.0.0',
     'category'    : 'Audit Trail',
     'description' : '',
     'author'      : 'Desoft',
     'maintainer'  : 'Desoft',
     'website'     : 'www.desoft.cu',
     'license'     : '',  
     'depends': ['df_payment_order',
				'df_audittrail',
     ],
     'init_xml': ['data/df_payment_order_audittrail_data.xml'
     ],
     'update_xml': [
     ],
     'demo_xml': [
     ],
     'test': [
     ],
     'installable': True,
     'auto_install': True,
}
