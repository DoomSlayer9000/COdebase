{
    'name': 'Documental Management Administrative',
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
    'depends': [
        'df_document',
    ],
    'init_xml': [

    ],
    'update_xml': [
        'security/df_document_administrative_security.xml',
        'view/df_document_administrative_view.xml',
        'view/df_document_administrative_main_menu.xml',
        'df_administrative_dashboard/view/df_board_document_administrative_view.xml',
        'df_administrative_dashboard/view/df_dashboard_view.xml',
        'df_document_classification/data/df_document_classification_data.xml',
        'df_document_classification/view/df_document_classification_view.xml',
        'df_document_classification/view/df_document_classification_main_menu.xml',
        'df_document_classification/security/ir.model.access.csv',
        'report/df_document_administrative_report_view.xml',
        'security/ir.model.access.csv',
        'workflow/df_document_administrative_workflow.xml',
    ],
        'js':[
          'static/src/js/*.js',
    ],
    'qweb': [
         'static/src/xml/*.xml',
     ],
    'demo_xml': [

    ],
    'test': [
    ],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': True,


}
