{
	 'name'        : 'Maintenance',
	 'version'     : '1.0',
	 "category"    : 'Maintenance',
	 'description' : 'Module to manage maintenance of equipment and locations. \n    You can manage: \n      * Maintenance Object Types \n    * Maintenance Object information  ',
	 'author'      : 'Desoft',
	 'maintainer'  : 'Desoft',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'application': True,
	 'active'      : False,
	 'depends': [
		'df_work_order', 'df_base_web'
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		'security/df_maintenance_security.xml',
		'security/ir.model.access.csv',
		'data/df_maintenance_sequence.xml',
		'workflow/df_maintenance_workflow.xml',
		'report/view/df_maintenance_report.xml',
		'report/view/df_maintenance_report.xml',
		'report/view/df_failure_report_view.xml',
		'report/view/df_maintenance_expenses_report_view.xml',
		'report/view/df_maintenance_jobs_report_view.xml',
		'report/view/df_downtime_report_view.xml',
		'report/view/df_working_time_report_view.xml',	
		'report/view/df_materials_usage_report_view.xml',				
		'view/df_maintenance_work_order_view.xml',
		'view/df_maintenance_board_view.xml',		
		'view/df_maintenance_object_view.xml',
		'view/df_maintenance_main_menu.xml',		
		
     ],
	 'demo_xml': [
		'demo/df_maintenance_demo.xml'		
     ],
	 'test': [
     ]
}
