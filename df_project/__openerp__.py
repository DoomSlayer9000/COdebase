{
	 'name' : 'Desoft ERP Project Management',
	 'version' : '1.0',
	 'author' : 'DESOFT CIEGO',
	 'maintainer' : 'Desoft Ciego',
	 'website' : 'www.desoft.cu',
	 'images': ['images/desoft.png', 'images/desoft-hover.png'],
	 'category' : 'DesoftERP - Project',
	 'description' : "The module allows to manage project's nomenclature." 
	 				"The module allows to you to work with the project's risk, project's members and actions",

	 'depends' : ["df_hr","project","df_change_base","project_issue", "df_crm"],
	 'init_xml' : [
     ],
	 'update_xml' : [
			'security/ir.model.access.csv',
			'view/df_project_actions_view.xml',
			'data/df_project_secuence.xml',
			'view/df_project_import_tasks_view.xml',
			'view/df_project_risk_view.xml',
			'view/df_project_nomenclators_view.xml',
			'view/df_project_role_view.xml',
			'view/df_project_view.xml',
			'view/df_project_change_request_view.xml',
			'view/df_project_nonconformity_view.xml',
			'view/df_project_requisite_view.xml',
        		'view/board_df_project_view.xml'
     ],
	 'demo_xml' : [
     ],
	 'test' : [
     ],
	 'installable': 'true',
	 'active': 'false',
	 'auto_install': 'false',
	 'license': '',
}
