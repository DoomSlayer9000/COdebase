#-*- coding:utf-8 -*-
##############################################################################
{
    'name': 'PAYROLL CONFIGURE',
    'version': '1.0',
    'category': 'HUMAN RESOURCE & ACCOUNTING',
    "sequence": 38,
    'complexity': "expert",
    'description': """
Generic Payroll system.
=======================
    * Allow to configure the system for compute the employee salary.
    
=== Functionalities ===
    * Salary structures, Salary rules, Payrolls / Payrolls validation,
    * Salary rule categories, Subtotal definitions 
    * Deduction types, Holidays upgrade
    * Contribution registers
    """,
    'author':'DESOFT GRM',
    'website':'http://www.grm.desoft.cu',
    'images': [],
    'depends': [
        'df_hr_prepayroll',
        'decimal_precision',
        'df_hr_holidays',
    ],
    'init_xml': [
        'view/df_payroll_menu.xml',
        'data/df_payroll_config_data.xml',
        'data/df_payroll_config_salary_rules_data.xml',
        'data/df_payroll_config_reports_data.xml',
    ],
    'update_xml': [
        'security/df_payroll_config_security.xml',
        'security/ir.model.access.csv',
        'view/df_payroll_menu.xml',
        'view/df_payroll_config_view.xml',
        'view/df_payroll_deductions_config_view.xml',
        'view/df_payroll_holidays_view.xml',
        'view/df_payroll_subtotal_view.xml',
        'view/df_payroll_report_config_view.xml',
    ],
    'test': [],
    'demo_xml': [
        'demo/df_payroll_config_demo.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
    'active':False,
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
