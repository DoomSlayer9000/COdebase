{
'name': 'Desoft Asset Magnament',
'version': '1.0',
'author': 'Desoft',
'website': 'wwww.desoft.cu',
'category': 'Accounting & Finance',
'js': [
    'static/src/js/views.js',
],
'depends': [
    'df_hr',
    'df_account',
    'df_base',
    'df_base_web',
    'account_asset',
    
    #fix Martha last commit doint security change: association of hr.timesheet.employee.accunt
    'df_hr_timesheet',
],
'init_xml': [
    'data/df_asset_journal_sequence.xml',
    'data/df_asset_category.xml',
    'data/df_asset_move_category.xml',
    'data/df_asset_resource_category.xml',
    'data/df_move_sequence.xml',
    'data/df_asset_request_sequence.xml',
    'data/df_technical_state.xml',
    'data/df_module_asset_data.xml',
    'data/df_asset_month_data.xml'
],
'update_xml': [
    'security/account_asset_security.xml',
    'security/ir.model.access.csv',
    'workflow/account_asset_depreciation_line_workflow.xml',
    'view/df_area_view.xml',
    'view/df_asset_view.xml',
    'view/df_asset_move_view.xml',
    'view/df_technical_state_view.xml',
    'view/df_asset_board_view.xml',
    'view/df_account_asset_invoice_view.xml',
    #'wizard/df_account_report_responsibility_act_view.xml',
    'wizard/df_initial_load_asset_view.xml',
    'wizard/df_close_initial_loading_asset_view.xml',
    'wizard/df_automatic_depreciation_asset_view.xml',
    'wizard/df_asset_module_view.xml',
    'report/df_account_asset_report_view.xml',
    'report/df_asset_asset_sub_ledger_view.xml',
    'report/df_asset_report.xml',
    'report/df_sub_ledger_permanent_plant_view.xml',
    'report/df_sub_ledger_building_construct_view.xml',
    'report/df_sub_ledger_furniture_others_view.xml',
    'report/df_sub_ledger_animals_report_view.xml',
    'report/df_sub_ledger_equipment_report_view.xml',
    'view/df_asset_new_menu.xml'
],
'demo_xml': [
],
'test': [
],
'installable': 'True',
'active': 'False',
'auto_install': 'false',
'application': True
}
