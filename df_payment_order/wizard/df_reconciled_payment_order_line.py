# -*-coding:utf-8-*-

from osv import osv, fields
from tools.translate import _


class df_reconciled_payment_order_line(osv.osv_memory):
    """
    This class allow paid or receive an order in Pending reconciled
    state.

    amount: type float, Total amount to be reconciled.
    move_line1_account_id: type many2one.
    company_account_id: type many2one.
    """

    _name = 'df.reconciled.payment.order.line'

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
                }

    _defaults = {
                 'move_line1_account_id': lambda self, cr, uid,
                                context: context.get('move_line1_account_id'),
                 'company_account_id': lambda self, cr, uid,
                                context: context.get('company_account_id'),
                 'amount': lambda self, cr, uid,
                                            context: context.get('amount'),
        }

    def open_reconciled_payment_order_line(self, cr, uid, ids, detail_line_id,
                                        context=None):
        """Show the wizard with the information of the detail line must be
        reconciled.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param detail_line_id: the detail line id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a view."""

        if context is None:
            context = {}
        model = context.get('model')
        detail_line = self.pool.get(model).browse(cr, uid,
                                             detail_line_id, context=context)
        if model in ['df.payment.order.line']:
            parent = detail_line.payment_order_id
        else:
            parent = detail_line.payment_request_id
        move_line1_account_id = detail_line.move_line1_id.account_id
        company_account_id = parent.company_id. \
                                        income_currency_exchange_account_id.id
        amount = detail_line.residual
        if amount < 0:
            amount = amount * -1
        move_line1_account_id = move_line1_account_id.id
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_payment_order',
                                'df_reconciled_payment_order_line_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        title = _("Reconciled detail line")
        value = {
                'name': title,
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.reconciled.payment.order.line',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {
                            'model': model,
                            'detail_line_id': detail_line_id,
                            'move_line1_account_id': move_line1_account_id,
                            'company_account_id': company_account_id,
                            'amount': amount,
                            }
                 }
        return value

    def payment_order_line_reconciled(self, cr, uid, ids, context=None):
        """Create an accounting move line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns an close action."""

        model = context.get('model')
        detail_line = self.pool.get(model).browse(cr, uid,
                                             context.get('detail_line_id'),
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
            debit2 = context.get('amount')
            credit = context.get('amount')
        else:
            debit = context.get('amount')
            credit2 = context.get('amount')
        move_line1_values = {
                              'move_id': move_obj,
                              'name': _("Order reconciled account move line ") +
                                                     '1',
                              'account_id': account_id,
                              'partner_id': partner_id,
                              'debit': credit, #debit,
                              'credit': debit, #credit,
                              'indicator_id': indicator_id,
                              'analytic_account_id': account_analytic_id,
                            }
        move_line2_values = {
                              'move_id': move_obj,
                              'name': _("Order reconciled account move line ") +
                                                     '2',
                              'account_id': account2_id,
                              'partner_id': partner_id,
                              'debit': credit2, #debit2,
                              'credit': debit2, #credit2,
                              'indicator_id': indicator_id,
                              'analytic_account_id': account_analytic_id,
                            }
        date = parent.emission_date
        journal_id = parent.bank_account_id.journal_id.id
        if not journal_id:
            raise osv.except_osv(_('Error !'),
                        _("Please, you must define a journal in the "
                        "company bank account of the order."))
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
        narration = _('Order') + ' ' + \
                _('with nature ') + detail_line.nature + ' ' + \
                _('in the state ') + detail_line.state + ' ' + \
                _('and date ') + date
        if model in ['df.payment.order.line']:
            name = _('Order') + '/' + parent.payment_order_number + '/' + date
        else:
            name = _('Order') + '/' + parent.payment_request_number + '/' + \
                                                                        date
        ref = ""
        module = parent.provenance
        if name:
            ref = name.replace('/', '')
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
        pool_account_move = self.pool.get('account.move')
        move_obj_id = pool_account_move.create(cr,
                                    uid, move_values, context=None)
        pool_account_move.button_validate(cr, uid, [move_obj_id], context)
        move_obj = pool_account_move.browse(cr, uid, move_obj_id,
                                             context=context)
        move_line2_id = move_obj.line_id[0].id
        detail_line.write({'reconciled_move_id': move_obj_id,
                           'move_line2_id': move_line2_id}, context=context)
        if model in ['df.payment.order.line']:
            detail_line.payment_order_line_received(context=context)
        else:
            detail_line.payment_request_line_paid(context=context)
        return {'type': 'ir.actions.act_window_close'}

    def payment_order_line_canceled(self, cr, uid, ids, context=None):
        """Cancel the operation.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns an close action."""

        return {'type': 'ir.actions.act_window_close'}



