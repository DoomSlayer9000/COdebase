# -*- coding: utf-8 -*-
##############################################################################
##############################################################################
{
    "name" : "Issue - Problem",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Issue',
    'complexity': "easy",
    "description": """ Issue Problem System.
=======================
    * Allows control of the Problems Data. 
    
=== Functionalities ===
    * Manage Problems. 
    * Manage Errors. 
    
    """,
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': [],
    "depends" : [
        'df_issue_base', 'df_issue_support'
    ],
    'update_xml': [
        # Security Section
        'security/df_issue_problem_security.xml',
        'security/ir.model.access.csv',
        # Reports Section
        'report/df_issue_problem_register_reports.xml',
        # End Reports Section
        # Wizards Section
        'wizard/df_issue_problem_by_category_report_wizard_view.xml',
        'wizard/df_issue_problem_issue_quantity_report_wizard_view.xml',
        'wizard/df_issue_problem_medium_solved_time_report_wizard_view.xml',
        # End Wizards Section
        'view/df_issue_problem_view.xml',
        'view/df_issue_error_view.xml',
        'view/df_issue_error_evaluate_view.xml',
        'view/df_issue_error_optimal_solution_view.xml',
        'view/df_issue_error_post_implementation_revision_view.xml',
        'view/df_issue_asset_view.xml'
    ],
    'demo_xml': [
                 'demo/df_issue_problem_demo.xml'
                 ],
    'test': [],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
