{
	 'name'        : 'Business Intelligence Viewer',
	 'version'     : '0.1',
	 'category'    : 'Business Intelligence',
	 'description' : ' ERP enterprise solutions application on Cuba perspective ',
	 'author'      : 'Desoft Cuba.',
	 'maintainer'  : '',
	 'website'     : 'http://www.notdefined.com',
	 'license'     : '',
	 'installable' : True,
	 'active'      : False,
	 'depends': ["df_bi_cube_designer"
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		'view/df_bi_viewer_view.xml',		
		'view/df_bi_filter_view.xml',		
		'security/ir.model.access.csv',
		'view/df_bi_viewer_menu.xml'
     ],
	 'demo_xml': [
	   'demo/df_bi_viewer_demo.xml'
     ],
	 'test': [
     ],
     'images': ['static/src/img/*.*'], 
     'js': ['static/src/js/*.js','static/lib/*.js'],    
     'css': ['static/src/css/*.css'],
     'qweb' : ['static/src/xml/*.xml'],
     'icon':'/df_bi/static/src/img/icon.png'
}
