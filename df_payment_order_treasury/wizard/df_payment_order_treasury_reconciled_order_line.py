# -*-coding:utf-8-*-

from osv import osv, fields
from tools.translate import _
from datetime import datetime
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_payment_order_treasury_reconciled_order_line(osv.osv_memory):
    """."""

    _name = 'df.payment.order.treasury.reconciled.order.line'

    _columns = {
                'amount':
                    fields.float('Amount', required=True, readonly=True,
                    help="Total amount to be reconciled."),
                'move_line1_account_id':
                    fields.many2one('account.account', 'Account 1',
                                    required=True, readonly=True),
                'company_account_id':
                    fields.many2one('account.account', 'Account 2',
                                    required=True),
#                'company_childs_account_id': fields. \
#                        related('company_account_id', 'child_id',
#                                type='many2many', string="Children"),
                }

    _defaults = {
                 'move_line1_account_id': lambda self, cr, uid,
                                context: context.get('move_line1_account_id'),
                 'company_account_id': lambda self, cr, uid,
                                context: context.get('company_account_id'),
                 'amount': lambda self, cr, uid,
                                            context: context.get('amount'),
        }

    def open_reconciled_payment_order_line(self, cr, uid, ids, fin_doc_id,
                                                        data, context=None):
        """Show the wizard with the information of the detail line must be
        reconciled."""

        if context is None:
            context = {}
        model = context.get('model')
#        detail_line = self.pool.get(model).browse(cr, uid,
#                                             detail_line_id, context=context)
        fin_doc_obj = self.pool.get('df.finance.document').browse(cr, uid,
                                                fin_doc_id, context=context)
#        if model in ['df.payment.order.line']:
#            parent = detail_line.payment_order_id
#        else:
#            parent = detail_line.payment_request_id
        move_line1_account_id = fin_doc_obj.line_ids[0].pay_ord_line_id. \
                                                    move_line1_id.account_id
        company_account_id = fin_doc_obj.company_id. \
                                        income_currency_exchange_account_id.id
        amount = 0
        for line in data['lines']:
            amount += line['descount']
        move_line1_account_id = move_line1_account_id.id
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_payment_order_treasury',
                                'df_order_treasury_reconciled_order_line_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        title = _("Reconciled detail line")
        value = {
                'name': title,
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.payment.order.treasury.reconciled.order.line',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {
                            'model': model,
                            'fin_doc_id': fin_doc_id,
                            'reconciles_lines': data['lines'],
#                            'detail_line_id': detail_line_id,
                            'move_line1_account_id': move_line1_account_id,
                            'company_account_id': company_account_id,
                            'amount': amount,
                            'data': data
                            }
                 }
        return value

    def payment_order_line_reconciled(self, cr, uid, ids, context=None):
        """Create an accounting move line."""

        lines = context.get('reconciles_lines')
        state_to = context.get('data').get('state_to')
        date = context.get('data').get('date')
        observations = context.get('data').get('observations')
        pool_account_move = self.pool.get('account.move')
        finc_doc = self.pool.get('df.finance.document').browse(cr, uid,
                                                 context.get('fin_doc_id'),
                                                            context=context)
        mov_id_list = []
        for line in lines:
            model = line['model']
            detail_line = self.pool.get(model).browse(cr, uid, line['id'],
                                                            context=context)
            if model in ['df.payment.order.line']:
                parent = detail_line.payment_order_id
            else:
                parent = detail_line.payment_request_id
            partner_id = parent.partner_id.id
            move_obj = False
            account_id = context.get('move_line1_account_id')  # EB
            account2_id = context.get('company_account_id')  # 698
            indicator_id = detail_line.financial_id.id
            account_analytic_id = detail_line.account_analytic_id.id
            credit = 0.0  # EB
            debit = 0.0  # EB
            credit2 = 0.0  # 698
            debit2 = 0.0  # 698
            if detail_line.nature == 'credit':
                debit = line['descount']
                credit2 = line['descount']
            else:
                debit2 = line['descount']
                credit = line['descount']
            move_line1_values = {
                                  'move_id': move_obj,
                                  'name': _("Finance reconciled account move line ") +
                                                         '1',
                                  'account_id': account_id,
                                  'partner_id': partner_id,
                                  'debit': debit, #credit,  #debit,
                                  'credit': credit, #debit,  #credit,
                                  'indicator_id': indicator_id,
                                  'analytic_account_id': account_analytic_id,
                                }
            move_line2_values = {
                                  'move_id': move_obj,
                                  'name': _("Finance reconciled account move line ") +
                                                         '2',
                                  'account_id': account2_id,
                                  'partner_id': partner_id,
                                  'debit': debit2, # credit2,  #debit2,
                                  'credit': credit2, # debit2,  #credit2,
                                  'indicator_id': indicator_id,
                                  'analytic_account_id': account_analytic_id,
                                }
            journal_id = finc_doc.company_bank_account_id. \
                                    journal_id.id
            if not journal_id:
                raise osv.except_osv(_('Error !'),
                            _("Please, you must define a journal in the "
                            "company bank account of the financial document."))
            periods = self.pool.get('account.period').find(cr, uid, date,
                                                            context=context)
            period_id = False
            if periods:
                for period in self.pool.get('account.period').browse(cr, uid,
                                                    periods, context=context):
                    if period.date_start != period.date_stop:
                        period_id = period.id
                if not period_id:
                    raise osv.except_osv(_('Error !'),
                            _("There are not a period defined."))
            else:
                raise osv.except_osv(_('Error !'),
                            _("There are not a period defined."))
            narration = _('Finance document type') + ' ' + \
                    _('with nature ') + finc_doc.nature + ' ' + \
                    _('in the state ') + state_to + ' ' + \
                    _('and date ') + date
            name = _('finance_document') + '/' + finc_doc.code + '/' + \
                               date
            ref = ""
            if name:
                ref = name.replace('/', '')
            module = ''
            if finc_doc.type in DOCUMENT_GROUP['bank']:
                module = 'bank'
            elif finc_doc.type in DOCUMENT_GROUP['cash']:
                module = 'cash'
            if finc_doc.type in DOCUMENT_GROUP['treasury']:
                module = 'treasury'
            move_values = {
                                'journal_id': journal_id,
                                'period_id': period_id,
                                'date': date,
                                'narration': narration,
                                'module': module,
                                'name': name,
                                'ref': ref,
                                'state': 'draft',
                                'line_id': [(0, 0, move_line1_values),
                                            (0, 0, move_line2_values)],
                                }
            move_obj_id = pool_account_move.create(cr,
                                        uid, move_values, context=None)
            pool_account_move.button_validate(cr, uid, [move_obj_id], context)
            detail_line.write({'reconciled_move_id': move_obj_id},
                                                            context=context)
            mov_id_list.append(move_obj_id)

        del context['model']
        del context['fin_doc_id']
        del context['move_line1_account_id']
        del context['company_account_id']
        del context['amount']
        del context['data']
        finc_doc.for_call_rest(state_to, date, observations, context=context)
        count = 0
        for mov_id in mov_id_list:
            move_obj = pool_account_move.browse(cr, uid, mov_id,
                                                 context=context)
            move_line2_id = move_obj.line_id[0].id
            detail_line = self.pool.get(model).browse(cr, uid,
                                        lines[count]['id'], context=context)
            detail_line.write({'move_line2_id': move_line2_id},
                                                        context=context)
            count += 1
        return {'type': 'ir.actions.act_window_close'}
    #        context['write'] = finc_doc.company_bank_account_id. \
    #                                journal_id.type

    def payment_order_line_canceled(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}


