{
    "name" : "Payment Order - Purchase",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Payment Order-Purchase',
    'complexity': "easy",
    "description": """Payment Order Purchase Module""",
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': [
                 'security/df_security.xml',
                 ],
    "depends" : ['df_payment_order', 'df_invoice'],
    'update_xml': [
                   'security/ir.model.access.csv',
                   'view/df_payment_order_document_base_view.xml',
                   'wizard/df_payment_order_document_base_wzd.xml'],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': True,
}