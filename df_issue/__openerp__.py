# -*- coding: utf-8 -*-
##############################################################################
##############################################################################
{
    "name" : "Issue",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Issue',
    'complexity': "easy",
    "description": """ Generic Issue system.
=======================
    * Allows control overall incident data. 
    
=== Functionalities ===
    * Generic control the incident. 
    * Perform data validations. 
    * Calculate the time of incident response, solution and close
    """,
    'website': 'http://www.desoft.cu',
    'images' : [],
    'init_xml': [],
    "depends" : ['df_base','df_hr_base', 'df_base_web',  'df_crm',
                 'crm_helpdesk'],
                 
    'update_xml': ['security/df_issue_security.xml',
                   'security/ir.model.access.csv',
                   'view/df_issue_configuration_view.xml', 
                   'view/main_menu.xml',
                   'view/df_issue_configuration_menu.xml',                  
                   'data/df_issue_configuration_data.xml',  
                   'wizard/df_issue_support_configuration_wizard_view.xml',
                   #'wizard/df_issue_support_configuration_wizard_view.xml',            
                   ],
    'demo_xml': [
      'demo/df_issue_demo.xml'           
        ],
    'test': [],
    'installable': True,
    'auto_install': True
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:


