# -*- coding: utf-8 -*-
import datetime
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_document \
                                    import register_document_type
from openerp.addons.df_finance.df_finance_document import CASH_DOCUMENTS

register_document_type('cash', 'petty_payment_voucher',
                           desc='Petty Payment Voucher',
                           same_cash_fund=True,
                           references=['advanced_petty_payment'],
                           references_state={
                             'advanced_petty_payment': ['pend_liquidate']},
                           reference_id='parent_cash_id')


class df_petty_payment_voucher(osv.osv):
#    petty payment voucher - vale pagos menores
    _name = 'df.cash.document'
    _description = 'Petty Payment Voucher'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.tipo = context.get('type')
        res = super(df_petty_payment_voucher, self).\
                                    _status_bar(cr, user, context)
        if self.tipo == 'petty_payment_voucher':
            res.insert(1, ('pend_reimbursement',
                           _('Pending to Reimbursement')))
            res.insert(2, ('reimbursement', _('Reimbursement')))
        return res

    def _check_amount(self, cr, uid, ids, context=None):
        for document in self.browse(cr, uid, ids, context=context):
            if document.fund_type_id.maximum_amount == 0:
                return True
            elif document.amount > document.fund_type_id.maximum_amount:
                return False
            return True

    _columns = {
                 # liquidacion o no
            'liquidation':
                fields.boolean('Liquidation',
                    help="If checked means he wants to liquidate an advance")
    }

    _constraints = [
        (_check_amount, 'Error ! The total amount can not exceed '
            'the maximum amount.', ['amount']),
        ]

    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        if context.get('type', False) and \
                    vals.get('advanced_petty_payment_ids', False):
            if context['type'] == 'petty_payment_voucher' and \
                vals['advanced_petty_payment_ids'][0][2].__len__() != 0:
                context.update({
                        'force_sync': ['petty_payment_voucher']
                    })
        res = super(df_petty_payment_voucher, self).create(cr, uid, vals,
                                                               context=context)
        if context.get('force_sync'):
            context.pop('force_sync', None)
        return res

    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
        if ids:
            this_doc = self.browse(cr, uid, ids[0], context=context)
            if context.get('type', False) and \
                        this_doc.advanced_petty_payment_ids:
                if context['type'] == 'petty_payment_voucher' and \
                    this_doc.advanced_petty_payment_ids.__len__() != 0:
                    context.update({
                            'force_sync': ['petty_payment_voucher']
                        })
        res = super(df_petty_payment_voucher, self).write(cr, uid, ids, vals,
                                                               context=context)
        if context.get('force_sync'):
            context.pop('force_sync', None)
        return res

    def petty_pending_reimbursement_precondition(self, cr, uid, ids,
                                                                context=None):
        if context is None:
            context = {}
        this_doc = self.browse(cr, uid, ids[0], context=context)
        for line_doc in this_doc.advanced_petty_payment_ids:
            date_of_receipt = datetime.datetime.strptime( \
                                        line_doc.date_of_receipt, '%Y-%m-%d')
            emission_date = datetime.datetime.strptime( \
                                        this_doc.emission_date, '%Y-%m-%d')
            due_date = datetime.datetime.strptime( \
                                        line_doc.due_date, '%Y-%m-%d')
            if date_of_receipt > emission_date or emission_date > due_date:
                raise osv.except_osv(_('Error'),
                  _('Dates are not chronologically correct'))
        check = False
        for line in  this_doc.line_ids:
            if line.amount_used > 0:
                check = True
                break
        if not check:
            raise osv.except_osv(_('Error'),
                  _('At less one concept must have an used amount associated '
                      'otherwise you have to return the advanced'))
        return True

    def doc_pend_reimbursement(self, cr, uid, ids, context=None):
        if self.petty_pending_reimbursement_precondition(cr, uid, ids,
                                                         context=context):
            global CASH_DOCUMENTS
            vals = {}
            topend_reimbursement = []
            finance_ids = []
            for doc in self.browse(cr, uid, ids, context=context):
                if doc.type in CASH_DOCUMENTS \
                        and doc.type in ['petty_payment_voucher']:
                    topend_reimbursement.append(doc.id)
                    finance_ids.append(doc.document_id.id)
#                    vals['state'] = 'liquidated'
#                    vals['status_bar'] = 'liquidated'
                    vals['settlement_date'] = doc.emission_date
                    vals['liquidated_by'] = \
                     doc.delivered_by._table_name + ',' + \
                                            str(doc.delivered_by._id)
                    context.update({'type': 'advanced_petty_payment'})
                    date = doc.emission_date
                    for child in doc.child_cash_ids:
                        self.write(cr, uid, [child.id], vals, context=context)
#                        self.pool.get('df.finance.document'). \
#                          _create_status_history(cr, uid,
#                                                 [child.document_id.id],
#                                                        'liquidated', date,
#                                                        '', context=context)
                        self.pool.get('df.cash.document').doc_liquidate(
                                                        cr, uid, [child.id],
                                                              context=context)
            if topend_reimbursement:
                context.update({'type': 'petty_payment_voucher'})
                talonary_data = self.pool.get('df.finance.document').\
                    _setting_talonary_sequence(cr, uid, [doc.document_id.id],
                                                context=context)
                self.write(cr, uid, ids, {'code': talonary_data['next_val'],
            'state': 'pend_reimbursement', 'status_bar': 'pend_reimbursement',
                                'talonary_id': talonary_data['talonary_id']},
                                                              context=context)
                self.pool.get('df.finance.document'). \
                            _create_status_history(cr, uid, finance_ids,
                                                   'pend_reimbursement', date,
                                                        '', context=context)
            return True

df_petty_payment_voucher()
