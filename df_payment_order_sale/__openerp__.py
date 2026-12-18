{
    "name" : "Payment Order - Sale",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Payment Order-Sale',
    'complexity': "easy",
    "description": """Payment Order Sale Module""",
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': ['security/df_security.xml'],
    "depends" : ['df_payment_order_document_base', 'df_sale'],
    'update_xml': [
                   'view/df_payment_order_sale_view.xml'
                   ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': True,
}