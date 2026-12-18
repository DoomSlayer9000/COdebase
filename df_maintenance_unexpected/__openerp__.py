{
	 'name'        : 'Unexpected Maintenance',
	 'version'     : '1.0.0',
	 "category"    : 'Maintenance',
	 'description' : '    Module to manage work requests issued to a maintenance order    ',
	 'author'      : 'Desoft',
	 'maintainer'  : 'Desoft',
	 'website'     : 'www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'active'      : False,
	 'depends': [
		'df_maintenance'
     ],
	 'init_xml': [
     ],
	 'update_xml': [
				'security/ir.model.access.csv',	
				'report/view/df_maintenance_unexpected_report.xml',			
				'data/df_maintenance_unexpected_sequence.xml',
				'view/df_maintenance_request_view.xml',	
				'view/df_maintenance_work_order_view.xml',								
		        'view/df_maintenance_unexpected_main_menu.xml',
		        'view/df_maintenance_unexpected_board_view.xml',		        
		        'wizard/view/df_maintenance_work_order_assign_view.xml' 		        	
     ],
     'demo_xml': [
				'demo/df_maintenance_unexpected_demo.xml'
     ],
	 'test': [
     ]
}
