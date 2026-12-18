# -*- coding: utf-8 -*-
##############################################################################
##############################################################################
{
    "name" : "Issue Change",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Issue',
    'complexity': "easy",
    "description": """ Issue Change System.
=======================
    * Allows control of the Change Incident Data. 
    
=== Functionalities ===
    * Manage Change Incident. 
    * Manage Classification Change Incident. 
    * Manage Meeting Change Incident.
    * Manage Change Incident Plan.
    * Manage Change Incident Version.
    * Manage Deployment Changes.
    * Manage Implementation Plan.
    * Manage Restoration Plan.
    """,
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': [],
    "depends" : [
        'df_issue_support', 'df_issue_problem', 'df_change_base'
    ],
    'update_xml': [    
        'security/df_issue_change_security.xml',
        'security/ir.model.access.csv', 
        'report/df_issue_change_register_reports.xml',                 
        'wizard/df_issue_change_resume_report_wizard_view.xml',
        'wizard/df_issue_change_by_classification_report_wizard_view.xml', 
        'wizard/df_issue_change_by_state_report_wizard_view.xml',
        'wizard/df_issue_version_by_classification_report_wizard_view.xml', 
        'wizard/df_issue_version_by_state_report_wizard_view.xml', 
        'view/df_issue_change_view.xml',
        'view/df_issue_change_change_view.xml',
        'view/df_issue_evaluate_change_view.xml',
        'view/df_issue_change_plan_view.xml',
        'view/df_issue_change_plan_task_view.xml',
        'view/df_issue_change_version_view.xml',
        'view/df_issue_change_meeting_view.xml',
        'view/df_issue_change_deployment_view.xml',
        'view/df_issue_change_implementation_plan_view.xml',
        'view/df_issue_change_restoration_plan_view.xml',
        'view/df_issue_change_implementation_task_view.xml',
        'view/df_issue_change_restoration_task_view.xml'
    ],
    'demo_xml': [
                # 'demo/df_issue_change_demo.xml'
                 ],
    'test': [],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
