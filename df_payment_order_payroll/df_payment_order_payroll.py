# -*- coding: utf-8 -*-
from osv import fields, osv
from tools.translate import _
import time

class df_payment_order(osv.osv):
    
    _inherit = 'df.payment.order'
    
    def __init__(self, pool, cr):
        t = tuple(['payroll', _('Payroll')]) 
        
        if t not in  self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(t)
        
        super(df_payment_order, self).__init__(pool, cr)

df_payment_order()

class df_payment_request(osv.osv):
    
    _inherit = 'df.payment.request'
    
    def __init__(self, pool, cr):
        t = tuple(['payroll', _('Payroll')]) 
        
        if t not in  self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(t)
        
        super(df_payment_request, self).__init__(pool, cr)
        
    def unlink(self, cr, uid, ids, context=None):
        
        payroll_payment_order_ids = self.search(cr, uid, [('id','in',ids),('provenance','=','payroll')], context=context, count=True)
        
        if payroll_payment_order_ids:
            raise osv.except_osv(_('Error'), _('You can not delete a payment order with provenace from payroll.'))
        
        return super(df_payment_request, self).unlink(cr, uid, ids, context=context)

df_payment_request()

class payroll_payment_request(osv.osv):
    _name = 'df.payroll.payment.request'
    _inherits = {'df.payment.request': "inherit_request_id"}

    _rec_name = 'payment_request_number'

    _defaults = {
                 'provenance': 'payroll',
    }

    _columns = {
        'inherit_request_id': fields.many2one('df.payment.request', ondelete='cascade', required=True),
        'payslip_run_id': fields.many2one('hr.payslip.run', help='Payroll linked with payment order.', string='Payslip run',ondelete='cascade',),
    }
payroll_payment_request()


class df_payslip_run(osv.osv):
    
    _inherit = 'hr.payslip.run'
    
    _columns = {
                'payroll_payment_request_ids': fields.one2many('df.payroll.payment.request', 'payslip_run_id', 'Payroll Payment Order', limit=1),
    }
    
    def generate_all_payment_requests(self, cr, uid, ids, context=None):
        """
        Generating all payment request for a list of payslip runs.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which payment requests should be generated
        @param context: context arguments, like lang, time zone

        @return: True if success generating all payment request, otherwise False
        """
        if not ids:
            return False
        
        for run_id in ids:
            pay_cycle = self.browse(cr, uid, run_id, context = context)
            
            if not pay_cycle.slip_ids:
                continue
            
            payroll = pay_cycle.payroll_id
        
            if not payroll.indicator_id:
                raise osv.except_osv('',_('"%s" payroll has not an indicator associated.')%(payroll.name))
            
            first_slip_id = False
            for slip in pay_cycle.slip_ids:
                first_slip_id = slip.id
                break
            
            if not first_slip_id:
                continue
            
            rule_id = self.pool.get('hr.payslip')._get_amount_to_pay_rule_id(cr, uid, first_slip_id, context=context)
            
            payment_request_fields = {'title':'PAY-%s'%run_id,
                                     'payroll_id': payroll.id,
                                     'salary_rule_id': rule_id,
                                     'financial_id':payroll.indicator_id.id,
                                     }
            
            self.generate_payment_request(cr, uid, pay_cycle, payment_request_fields, context=context)
        
        return True
    
    def generate_payment_request(self, cr, uid, pay_cycle, payment_request_fields, context=None):
        """
        Generating a payment request for a payslip run.

        @param cr: cursor to database
        @param uid: id of current user
        @param pay_cycle: payslip run for which payment requests should be generated
        @param payment_request_fields: payment requests fields to use
        @param context: context arguments, like lang, time zone

        @return: True if success generating a payment request, otherwise False
        """

        slip_obj = self.pool.get('hr.payslip')
        line_obj = self.pool.get('hr.payslip.line')
        
        slip_ids = slip_obj.search(cr, uid, [('payroll_id', '=', pay_cycle.payroll_id.id),
                                             ('payslip_run_id', '=', pay_cycle.id)], 
                                   context = context)
        
        line_ids = line_obj.search(cr, uid, [('slip_id', 'in', slip_ids),
                                             ('salary_rule_id', '=', payment_request_fields['salary_rule_id'])], 
                                   context = context)
        lines_lst = line_obj.browse(cr, uid, line_ids, context = context)
        
        amount = 0.00 
        resultdict = {}
        
        resultdict[0] = {'reference': payment_request_fields['title'], 
                         'financial_id': payment_request_fields['financial_id'],
                         'amount': 0.00}
        for line in lines_lst:
            amount += line.amount
            resultdict[0]['amount'] += line.amount
                 
        self.save_payment_request(cr, uid, pay_cycle, payment_request_fields['title'],  amount, resultdict, context)
        return True
        
        return True
    
    def save_payment_request(self, cr, uid, paycycle, observations, amount, lines, context=None):
        """
        Saving a payment request for a payslip run.

        @param cr: cursor to database
        @param uid: id of current user
        @param pay_cycle: payslip run for which payment requests should be saved
        @param observations: observations field for the payment request
        @param amount: amount field for the payment request
        @param lines: lines for the payment request
        @param context: context arguments, like lang, time zone

        @return: True if success saving payment request, otherwise False
        """

        order = self.pool.get('df.payment.request')
        lines_ids = [(0,0,value) for code, value in lines.items()]
        inherit_request_id = order.create(cr, uid, 
                    {
                     'payment_request_number': '',
                     'state': 'draft',
                     'observations': observations,
                     'detail_lines_ids': lines_ids,
                     'provenance': 'payroll',
                     'is_debit': True,
                     'emission_date':time.strftime('%Y-%m-%d'),
                     })
        order.payment_request_open(cr, uid, [inherit_request_id], context=context)
        self.pool.get('df.payroll.payment.request').create(cr,uid,{'inherit_request_id':inherit_request_id,
                                                                 'payslip_run_id':paycycle.id},
                                                         context=context)
        return True
    
    def close_payslip_run(self, cr, uid, ids, context=None):
        super(df_payslip_run, self).close_payslip_run(cr, uid, ids, context=context)
        self.generate_all_payment_requests(cr, uid, ids, context=context)
    
df_payslip_run()
