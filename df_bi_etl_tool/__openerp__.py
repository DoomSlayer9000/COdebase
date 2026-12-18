{
    "name" : "Business Intelligence ETL Tool",
    'version': '0.1',
    'author': 'Desoft Cuba.',
    'category': 'Business Intelligence',
    "website": "http://www.notdefined.com",
    "depends" : ["df_bi_commons"],
    "description": """ ETL Tool powered by Brewery - http://databrewery.org """,
    "init_xml" :  [],
    "update_xml" : [
        "view/df_bi_etl_view.xml",        
        'security/ir.model.access.csv',
        "view/df_bi_etl_menu.xml",
    ],
    "demo_xml" : ["demo/df_bi_etl_tool_demo.xml"],    
    "active": False,
    "installable": True,
    'images': ['static/src/img/*.*',], 
                
    'js': ['static/src/js/*.js','static/lib/*.js','static/lib/1.4.0/*.js'],    
    'css': ['static/src/css/*.css','df_bi_dashboard_designer/static/src/css/*.css'],
    'qweb' : ['static/src/xml/*.xml'],
    'icon':'/df_bi/static/src/img/icon.png'
}
