# -*- coding: utf-8 -*-
'''
Created on 07/02/2014

@author: Eduardo Barea Bermudez
'''

from osv import fields, osv
from tools.translate import _

class df_payment_request_payroll_config(osv.osv):

    _name = "df.payment.request.payroll.config"
    _description = "Payroll- Payment Order"
    _order = "title"
    _rec_name = "title"
    _columns = {
        'title'  : fields.char('Payment Order Title', size=20),
        'payroll_id': fields.many2one('hr.payroll', 'Payroll', required=True), 
        'salary_rule_id':fields.many2one('hr.salary.rule', 'Salary Rule', required=True),
        'payment_request_type_id': fields.many2one('df.payment.request.type', 'Payment order type',# required=True,
                                         help='Type associated with the payment order.'),
        'supplier_id': fields.many2one('res.partner', 'Supplier', 
                                        help='Supplier who is making the request for payment.', 
                                        domain="['|', ('supplier', '=', True), ('employee', '=', True)]"),
        'supplier_bank_account_id':fields.many2one('res.partner.bank',
                                                     'Supplier bank account'),
        'bank_account_id': fields.many2one('res.partner.bank', 'Company bank account', #required=True,
                                           help='Bank account prognosis.'),
        'financial_id': fields.many2one('df.indicator', 'Indicator',
                                        domain="[('type', '=', 'normal')]", required=True),
        'is_by_employee': fields.boolean('Lines by employee', 
                                         help='If its checked, indicates that payment order line is by employee'),
        'partner_company_id':
                    fields.integer('Partner company', store=False,
                                   invisible=True),
    }

    def _set_partner_company_id(self, cr, uid, context=None):
        user_obj = self.pool.get('res.users').browse(cr, uid, uid,
                                                     context=context)
        return user_obj.company_id.partner_id.id

    _defaults = {
        'partner_company_id': _set_partner_company_id,
        }
        
    def onchange_supplier(self, cr, uid, ids, supplier_id = False, context=None):

        return {'value':{'supplier_bank_account_id': None}}
        
df_payment_request_payroll_config()

class df_payslip_run(osv.osv):
    
    _inherit = 'hr.payslip.run'
    
    def generate_payment_request_by_config(self, cr, uid, pay_cycle, treasury_id, context=None):
        
        treasury_obj = self.pool.get('df.payroll.treasury')
        slip_obj = self.pool.get('hr.payslip')
        line_obj = self.pool.get('hr.payslip.line')
        
        if treasury_id:
            treasury_obj = self.pool.get('df.payroll.treasury')
            treasury = treasury_obj.browse(cr, uid, treasury_id, context = context)
            
            slip_ids = slip_obj.search(cr, uid, [('payroll_id', '=', pay_cycle.payroll_id.id),
                                                 ('payslip_run_id', '=', pay_cycle.id)], 
                                       context = context)
            
            line_ids = line_obj.search(cr, uid, [('slip_id', 'in', slip_ids),
                                                 ('salary_rule_id', '=', treasury.salary_rule_id.id)], 
                                       context = context)
            lines_lst = line_obj.browse(cr, uid, line_ids, context = context)
            
            amount = 0.00 
            resultdict = {}
            
            if treasury.is_by_employee:
                for line in lines_lst:
                    amount += line.amount
                    if resultdict.has_key(line.employee_id.id):
                        detail = resultdict[line.employee_id.id]
                        detail['amount'] += line.amount   
                    else:
                        resultdict[line.employee_id.id] = {'reference': treasury.title, 
                                                           'financial_id': treasury.financial_id.id,
                                                           'amount': line.amount}
            else:
                resultdict[0] = {'reference': treasury.title, 
                                 'financial_id': treasury.financial_id.id,
                                 'amount': 0.00}
                for line in lines_lst:
                    amount += line.amount
                    resultdict[0]['amount'] += line.amount
                     
            self.save_payment_request(cr, uid, pay_cycle, treasury.title,  amount, resultdict, context)
            return True
        
        return False
    
df_payslip_run()