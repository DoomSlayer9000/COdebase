#-*- coding:utf-8 -*-
'''
Created on 12/07/2012

@author: bedael
'''
from osv import fields, osv
import re

from tools.translate import _

class df_payroll_res_company(osv.osv):
    
    _inherit = "res.company"
    _columns = {
        'property_payroll_payable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Payroll for pay",
            view_load=True,
            #domain="[('type', '=', 'payable')]"
            ),
        'property_diverse_account_payable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Diverse account for pay (CUC)",
            view_load=True,
            #domain="[('type', '=', 'receivable')]"
            ),
    }

df_payroll_res_company()

