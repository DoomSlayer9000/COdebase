#-*- coding:utf-8 -*-
##############################################################################
{
    'name': 'PAYROLL',
    'version': '1.0',
    'category': 'HUMAN RESOURCE & ACCOUNTING',
    "sequence": 38,
    'complexity': "normal",
    'description': """
Generic Payroll system.
=======================
    * Allow to compute the salary for employees.
    
=== Functionalities ===
    * Payslip run (Pay cycle)
    * Employee accrued data update
    * Global evaluation update for salary rule computation
    * Deduction update 
    * Integrated with Holiday Management (holidays update)
    """,
    'author':'DESOFT GRM',
    'website':'http://www.grm.desoft.cu',
    'images': ['images/desoft.png', 'images/desoft-hover.png'],
    'depends': [
        'df_payroll_config',
        'df_hr_evaluation',
    ],
    'init_xml': [
        'data/df_payroll_data.xml',
        #ADD FROM df_hr_holidays 
        'data/df_payroll_holidays_data.xml',         
    ],
    'update_xml': [
        'security/df_payroll_security.xml',
        'security/ir.model.access.csv',
        'view/df_payroll_view.xml',
        'view/df_payroll_report.xml',
        'view/df_payroll_deductions_view.xml',
        #'view/df_payroll_evaluation_view.xml',# THIS FUNCTIONALITY IS NOT GENERAL, IT WILL BE USED ONLY FOR APPLICATION'S ENGINEERING IN SOMES COMPANYS.
        'workflow/df_payroll_workflow_pay_cycle.xml',
        #ADD FROM df_hr_holidays  
        'wizard/df_hr_init_config.xml',
        'view/df_payroll_holidays_menu.xml',
        'view/df_payroll_holidays_view.xml',
        'wizard/df_payroll_report_deduction_wizard_view.xml',        
        #Others
        'view/df_payroll_sc408_view.xml',
    ],
    'test': [],
    'demo_xml': [
        'demo/df_payroll_demo.xml'
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
    'active':False,
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
