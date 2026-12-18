#-*- coding:utf-8 -*-
'''
Created on 13/12/2012

@author: DESOFT
'''

from osv import fields, osv
from tools.translate import _
from osv import orm
from lxml import etree


class df_payment_request_line(osv.osv):
    """This class manage the details lines of a payment request."""

    _name = 'df.payment.request.line'
    _rec_name = 'reference'

    def _pending_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """Return the difference between the solicited amount an the amount."""

        result = {}
        pending_amount = 0.00
        for line in self.browse(cr, uid, ids, context=context):
            if line.solicited_amount > 0 and \
                line.solicited_amount != line.amount:
                total = 0
                for r_line in line.payment_order_line_ids:
                    total += r_line.amount
                pending_amount += line.solicited_amount - total
            result[line.id] = pending_amount
        return result

    def _get_nature(self, cr, uid, context=None):
        """Return the nature of the line."""

        if context == None:
            context = {}
        if 'nature' in context:
            return context.get('nature') == 'debit'
        return False

    def onchange_amount(self, cr, uid, ids, amount, context=None):
        """Check the amount; it has to be bigger than zero."""

        if amount <= 0 or amount == 0:
            raise osv.except_osv(_("Error"), _("The detail line amount has "
                "to be bigger than cero."))

    def onchange_status(self, cr, uid, ids, state, context=None):
        """Put the value of the field STATE to the value of the state
        parameter."""

        return {'value': {'state': state}}

    def _status_bar(self, cr, user, context=None):
        """Return the values will appear in the status bar. This values
        depends of the nature of the line."""

        if context is None:
            context = {}
        res = [
                ('draft', _('Draft')),
                ('open', _('Request')),
                ('pending',  _('Pending')),
                ('approved',  _('Approved')),
                ('rejected',  _('Rejected')),
                ('canceled', _('Canceled')),
                ('pend_reconciled', _('Pending reconciled')),
                ('paid',  _('Paid')),
                ]
        return res

    def _set_residual(self, cr, uid, ids, field_name, args, context=None):
        if context is None:
            context = {}
        res = {}
        value = 0.0
        for line in self.browse(cr, uid, ids, context=context):
            if not line.reconciled_move_id:
                if line.move_line2_id:
                    if line.move_line1_id:
                        if line.residual > 0.00:
                            value = line.residual
                        else:
                            value = line.move_line1_id.debit or \
                                    line.move_line1_id.credit
                        value = (value - line.move_line2_id.debit) if \
                            line.move_line2_id.debit != 0 else \
                                (value - line.move_line2_id.credit)
                else:
                    if line.move_line1_id:
                        current_currency = line.payment_request_id. \
                                    payment_request_type_id.currency_id.id
                        company_currency = line.payment_request_id. \
                                            bank_account_id.journal_id. \
                                                    company_id.currency_id.id
                        if current_currency != company_currency:
                            date = line.move_line1_id.move_id.date
                            #value = line.move_line1_id.debit or \
                                            #line.move_line1_id.credit
                            value = self.pool.get('df.finance.document'). \
                                        _convert_amount(cr, uid,
                                        current_currency, company_currency,
                                     line.amount, date, context=context)
#                        value = line.move_line1_id.debit or \
#                                line.move_line1_id.credit
            res[line.id] = value
        return res

    def _request2lines(self, cr, uid, ids, context=None):
        """Returns the ids of the lines associated with the request."""

        lines = []
        for line in self.pool.get('df.payment.request'). \
                            browse(cr, uid, ids[0], context).detail_lines_ids:
            lines.append(line.id)
        return lines

    def _request_line_change(self, cr, uid, ids, context=None):
        """Returns the ids of the lines."""

        if context is None:
            context = {}
        return ids

    _columns = {
                'reference':
                    fields.char('Reference', size=64, required=True,
                    help="Character string that references the detail "
                         "line of the bill."),
                'nature':
                    fields.char('Nature', size=64, store=False),
                'is_debit':
                    fields.boolean('Is debit'),
                'financial_id':
                    fields.many2one('df.indicator', 'Financial indicator',
                    domain="['&','&',('type', '=', 'normal'),('outcome', '=', is_debit), ('income', '=', not is_debit)]",
                    required=True,
                    help="Financial indicator associated with the "
                         "request detail line."),
                'account_analytic_id':
                    fields.many2one('account.analytic.account',
                                    'Analytic account',
                    help="Analytical account associated with the "
                         "request detail line."),
                'payment_request_id':
                    fields.many2one('df.payment.request', 'Payment request',
                                    required=True, ondelete='cascade'),
                'payment_order_line_ids':
                    fields.one2many('df.payment.order.line',
                                'payment_request_line_id', 'Payment Orders'),
                'solicited_amount':
                    fields.float('Solicited amount'),
                'amount':
                    fields.float('Paid amount', required=True,
                    help="Total amount of request detail line."),
                'pending_amount':
                    fields.function(_pending_amount_compute,
                                    string='Pending amount', type='float',
                                    method=True,
                                    help="Total pending amount due.",
                                    store={
                                           'df.payment.request.line':
                                            (lambda s, c, u, i, ctx=None: i,
                                            ['amount', 'solicited_amount'],
                                            20)
                                           }),
                'used_in_paid':
                    fields.boolean('Used in some paid', store=False,
                                   invisible=True),
                'state':
                    fields.selection([
                                        ('draft', 'Draft'),
                                        ('open', 'Request'),
                                        ('pending', 'Pending'),
                                        ('approved', 'Approved'),
                                        ('rejected', 'Rejected'),
                                        ('canceled', 'Canceled'),
                                        ('pend_reconciled',
                                                'Pending reconciled'),
                                        ('paid', 'Paid'),
                                    ], 'State', select=True, readonly=True),
                'status_bar':
                    fields.selection(_status_bar, 'Status Bar'),
                'move_line1_id':
                        fields.many2one('account.move.line',
                                        'Account Move Line 1'),
                'move_line2_id':
                        fields.many2one('account.move.line',
                                        'Account Move Line 2'),
#                'move_line3_id':
#                        fields.many2one('account.move.line',
#                                        'Account Move Line 3'),
                'reconciled_move_id':
                        fields.many2one('account.move',
                                        'Reconciled Account Move'),

                'residual': fields.function(_set_residual,
                                        method=True,
                                        string='Residual',
                                        type='float',
                                        store={
                                                 'df.payment.request':
                                                  (_request2lines,
                                                   ['payment_request_type_id'],
                                                    20),
                                                 'df.payment.request.line':
                                                  (_request_line_change,
                                                  ['move_line2_id',
                                                   'reconciled_move_id'], 50)
                                               },
                                        ),
                'reconciled':
                        fields.boolean('Reconciled'),
                'type_doc': fields.related('payment_request_id', 'type_doc',
                                type='char', string='Document Type',
                           invisible=True),
                }

    _defaults = {
        'is_debit': _get_nature,
        'state': 'draft',
        'status_bar': lambda self, cr, uid, context: 'draft',
        'reconciled': False,
        'used_in_paid': False,
        'nature': lambda self, cr, uid, context: \
                    'income' if 'nature' in context and \
                                context['nature'] == 'credit' else 'outcome',
        }

    def _check_amount(self, cr, uid, ids, context=None):
        """Verify that the amount is > 0 and the
        amount is <= solicited amount and state in draft or open."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        amount = obj.amount
        solicited_amount = obj.solicited_amount
        if obj.used_in_paid:
            return True
        if solicited_amount <= 0 and amount <= 0:
            return False
        if amount > solicited_amount and obj.state not in ['draft', 'open']:
            return False
        return True

    def _check_unique(self, cr, uid, ids, context=None):
        """Verify that not exist more than one line with the same
        financial id, reference and account analytic id."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0])
        indicator = obj.financial_id.id
        reference = obj.reference
        provenance = obj.payment_request_id.provenance
        lines_ids = self.search(cr, uid, [('payment_request_id', '=',
                                            obj.payment_request_id.id)])
        cont = 0
        for line in lines_ids:
            if not obj.account_analytic_id:
                if not (self.browse(cr, uid, line).account_analytic_id) and \
                self.browse(cr, uid, line).financial_id.id == indicator and \
                self.browse(cr, uid, line).reference == reference:
                    cont = cont + 1
            else:
                analitic_account = obj.account_analytic_id.id
                if self.browse(cr, uid, line).account_analytic_id.id ==  \
                                                        analitic_account and \
                self.browse(cr, uid, line).financial_id.id == indicator and \
                self.browse(cr, uid, line).reference == reference:
                    cont = cont + 1
        if cont > 1 and provenance == 'treasury':
            return False
        else:
            return True

    _constraints = [(_check_amount,
                      "Error: The detail line amount has to be bigger "
                      "than cero and less than solicited amount.",
                            ['amount']),
                    (_check_unique,
                     "The indicator must be unique by request, analytic "
                     "account and reference!",
                            ['financial_id'])]

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """Configure the details lines views depending of the nature
        of the line."""

        res = super(df_payment_request_line, self).fields_view_get(cr, uid,
                                                                 view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        if context is None:
            context = {}
        if 'nature' in context:
            doc = etree.XML(res['arch'])
            title = ""
            if context.get('nature') == 'debit':
                title = _('Payment request line')
                if 'amount' in res['fields']:
                    res['fields']['amount']['string'] = _("Amount payable")
            else:
                title = _('Recovery request line')
                if 'amount' in res['fields']:
                    res['fields']['amount']['string'] = _("Amount receivable")
            doc.attrib['string'] = title
            res['arch'] = etree.tostring(doc)

        return res

    def revert_move(self, cr, uid, ids, context=None):
        for line_id in ids:
            line_obj = self.browse(cr, uid, line_id, context=context)
            if line_obj.reconciled_move_id and line_obj.state in ['paid']:
                new_move_obj = None
                move_obj = line_obj.reconciled_move_id
                move_line_1 = move_obj.line_id[0]
                move_line_2 = move_obj.line_id[1]
                move_line1_values = {
                              'move_id': new_move_obj,
                              'name': _("Revert reconciled account move line ") +
                                                     '1',
                              'account_id': move_line_1.account_id.id,
                              'partner_id': move_line_1.partner_id.id,
                              'debit': move_line_1.credit,
                              'credit': move_line_1.debit,
                              'indicator_id': move_line_1.indicator_id.id,
                              'analytic_account_id': move_line_1. \
                                    analytic_account_id.id if move_line_1. \
                                                analytic_account_id else None,
                            }
                move_line2_values = {
                              'move_id': new_move_obj,
                              'name': _("Revert reconciled account move line ") +
                                                     '2',
                              'account_id': move_line_2.account_id.id,
                              'partner_id': move_line_2.partner_id.id,
                              'debit': move_line_2.credit,
                              'credit': move_line_2.debit,
                              'indicator_id': move_line_2.indicator_id.id,
                              'analytic_account_id': move_line_2.\
                                    analytic_account_id.id if move_line_2.\
                                            analytic_account_id else None,
                            }
                move_values = {
                            'journal_id': move_obj.journal_id.id,
                            'period_id': move_obj.period_id.id,
                            'date': move_obj.date,
                            'narration': move_obj.narration,
                            'module': move_obj.module,
                            'name': move_obj.name,
                            'ref': move_obj.ref,
                            'state': 'draft',
                            'line_id': [(0, 0, move_line1_values),
                                        (0, 0, move_line2_values)],
                            }
                pool_account_move = self.pool.get('account.move')
                move_obj_id = pool_account_move.create(cr,
                                    uid, move_values, context=None)
                pool_account_move.button_validate(cr, uid, [move_obj_id],
                                                                    context)
                line_obj.write({'reconciled_move_id': None},
                                                        context=context)

    def show_reconciled_detail_line_wizard(self, cr, uid, ids, context=None):
        """Load the wizard which allow reconciled the detail line."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        wiz = self.pool.get('df.reconciled.payment.order.line'). \
                        browse(cr, uid, ids[0])
        obj = self.browse(cr, uid, ids[0], context)
        detail_line_id = obj.id
        context['model'] = 'df.payment.request.line'
        wiz_view = wiz.open_reconciled_payment_order_line(detail_line_id,
                                context=context)
        return wiz_view

    def _is_an_irreconciled_offer(self, cr, uid, ids, context=None):
        """Verify the account credit and account debit are irreconciled."""

        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.residual > 0:
            return True
        return False

    def payment_request_line_paid(self, cr, uid, ids, context=None):
        """Is execute when paid a details line. Is all lines related with
        the request are paid, canceled or discarded then the request
        is paid too."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.pending_amount == 0.00 or 'manual_proc' in context:
            if self._is_an_irreconciled_offer(cr, uid, ids, context=context):
                self.write(cr, uid, ids, {'state': 'pend_reconciled',
                                        'status_bar': 'pend_reconciled'},
                                                        context=context)
            else:
                self.write(cr, uid, ids, {'state': 'paid',
                                          'status_bar': 'paid'},
                                                        context=context)
        else:
            self.write(cr, uid, ids, {'used_in_paid': True,
                                      'amount': line_obj.amount})
        payment_request_id = line_obj.payment_request_id.id
        idss = self.search(cr, uid,
                      [('payment_request_id', '=', payment_request_id)])
        cont = 0
        cont_pend_reconciled = 0
        for payment_request_line in self.browse(cr, uid, idss):
            if payment_request_line.state == 'paid' or \
               payment_request_line.state == 'canceled' or \
               payment_request_line.state == 'discarded':
                cont += 1
            elif payment_request_line.state == 'pend_reconciled':
                cont_pend_reconciled += 1
        po_object = self.pool.get('df.payment.request').\
                            browse(cr, uid, payment_request_id)
        if len(idss) == cont:
            po_object.payment_request_paid(context)
        elif cont_pend_reconciled > 0 and po_object.state not in \
                                                    ['pend_reconciled']:
            po_object.payment_request_pend_reconciled(context)
        return {'type': 'ir.actions.act_window_close'}

    def payment_request_line_cancel(self, cr, uid, ids, context=None):
        """Is execute when canceled a details line. Is all lines related with
        the request are canceled then the request is discarded."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        for pr_line in self.browse(cr, uid, ids, context=context):
            #validacion de si se puede cancelar la linea
            if 'module' in context:
                if context.get('module') == 'account.invoice':
                    for po_line in pr_line.payment_order_line_ids:
                        for fin_doc in po_line.finc_doc_ids:
                            if fin_doc.state not in ['annulled', 'expired',
                                                                'cancelled']:
                                raise osv.except_osv(_('Error'),
                                    _("You can not cancel a detail line "
                                      "related with a live finance document."))

        self.write(cr, uid, ids, {'state': 'canceled',
                                      'status_bar': 'canceled',
                                      'payment_request_line_id': False},
                                        context=context)
        paymen_request_id = self.browse(cr, uid, ids[0]).payment_request_id.id
        idss = self.search(cr, uid,
                      [('payment_request_id', '=', paymen_request_id)])
        cont = 0
        for payment_request_line in self.browse(cr, uid, idss):
            if payment_request_line.state == 'canceled':
                cont += 1
        if len(idss) == cont:
            pr_object = self.pool.get('df.payment.request').\
                                browse(cr, uid, paymen_request_id)
            pr_object.payment_request_discarded(context)

df_payment_request_line()
