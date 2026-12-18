{
     'name'        : 'Audit Trail - Payment Order Cash',
     'version'     : '1.0.0',
     'category'    : 'Audit Trail',
     'description' : '',
     'author'      : 'Desoft',
     'maintainer'  : 'Desoft',
     'website'     : 'www.desoft.cu',
     'license'     : '',
     'depends': [
        'df_audittrail', 'df_payment_order_cash'
     ],
     'init_xml': [
        'data/df_payment_order_cash_audittrail_data.xml',
     ],
     'update_xml': [
     ],
     'demo_xml': [
     ],
     'test': [
     ],
     'auto_install': True,
     'installable' : True,
}
