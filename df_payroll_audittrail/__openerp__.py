{
     'name'        : 'Audit Trail - Payroll',
     'version'     : '1.0.0',
     'category'    : 'Audit Trail',
     'description' : '',
     'author'      : 'Desoft',
     'maintainer'  : 'Desoft',
     'website'     : 'www.desoft.cu',
     'license'     : '',     
     'depends': [
        'df_audittrail', 'df_payroll'
     ],
     'init_xml': [
        'data/df_payroll_audittrail_data.xml',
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
