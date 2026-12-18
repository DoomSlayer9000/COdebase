{
    'name': 'Documental Distribution',
    'version': '1.0',
    'author': 'Desoft Ciego de Avila',
    'category': 'Documental',
    'description': """
    Module to management documents.
    ================================================

    Main features:
    -------------
    
    """,
    'author': 'Desoft Ciego de Avila',
    'maintainer': 'Desoft',
    'website': 'www.cav.desoft.cu',
    'license': 'AGPL-3',
    'installable': True,
    'active': False,
    'application': True,
    'depends': ['fetchmail', 'df_document'],
    'init_xml': [],
    'update_xml': ['security/ir.model.access.csv',
            'view/df_document_distribution_view.xml',   
            'view/df_document_distribution_main_menu.xml' ],
              #'demo/df_document_distribution_demo.xml'],

#				'security/ir.model.access.csv'
'js': ['static/src/js/view_list.js'],
'demo_xml': [],
'test': []
}
