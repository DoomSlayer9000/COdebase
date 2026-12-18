#-*- coding:utf-8 -*-
##############################################################################
{
    'name': 'PAYROLL ACCOUNT CONFIGURE',
    'version': '1.0',
    'category': 'HUMAN RESOURCE & ACCOUNTING',
    "sequence": 38,
    'complexity': "normal",
    'description': """
Generic Payroll system.
=======================
    * Allow to integrate Payroll with Account
    
=== Functionalities ===
    * Configuring account information and indicator in salary rules 
    * Journal entries generation (payment voucher from payroll)
    """,
    'author':'DESOFT GRM',
    'website':'http://www.grm.desoft.cu',
    'images': [],
    'depends': [
        'df_payroll',
        'df_account',
    ],
    'init_xml': [
         'data/df_payroll_journal.xml',
    ],
    'update_xml': [
        'security/df_payroll_account_security.xml',
        'view/df_payroll_account_view.xml',
    ],
    'test': [],
    'demo_xml': [
        'demo/df_payroll_account_demo.xml',
    ],
    'installable': True,
    'auto_install': True,
    'application': False,
    'active':False,
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
