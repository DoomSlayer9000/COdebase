{
     'name': 'Recovery/Payment Order',
     'version': '1.0',
     'category': 'DesoftERP - Finance',
     'description': 'Module to manage the payment and recovery orders',
     'author': 'OpenERP SA',
     'maintainer': '',
     'website': 'http://www.desoft.cu',
     'license': '',
     'depends': ['df_payment_request',
     ],
     'init_xml': [
     ],
     'update_xml': ['security/df_security.xml',
                    'security/ir.model.access.csv',
                    'view/df_payment_order_view.xml',
                    'view/df_recovery_order_view.xml',
                    'view/df_payment_order_line_view.xml',
                    'view/df_payment_order_company_view.xml',
                    'wizard/df_update_payment_order_line_view.xml',
                    'wizard/df_reconciled_payment_order_line_view.xml',
     ],
     'demo_xml': [
     ],
     'test': [
     ],
     'installable': True,
     'auto_install': True,
}
