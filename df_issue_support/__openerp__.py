# -*- coding: utf-8 -*-
##############################################################################
##############################################################################
{
    "name" : "Issue Support",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Support',
    'complexity': "easy",
    "description": """ Issue Support System.
=======================
    * Allows control of the Support Incident Data. 
    
=== Functionalities ===
    * Manage Support Incident. 
    * Manage service orders. 
    * Find solutions in the Knowledge Base.
    * Managing Service Checks.
    * Manage Configuration Items.
    * Manage modules and versions of products.
    * Manage planned calls.
    * Manage planned visits.
    """,
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': [],
    "depends" : [
        'df_issue',
        'df_support_contract',
        'df_issue_service_order_base'
    ],
    'update_xml': [
        'security/df_issue_support_security.xml',
        'security/ir.model.access.csv',                   
        'view/df_issue_view.xml',
        'view/df_issue_cmdb_view.xml',
        'view/df_issue_visits_planned_view.xml',
        'view/df_issue_service_verification_view.xml',              
        'view/df_issue_support_serv_order_view.xml',
        'view/df_issue_support_response_view.xml',
        'view/df_issue_support_article_view.xml',
        'view/df_issue_product_module_version_view.xml',
        'view/df_issue_phonecall_planned_view.xml',
         # Wizard Section
        'wizard/df_issue_support_by_channel_wizard_view.xml',
        'wizard/df_issue_support_by_verified_service_wizard_view.xml',   
        'wizard/df_issue_support_by_partner_jasper_wizard_view.xml',     
        'wizard/df_issue_support_by_product_jasper_wizard_view.xml',
        'wizard/df_issue_support_by_department_report_wizard_view.xml',
        'wizard/df_issue_support_avg_times_report_wizard_view.xml',
        'wizard/df_issue_support_by_partner_report_wizard_view.xml',
        'wizard/df_issue_support_by_product_report_wizard_view.xml',        
        'wizard/df_issue_support_case_escalate_wizard_view.xml',
        'wizard/df_issue_support_case_escalate_supplier_wizard_view.xml',
        'wizard/df_issue_support_register_report_wizard_view.xml',
        'wizard/df_issue_support_perf_report_wizard_view.xml',
        'wizard/df_issue_support_hours_exceeded_contract_wizard_view.xml',
        'wizard/df_issue_support_planified_visits_report_wizard_view.xml', 
        #'wizard/df_issue_support_configuration_wizard_view.xml',
        # End Wizard  Section
        # Report Section
        'view/df_issue_support_report_view.xml',
        'report/df_issue_support_report_register.xml',
        
        
        
        # End Report Section
       
        
    ],
    'demo_xml': ['demo/df_issue_support_demo.xml'
                 
                 ],
    'test': [],
    'installable': True,
    'auto_install': False    
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
