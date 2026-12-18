#-*- coding:utf-8 -*-
from osv import fields, osv
from tools.translate import _


class df_payroll_cash(osv.osv):
    _inherit = 'hr.payslip.run'

    def _all_slip_paid(self, cr, uid, ids, field_name, args, context=None):
        result = {}
        for paysliprun in self.browse(cr, uid, ids, context=context):
            result[paysliprun.id] = {'amount_total': 0.0, 'amount_paid': 0.0}
            for slip in paysliprun.slip_ids:
                result[paysliprun.id]['amount_total'] += slip.amount_to_pay
                if slip.payed:
                    result[paysliprun.id]['amount_paid'] += slip.amount_to_pay
        return result

    _columns = {
#        'payed': fields.function(_all_slip_payed,
#                                 fnct_search=_all_slips_payed_search,
#                                 type='boolean',
#                                 string='Payed',
#                                 method=True),
        'payed': fields.boolean(string='Payed'),
        'ready_to_pay': fields.boolean(string='Ready to pay'),
        'amount_total': fields.function(_all_slip_paid, multi='amount_paid',
                                        type='float',
                                        string='Amount Total',
                                        method=True),

        'amount_paid': fields.function(_all_slip_paid, multi='amount_paid',
                                        type='float',
                                        string='Amount Paid',
                                        method=True),
        }

    _defaults = {
         'payed': False,
         'ready_to_pay': False,
        }

    def set_paid(self, cr, uid, ids, context=None):
        payslip = self.pool.get('hr.payslip')
        for paysliprun in self.browse(cr, uid, ids, context=context):
            slip_ids = [slip.id for slip in paysliprun.slip_ids]
            if slip_ids:
                payslip.write(cr, uid, slip_ids, {'payed': True},
                              context=context)

        return True

    def set_paid_run(self, cr, uid, ids, context=None):
        # obtain the view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_payroll_cash',
                                   'df_payroll2cash_wizard_form_view')
        value = {}
        # retrieve the associated view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # create the respective action wizard that must be launched
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id, 'active_ids': ids})
            value = {
                'name': _("Payroll 's Cash"),
                'view_type': 'form',
                'view_mode': 'form,tree',
                'res_model': 'df.payroll2cash.wizard',
                'view_id': False,
                'context': context,
                'views': [(view_id, 'form')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'nodestroy': True
                }
        return value

        return True

df_payroll_cash()


class df_payroll_slip(osv.osv):
    _inherit = 'hr.payslip'
    _columns = {
        'payed': fields.boolean('Payed', required=False,
                               readonly=True),
        }

    def set_paid(self, cr, uid, ids, context=None):
        return self.write(cr, uid, ids, {'payed': True}, context=context)

    def set_unpaid(self, cr, uid, ids, context=None):
        return self.write(cr, uid, ids, {'payed': False}, context=context)

df_payroll_slip()


class df_payment_request_cash_inherited(osv.osv):
    _name = 'df.payment.request'
    _inherit = 'df.payment.request'

    _columns = {
                }

    def payment_request_paid(self, cr, uid, ids, context=None):
        _ids = [instance.id for instance in self.browse(cr, uid, ids,
                                                        context=context)
                    if instance.provenance == 'payroll'] or []
        super(df_payment_request_cash_inherited, self).payment_request_paid(cr,
                                                    uid, ids, context=context)
        if _ids:
            cpo = self.pool.get('df.payroll.payment.request')
#            inherit_order_id many con la OP en la delegacion OP-N
            rpo_ids = cpo.search(cr, uid, [('inherit_request_id', 'in', _ids)],
                                 context=context)
            for po in cpo.browse(cr, uid, rpo_ids, context=context):
#            payslip_run_id many con la nomina en la delegacion OP-N
                if po.payslip_run_id:
                    po.payslip_run_id.write({'ready_to_pay': True},
                                         context=context)
        return True

df_payment_request_cash_inherited()
