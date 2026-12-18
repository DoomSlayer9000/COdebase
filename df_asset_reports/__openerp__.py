{
	 'name' : 'Desoft Asset Magnament Reports',
	 'version' : '1.0',
	 'author' : 'Desoft',
	 'website' : 'wwww.desoft.cu',
	 'category' : 'Accounting & Finance',
	 'depends' : ['df_base_web',
		'df_asset'
     ],
	 'update_xml' : [
        #'security/ir.model.access.csv',
        'wizard/df_asset_general_reports_view.xml',
		'wizard/df_asset_sub_ledger_report_view.xml',
        #'view/df_asset_report_menu.xml',
        'view/df_asset_report_new_menu.xml',
        'report/df_asset_report.xml'
     ],
	 'demo_xml' : [
     ],
	 'test' : [
     ],
	 'installable'        : 'True',
	 'active'        : 'False',
	 'auto_install'        : 'True',
}
