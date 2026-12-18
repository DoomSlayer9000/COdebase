{
    "name" : "Business Intelligence Dashboard Designer",
    'version': '0.1',
    'author': 'Desoft Cuba.',
    'category': 'Business Intelligence',
    "website": "http://www.notdefined.com",
    "depends" : ["df_bi_viewer"],
    "description": """ ERP enterprise solutions application on Cuba perspective """,
    "init_xml" :  [],
    "update_xml" : [
                    "view/df_bi_dashboard_designer_view.xml",
                    "security/ir.model.access.csv",
                    "view/df_bi_dashboard_designer_menu.xml"                    
                    ],
    "demo_xml" : ["demo/df_bi_dashboard_designer_demo.xml"],    
    "active": False,
    "installable": True,
    'img': ['static/src/img/*.*','static/src/img/button_palete/*.*'], 
    'js': ['static/src/js/*.js','''static/lib/memento/*.js'''],
    'css': ['static/src/css/df_bi_dashboard_designer.css','static/lib/memento/Css/Test.css'],
    'qweb' : ['static/src/xml/*.xml'],
    'icon':'/df_bi/static/src/img/icon.png' 
}