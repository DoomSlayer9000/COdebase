{
    'name': 'Internal Control Process Management',
    'version': '1.0.0',
    'author': 'Desoft Cuba.',
    'maintainer': 'Desoft Cuba',
    'category': 'Internal Control',
    "website": "http://www.notdefined.com",
    "depends": [
        'df_internal_control_base',
    ],

    "description":
            """ERP enterprise solutions application on Cuba perspective.""",
    "init_xml": [
         'data/df.internal.control.key.process.value.csv'
    ],

    "update_xml": [
        'security/ir.model.access.csv',
        'view/df_internal_control_organizational_unit_view.xml',
        'view/df_internal_control_objective_general_view.xml',
        'view/df_internal_control_process_view.xml',
        'view/df_internal_control_subprocess_view.xml',
        'view/df_internal_control_security_subprocess_access_view.xml',
        'view/df_internal_control_possiblenemanif_view.xml',
        'view/df_internal_control_activity_view.xml',
        'view/df_internal_control_objective_general_view.xml',
        'view/df_internal_control_objective_specific_view.xml',
        'view/df_internal_control_process_management_board_view.xml',
        'view/df_internal_control_responsible_organizational_unit_view.xml',
        'view/df_internal_control_responsible_process_view.xml',
        'view/df_internal_control_responsible_subprocess_view.xml',
        # 'view/df_internal_control_historical_objective_general_view.xml',
        'view/df_internal_control_operation_view.xml',
        'view/df_internal_control_objective_strategic_view.xml',
        'view/df_internal_control_key_process_view.xml',
        'view/df_internal_control_key_subprocess_view.xml',
        'view/df_internal_control_nomenclature_view.xml',
        # 'wizard/df_internal_control_move_objective_historical_view.xml',
        'wizard/df_internal_control_delete_models.xml',
        'report/df_internal_control_process_report_view.xml',
        'report/df_internal_control_subprocess_report_view.xml',
        'report/df_internal_control_objective_general_report_view.xml',
        'report/df_internal_control_objective_specific_report_view.xml',
        'report/df_internal_control_possiblenemanif_report_view.xml',
        'report/df_internal_control_activity_report_view.xml',
        'report/df_internal_control_organizational_unit_report_view.xml',
        'report/df_internal_control_responsible_each_organizational_unit_report_view.xml',
        'report/df_internal_control_responsible_each_process_report_view.xml',
        'report/df_internal_control_responsible_each_subprocess_report_view.xml',
        'report/df_internal_control_subprocess_access_report_view.xml',
    ],
    'demo_xml': [
         'demo/df_internal_control_process_management_demo.xml'
    ],
    'test': [],
    'installable': True,
    'active': False,
    'application': True
}
