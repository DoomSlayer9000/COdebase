# -*- coding: utf-8 -*-
{
    'name': "Employee's Directory",
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human Resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png', ],
    "depends": ['df_base', 'df_base_web', 'hr', ],
    "description": """
Employee's Directory covers:
============================
* Employees  
* Salary Groups
* Positions
* Jobs
* Departments

Creates a dashboard that includes:
=================================
* List of employees per gender
* List of employees per skin color
* List of employees's today birthday

For the correct use of this module you have to define in the 
following order these concepts:
    * Salary Groups
    * Positions
    * Departments 
    * Jobs
    * Employees
        
This module allows you to manage the previous concepts in your company. 
                   """,                        
    "init_xml": ['data/df_hr_base_data.xml',
                 'data/df_hr_classifier_data.xml'],
    "update_xml": [
         'security/df_hr_base_security.xml',
         'security/ir.model.access.csv',
         'security/ir_rule.xml',
         'report/df_hr_base_report_view.xml',
         'wizard/df_hr_init_config.xml',
         'view/df_resource_view.xml',
         'view/df_department_view.xml',
         'view/df_hr_employee_view.xml',
         'view/df_hr_company_view.xml',
         'view/df_hr_classifier_view.xml',
         'view/df_hr_job_view.xml',
         'view/df_hr_base_menu.xml',
         'view/df_hr_classifier_menu.xml',
         'view/df_hr_job_menu.xml',
         'view/df_hr_base_board_view.xml',
     ],
    'demo_xml': ['demo/df_hr_base_demo.xml'],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False
}

