{
    'name': 'Business Intelligence Cube Designer',
    'version': '0.1',
    'author': 'Desoft Cuba.',
    'website': 'http://www.notdefined.com',
    'category': 'Business Intelligence',
    'description': ' ERP enterprise solutions application on Cuba perspective ',
    'depends': [
        'df_bi_etl_tool'
    ],
    'init_xml': [
    ],
    'update_xml': [
        'view/df_bi_cube_designer_view.xml' ,
        'view/df_bi_cube_designer_menu.xml',
        'security/ir.model.access.csv'
               
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'icon': '/df_bi/static/src/img/icon.png',
    'qweb': [
        'static/src/xml/*.xml'
    ],
    'js': [
        'static/src/js/*.js',
        'static/lib/*.js'
    ],
    'images': [
        'static/src/img/*.*'
    ],
    'css': [
        'static/src/css/*.css'
    ],
    'installable' : True,
    'active'      : False,
}
