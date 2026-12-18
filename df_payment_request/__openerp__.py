{
     'name': 'Payment Request',
     'version': '1.0',
     'category': 'DesoftERP - Finance',
     'description': 'Module to manage the payment request',
     'author': 'OpenERP SA',
     'maintainer': '',
     'website': 'http://www.desoft.cu',
     'license': '',
     'installable': True,
     'active': False,
     'depends': ['df_finance',
     ],
     'init_xml': [
     ],
     'update_xml': [
                    'security/df_security.xml',
                    'security/ir.model.access.csv',
                    'view/df_payment_request_view.xml',
                    'view/df_payment_request_type_sequence_view.xml',
                    'view/df_payment_request_type_view.xml',
                    'view/df_payment_request_line_view.xml',
     ],
     'demo_xml': [
     ],
     'test': [
     ]
}
