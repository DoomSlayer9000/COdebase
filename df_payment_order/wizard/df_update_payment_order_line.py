# -*-coding:utf-8-*-

from osv import osv, fields
from tools.translate import _


class df_update_payment_order_line(osv.osv_memory):
    """
    This class allow update the details lines of an order.
    
    reference: type char, Character string that references the 
                             detail line of the bill.
    nature: type char, Nature of the detail line.
    financial_id: type many2one, Financial indicator associated with the 
                            order detail line
    account_analytic_id: type many2one, Analytical account associated with the 
                                    order detail line.
    amount: type float, Total amount of the order detail line.
    state: type selection.
    hide_btn_paid: type boolean.
    hide_btn_received: type boolean.
    
    _check_update_payment_order_line: The amount of the detail line must be 
                              less or equal to the solicited amount value
                                  and bigger than zero.
    """

    
    
    _AMOUNT = 0

    _name = 'df.update.payment.order.line'

    def _get_states(self, cr, user, context=None):
        """This function _get_states: Return the states depending of the nature
        of the line updating.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current users ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a list with the states."""

        if context is None:
            context = {}
        res = []
        if 'nature' in context:
            if context.get('nature') == 'credit':
                res.insert(len(res), ('draft', _('Draft')))
                res.insert(len(res), ('open', _('Open')))
                res.insert(len(res), ('approved', _('Approved')))
                res.insert(len(res), ('canceled', _('Canceled')))
                res.insert(len(res), ('discarded', _('Discarded')))
                res.insert(len(res), ('received', _('Received')))
            else:
                res.insert(len(res), ('open', _('Open')))
                res.insert(len(res), ('pending', _('Pending')))
                res.insert(len(res), ('approved', _('Approved')))
                res.insert(len(res), ('rejected', _('Rejected')))
                res.insert(len(res), ('canceled', _('Canceled')))
                res.insert(len(res), ('discarded', _('Discarded')))
                res.insert(len(res), ('paid', _('Paid')))
        return res

    _columns = {
                'reference':
                    fields.char('Reference', size=64, readonly=True,
                    help="Character string that references the "
                    "detail line of the bill."),
                'nature':
                    fields.char('Nature', size=64, invisible="1",
                    help="Nature of the detail line."),
                'financial_id':
                    fields.many2one('df.indicator', 'Financial indicator',
                                    readonly=True,
                    help="Financial indicator associated with the "
                    "order detail line"),
                'account_analytic_id':
                    fields.many2one('account.analytic.account',
                                    'Analytic account', readonly=True,
                    help="Analytical account associated with the "
                    "order detail line."),
                'amount':
                    fields.float('Amount', required=True,
                    help="Total amount of the order detail line."),
                'state':
                    fields.selection(_get_states, 'State'),
                'hide_btn_paid':
                    fields.boolean('Paid Button'),
                'hide_btn_received':
                    fields.boolean('Receive Button'),
                }

    _defaults = {
                 'reference': lambda self, cr, uid,
                                     context: context.get('reference', ''),
                 'nature': lambda self, cr, uid,
                                     context: context.get('nature', ''),
                 'financial_id': lambda self, cr, uid,
                                        context: context.get('financial_id'),
                 'account_analytic_id': lambda self, cr, uid,
                                context: context.get('account_analytic_id'),
                 'amount': lambda self, cr, uid,
                                            context: context.get('amount'),
                 'state': lambda self, cr, uid,
                                            context: context.get('state'),
                 'hide_btn_paid': lambda self, cr, uid,
                                        context: context.get('hide_btn_paid'),
                 'hide_btn_received': lambda self, cr, uid,
                                    context: context.get('hide_btn_received'),
        }

    def _check_update_payment_order_line(self, cr, uid, ids, context=None):
        """This function _check_update_payment_order_line: Verify that the
        amount of the line not be bigger than the request amount and amount not
        be less or equal than zero in case of a payment order. Verify that the
        amount of the line not be bigger than the last amount setting and
        amount not be less or equal than zero in case of a recovery order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        if 'detail_line_id' in context:
            payment_line = self.pool.get('df.payment.order.line'). \
                    browse(cr, uid, context.get('detail_line_id'),
                           context=context)
            amount = self.browse(cr, uid, ids[0]).amount
            if payment_line.payment_request_line_id.id:
                if payment_line.payment_request_line_id.pending_amount > 0:
                    if amount > payment_line.payment_request_line_id.\
                        pending_amount or amount <= 0:
                        return False
                else:
                    if amount > payment_line.payment_request_line_id.\
                        amount or amount <= 0:
                        return False
            else:
                if self._AMOUNT < amount or amount <= 0:
                    return False
        else:
            return False
        return True

    _constraints = [
                    (_check_update_payment_order_line,
                      "Error: The amount of the detail line must be "
                      "less or equal to the solicited amount value "
                      "and bigger than zero.",
                        ['amount'])
                    ]

    def show_reconciled_detail_line_wizard(self, cr, uid, ids, context=None):
        """Show the update detail line wizard.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns a view."""

        obj_detail_line = self.pool.get('df.payment.order.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        return obj_detail_line.show_update_detail_line_wizard(context)

    def open_update_payment_order_line(self, cr, uid, ids, payment_order_id,
                            detail_line_id, reference, financial_id,
                                account_analytic_id, amount, state, is_debit,
                                        context=None):
        """This function open_update_payment_order_line: Show the wizard with
        the information of the detail line updating.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param payment_order_id: order id,
        @param detail_line_id: order detail line id,
        @param reference: detail line reference,
        @param financial_id: detail line finance indicator,
        @param account_analytic_id: detail line analytic account,
        @param amount: detail line amount,
        @param state: detail line state,
        @param is_debit: True if order nature is debit else False,
        @param context: context arguments, like lang, time zone,
        @return: Returns a view."""

        self._AMOUNT = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, detail_line_id, context=context). \
                solicited_amount
        if context is None:
            context = {}
        detail_line = self.pool.get('df.payment.order.line').browse(cr, uid,
                                             detail_line_id, context=context)
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_payment_order',
                                'df_update_payment_order_line_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        title = _("Update detail line")
        hide_btn_received = True
        hide_btn_paid = True
        if is_debit['is_debit'] and state == 'approved':
            title = _("Update payment order detail line")
            hide_btn_paid = False
        if not is_debit['is_debit'] and state == 'approved':
            title = _("Update recovery order detail line")
            hide_btn_received = False

        value = {
                'name': title,
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.update.payment.order.line',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'payment_order_id': payment_order_id,
                            'detail_line_id': detail_line_id,
                            'reference': reference,
                            'nature': detail_line.nature,
                            'financial_id': financial_id,
                            'account_analytic_id': account_analytic_id,
                            'amount': amount,
                            'state': state,
                            'hide_btn_paid': hide_btn_paid,
                            'hide_btn_received': hide_btn_received,
                            'is_debit': is_debit['is_debit'],
                            }
                 }
        return value

    def update_payment_order_line(self, cr, uid, ids, context=None):
        """This function update_payment_order_line: Update the amount of the
        detail line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns action close."""

        obj_detail_line = self.pool.get('df.payment.order.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        amount = self.browse(cr, uid, ids[0], context).amount
        obj_detail_line.write({'amount': amount, 'solicited_amount': amount})
        return {'type': 'ir.actions.act_window_close'}

    def payment_order_line_paid(self, cr, uid, ids, context=None):
        """This function payment_order_line_paid: Paid the detail line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns action close."""

        if context is None:
            context = {}
        context['manual_proc'] = True
        obj_detail_line = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, context.get('detail_line_id'), context)
        obj_detail_line.payment_order_line_paid(context=context)
        return {'type': 'ir.actions.act_window_close'}

    def payment_order_line_received(self, cr, uid, ids, context=None):
        """This function payment_order_line_received: Received the detail
        line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns action close."""

        if context is None:
            context = {}
        obj_detail_line = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, context.get('detail_line_id'), context)
        obj_detail_line.payment_order_line_received(context=context)
        return {'type': 'ir.actions.act_window_close'}

    def payment_order_line_cancel(self, cr, uid, ids, context=None):
        """This function payment_order_line_cancel: Canceled the detail
        line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns action close."""

        if context is None:
            context = {}
        obj_detail_line = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, context.get('detail_line_id'), context)
        obj_detail_line.payment_order_line_cancel(context=context)
        return {'type': 'ir.actions.act_window_close'}

    def payment_order_line_discarded(self, cr, uid, ids, context=None):
        """This function payment_order_line_discarded: Discarded the detail
        line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns action close."""

        if context is None:
            context = {}
        obj_detail_line = self.pool.get('df.payment.order.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        obj_detail_line.payment_order_line_discarded(context=context)
        return {'type': 'ir.actions.act_window_close'}

df_update_payment_order_line()
