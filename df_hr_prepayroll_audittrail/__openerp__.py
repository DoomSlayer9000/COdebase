{
     'name'        : "Audit Trail - Prepayroll",
     'version'     : '1.0.0',
     'category'    : 'Audit Trail',
     'description' : '',
     'author'      : 'Desoft',
     'maintainer'  : 'Desoft',
     'website'     : 'www.desoft.cu',
     'license'     : '',
     'depends': [
        'df_audittrail', 'df_hr_prepayroll'
     ],
     'init_xml': [
        'data/df_hr_prepayroll_audittrail_data.xml',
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
