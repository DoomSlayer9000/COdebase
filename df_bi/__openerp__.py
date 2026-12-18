{
	 'name'        : 'Business Intelligence',
	 'version'     : '0.1',
	 'category'    : 'Business Intelligence',
	 'description' : 'Business Intelligence module powered by Cubes - https://github.com/Stiivi/cubes',
	 'author'      : 'Desoft Cuba.',
	 'maintainer'  : '',
	 'website'     : 'http://www.notdefined.com',
	 'installable' : True,
	 'active'      : False,
	 'depends': ["df_base","df_base_web"],
	 'init_xml': [
     ],
	 'update_xml': [
				
		'wizard/df_bi_wizard.xml',
		'view/df_bi_fact_view.xml',
		'view/df_bi_cube_view.xml',		
		'security/df_bi_security.xml',
		'security/ir.model.access.csv',
		'view/df_main_menu.xml',
		'wizard/df_bi_export_data_view.xml',
		'wizard/df_bi_import_data_view.xml'
		
     ],
	 'demo_xml': [
				
		'demo/df_bi_demo.xml'
		
     ],
     "external_dependencies" : {
        'python' : ['cubes','brewery'],
   	 },
	 'test': [
     ],
     'application':True,
     'icon':'/df_bi/static/src/img/icon.png',
     'js': ['static/src/js/*.js','static/lib/*.js'],    
}
