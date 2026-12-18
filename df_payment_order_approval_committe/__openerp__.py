{
    'name'        : 'Payment Order - Approval Committe',
    'version'     : '1.0.0',
    'category'    : 'DesoftERP - Finance',
    'description' : 'Module to approve payment orders',
    'author'      : 'Desoft',
    'maintainer'  : 'Desoft',
    'website'     : 'www.desoft.cu',
    'license'     : '',
    'installable' : 'true',
    'auto_install': True,
    'active'      : 'false',
    'depends': [
        'df_approval_committee', 'df_payment_order'
    ],
    'init_xml': [
    ],
    'update_xml': [
        'security/df_security.xml',
        'view/df_payment_order_approval_view.xml',
#        'view/df_payment_order_approval_menu.xml',
    ],
    'demo_xml': [
    ],
    'test': [
    ]
}
