{
    'name': 'Internal Control Risk',
    'version': '1.0.0',
    'author': 'Desoft Cuba.',
    'maintainer': 'Desoft Cuba',
    'category': 'Internal Control',
    "website": "http://www.notdefined.com",
    "depends": [
                'df_internal_control_process_management',
    ],
    "description":
        """ERP enterprise solutions application on Cuba perspective.""",
    "init_xml": [
                 'data/df.internal.control.assessment.frequency.csv',
                 'data/df.internal.control.assessment.impact.csv',
                 'data/df.internal.control.assessment.level.detection.csv',
                 'data/df.internal.control.assessment.priority.level.csv',
                 'data/df.internal.control.assessment.type.risk.csv',
    ],

    "update_xml": [
                    'security/ir.model.access.csv',
                    'view/df_internal_control_risk_view.xml',
                    # 'view/df_internal_control_historical_risk_view.xml',
                    'view/df_internal_control_risk_prevention_plan_view.xml',
                    'view/df_internal_control_risk_measurement_plan_view.xml',
                    'view/df_internal_control_risk_priority_level_view.xml',
                    'view/df_internal_control_risk_map_view.xml',
                    'view/df_internal_control_risk_board_view.xml',
                    'view/df_internal_control_risk_measurement_evaluation_view.xml',
                    'view/df_internal_control_risk_prevention_plan_risk_consult_view.xml',
                    'view/df_internal_control_risk_prevention_plan_illegalities_view.xml',
                    'view/df_internal_control_model_prevention_plan_view.xml',
                    # 'wizard/df_internal_control_move_risk_historical_view.xml',
                    'report/df_internal_control_risk_report_view.xml',
                    'report/df_internal_control_prevention_plan_report_view.xml',
                    'report/df_internal_control_risk_map_report_view.xml',
                    'report/df_internal_control_measurement_plan_report_view.xml',
                    'report/df_internal_control_prevention_plan_illegalities_report_view.xml',
                    'report/df_internal_control_prevention_plan_risk_report_view.xml',
                    'report/df_internal_control_risk_priority_level_report_view.xml',
                    'report/df_internal_control_model_prevention_plan_report_view.xml',
    ],
    'demo_xml': [
                 'demo/df_internal_control_risk_demo.xml'
    ],
    'installable': True,
    'active': False,
    'application': True
}
