{
    'name': 'Internal Control Base',
    'version': '1.0.0',
    'author': 'Desoft Cuba.',
    'maintainer': 'Desoft Cuba',
    'category': 'Internal Control',
    "website": "http://www.notdefined.com",
    "depends": [
            'df_hr_base',
    ],
    "description":
        """ERP enterprise solutions application on Cuba perspective.""",
    "init_xml": [
        'data/df.internal.control.type.rule.evaluation.csv',
        'data/df.internal.control.state.measurement.csv',
    ],
    "update_xml": [
        'security/df_internal_control_security.xml',
        'security/ir.model.access.csv',
        'view/main_menu.xml',
        'view/df_internal_control_measurement_evaluation_view.xml',
        'view/df_internal_control_measurement_evaluation_workflow.xml',
        'view/df_internal_control_revision_comment_view.xml',
        'report/df_internal_control_evaluation_measurement_report_view.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'active': False,
    'application': False
}
