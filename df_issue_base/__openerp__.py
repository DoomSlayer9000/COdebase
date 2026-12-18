# -*- coding: utf-8 -*-
##############################################################################
##############################################################################
{
    "name" : "Issue Base",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Issue',
    'complexity': "easy",
    "description": """ Issue Base System.
=======================
    * Allows control of the Base Incident Data. 
    
=== Functionalities ===
    * Manage Incident Base. 
    * Manage service orders. 
    * Find solutions in the Knowledge Base.
    """,
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': [],
    "depends" : ['df_issue', 'df_issue_service_order_base', 'df_contract'],
    'update_xml': [
        #'view/df_issue_view.xml',
        
        'security/ir.model.access.csv',
        'view/df_issue_base_view.xml',
#        'view/df_issue_activity_view.xml',
        'view/df_issue_article_view.xml',
#        'view/df_issue_contract_view.xml',
#        'view/df_issue_kb_view.xml',
        'view/df_issue_response_view.xml',        
        'view/df_issue_menu.xml',
        'view/df_issue_base_serv_order_view.xml',
        'wizard/df_issue_base_by_department_report_wizard_view.xml',
        'wizard/df_issue_base_service_order_print_wizard_view.xml',	
        'report/df_issue_base_register_reports.xml',
        'wizard/df_issue_base_and_channel_response_wizard_view.xml',
		'wizard/df_issue_base_by_channel_wizard_view.xml',
        'wizard/df_issue_base_case_escalate_wizard_view.xml',
        'view/df_issue_base_report_view.xml',       
        
    ],
    'demo_xml': [
         'demo/df_issue_base_demo.xml'        
    ],
    'test': [],
    'installable': True,
    'auto_install': False
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:


