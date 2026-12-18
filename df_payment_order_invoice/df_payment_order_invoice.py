# coding=utf-8
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_payment_order_document_base.df_payable_document_sync import df_payable_document_sync
from openerp.addons.df_payment_order_document_base.df_payable_document_line_sync import df_payable_document_line_sync


class df_payable_invoice(df_payable_document_sync, osv.osv):
    _name = 'account.invoice'
    _inherit = 'account.invoice'
    _inherits = {'df.payment.order.payable.document': 'payable_document_id'}

    def aux_method(self, cr, uid, move_line1_id, related_doc, context):
        for obj in related_doc.detail_lines_ids:
            if move_line1_id and obj.move_line2_id.id:
                # reconcile lines
                reconcile_partial_lines = \
                    [move_line1_id,
                     obj.move_line2_id.id]
                move_line_pool = self.pool.get('account.move.line')
                for test in move_line_pool.browse(cr, uid,
                                                  reconcile_partial_lines,
                                                  context=context):
                    if test.reconcile_id:
                        return
                move_line_pool.reconcile_partial(cr, uid,
                                                 reconcile_partial_lines,
                                                 writeoff_acc_id=False,
                                                 writeoff_period_id=False,
                                                 writeoff_journal_id=False,
                                                 context=context)

    def write(self, cr, uid, ids, vals, context=None):
        result = super(df_payable_invoice, self).write(cr, uid, ids, vals, context=context)
        if vals and 'state' in vals and vals['state']:
            if vals['state'] == 'open':
                for inv in self.browse(cr, uid, ids, context=context):
                    move_line1_id = self.pool.get('account.invoice').move_line_id_payment_get(cr, uid, [int(inv.id)])[0]

                    if inv.payable_document_id and inv.payable_document_id.is_stepped:
                        pay_doc_lines_objs = inv.payable_document_id.line_ids
                        pay_doc_lines_ids = [p.id for p in pay_doc_lines_objs]
                        if inv.type in ('out_refund', 'out_invoice'):
                            pool = self.pool.get('df.purchase.payment.order.line')
                        else:
                            pool = self.pool.get('df.purchase.payment.request.line')

                        comercial_ids = pool.search(cr, uid, [('payment_order_line_id', 'in', pay_doc_lines_ids)],
                                                    context=context)
                        related_finance_doc = pool.browse(cr, uid, comercial_ids[0],
                                                          context=context).purchase_payment_order_id.inherit_order_id
                        if inv.type in ('in_invoice, in_refund'):
                            if related_finance_doc.state not in ('paid', 'discarded', 'rejected'):
                                raise osv.except_osv(_("Error !"),
                                                     _("The related payment order is not completely paid or cancel."))
                        else:
                            if related_finance_doc.state not in ('received', 'discarded'):
                                raise osv.except_osv(_("Error !"), _(
                                    "The related received order is not completely received or cancel."))

        return result

    def action_cancel(self, cr, uid, ids, context=None):
        for inv in self.browse(cr, uid, ids, context=context):
            if inv.payable_document_id and inv.payable_document_id.is_stepped:
                for line in inv.invoice_line:
                    pay_doc_line_id = line.payable_document_line_id.id
                    finance_doc_type = 'df.purchase.payment.request.line'
                    field = 'request_order_line_id'
                    if inv.type in ('out_refund', 'out_invoice'):
                        finance_doc_type = 'df.purchase.payment.order.line'
                        field = 'payment_order_line_id'
                    pool = self.pool.get(finance_doc_type)
                    comercial_id = pool.search(cr, uid, [(field, '=', pay_doc_line_id)],
                                                context=context)
                    if comercial_id:
                        related_finance_doc_line_id = pool.browse(cr, uid, comercial_id[0],
                                                      context=context).inherit_order_line_id.id
                        context['module'] = 'account.invoice'
                        if finance_doc_type == 'df.purchase.payment.order.line':
                            context['nature'] = 'credit'
                            self.pool.get('df.payment.order.line').payment_order_line_cancel(cr, uid, related_finance_doc_line_id, context)
                            del(context['nature'])
                        else:
                            context['nature'] = 'debit'
                            self.pool.get('df.payment.request.line').payment_request_line_cancel(cr, uid, related_finance_doc_line_id, context)
                            del(context['nature'])
                        del(context['module'])

        return super(df_payable_invoice, self).action_cancel(cr, uid, ids, context)


    _columns = {
        'payable_document_id': fields.many2one('df.payment.order.payable.document', required=True, ondelete='cascade'),
    }

    _defaults = {
        'model': 'account.invoice',
    }

    def _refund_cleanup_lines(self, cr, uid, lines):
        for line in lines:
            for field in ('payable_document_line_id', 'payable_document_id', 'financial_id'):
                if line.get(field):
                    line[field] = line[field][0]
        return super(df_payable_invoice, self)._refund_cleanup_lines(cr, uid, lines)


df_payable_invoice()


class df_payable_invoice_line(df_payable_document_line_sync, osv.osv):
    _name = 'account.invoice.line'
    _inherit = 'account.invoice.line'
    _inherits = {'df.payment.order.payable.document.line': 'payable_document_line_id'}

    def create(self, cr, uid, vals, context=None):
        """
        Function create: We override the create function in account.invoice.line model.

        @param vals: the current values for all fields to save,

        @return: Returns the function 'create' with the new values​​.
        """
        if 'invoice_id' in vals and vals['invoice_id']:
            invoice_obj = self.pool.get('account.invoice').browse(cr, uid, vals['invoice_id'], context)
            vals['payable_document_id'] = invoice_obj.payable_document_id.id
        return super(df_payable_invoice_line, self).create(cr, uid, vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if 'payable_document_id' not in vals and ids:
            #            ids = ids[0] if isinstance(ids, list) else ids
            invoice_obj = self.browse(cr, uid, ids[0] if isinstance(ids, list) else ids, context).invoice_id
            if invoice_obj:
                vals['payable_document_id'] = invoice_obj.payable_document_id.id
            elif 'invoice_id' in vals and vals['invoice_id']:
                invoice_obj = self.pool.get('account.invoice').browse(cr, uid, vals['invoice_id'], context)
                vals['payable_document_id'] = invoice_obj.payable_document_id.id
        return super(df_payable_invoice_line, self).write(cr, uid, ids, vals, context=context)

    _columns = {
        'payable_document_line_id': fields.many2one('df.payment.order.payable.document.line', required=True,
                                                    ondelete='cascade'),
        'state': fields.selection([('draft', 'Draft'), ('step', 'Step'), ('close', 'Closed')], 'State', required=False,
                                  readonly=True,
                                  help=' * The \'Draft\' state is set automatically when purchase order line in draft state. \
                                       \n* The \'Step\' state is set automatically when user Step purchase order line.\
                                       \n* The \'Closed\' state is set automatically when user Close purchase order line.'),
    }

    _defaults = {
        'model': _name,
        'state': 'draft',
    }


df_payable_invoice_line()