# coding=utf-8
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_payment_order_document_base.df_payable_document_line_sync import df_payable_document_line_sync
from openerp.addons.df_payment_order_document_base.df_payable_document_sync import df_payable_document_sync


class df_payable_purchase(df_payable_document_sync, osv.osv):
    _name = 'purchase.order'
    _inherit = 'purchase.order'
    _inherits = {'df.payment.order.payable.document': 'payable_document_id'}

    _columns = {
        'payable_document_id': fields.many2one('df.payment.order.payable.document', required=True, ondelete='cascade'),
        'partner_bank_id': fields.many2one('res.partner.bank', 'Bank Account', readonly=True,
                                           states={'draft': [('readonly', False)]}),
    }

    _defaults = {
        'model': 'purchase.order',
    }


df_payable_purchase()


class df_payable_purchase_order_line(df_payable_document_line_sync, osv.osv):
    _name = 'purchase.order.line'
    _inherit = 'purchase.order.line'
    _inherits = {'df.payment.order.payable.document.line': 'payable_document_line_id'}

    def __init__(self, pool, cr):
        step = tuple(['step', _('Step')])
        close = tuple(['close', _('Closed')])
        self._columns['state'].selection.append(step)
        self._columns['state'].selection.append(close)
        super(df_payable_purchase_order_line, self).__init__(pool, cr)

    _columns = {
        'payable_document_line_id': fields.many2one('df.payment.order.payable.document.line', required=True,
                                                    ondelete='cascade'),
    }

    _defaults = {
        'model': _name,
        'state': 'draft'
    }

    def create(self, cr, uid, vals, context=None):
        """
        Function create: We override the create function in purchase.order.line model.

        @param vals: the current values for all fields to save,

        @return: Returns the function 'create' with the new values​​.
        """

        if 'order_id' in vals:
            purchase_order_obj = self.pool.get('purchase.order').browse(cr, uid, vals['order_id'], context)
            vals['payable_document_id'] = purchase_order_obj.payable_document_id.id
        return super(df_payable_purchase_order_line, self).create(cr, uid, vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if 'payable_document_id' not in vals and ids:
            #            ids = ids[0] if isinstance(ids, list) else ids
            purchase_order_obj = self.browse(cr, uid, ids[0] if isinstance(ids, list) else ids, context).order_id
            if purchase_order_obj:
                vals['payable_document_id'] = purchase_order_obj.payable_document_id.id

        return super(df_payable_purchase_order_line, self).write(cr, uid, ids, vals, context=context)


df_payable_purchase_order_line()


class df_payable_invoice_purchase(osv.osv):
    _name = 'account.invoice'
    _inherit = 'account.invoice'

    def write(self, cr, uid, ids, vals, context=None):
        result = super(df_payable_invoice_purchase, self).write(cr, uid, ids, vals, context=context)
        if vals and 'state' in vals and vals['state']:
            if vals['state'] == 'open':
                for inv in self.browse(cr, uid, ids, context=context):
                    move_line1_id = self.pool.get('account.invoice').move_line_id_payment_get(cr, uid, [int(inv.id)])[0]
                    # buscando alguna oferta de compra asociada a la factura que ya genero una solicitud de pago
                    purchase_order_pool = self.pool.get('purchase.order')
                    purchase_order_ids = purchase_order_pool.search(cr, uid, [])
                    purchase_objs = purchase_order_pool.browse(cr, uid, purchase_order_ids, context)
                    purchase_with_invoices = [p for p in purchase_objs if len(p.invoice_ids) > 0]
                    invoice_purchase_dict = {}
                    for purchase in purchase_with_invoices:
                        p_id = purchase.id
                        ids = [invoice.id for invoice in purchase.invoice_ids]
                        invoice_purchase_dict[p_id] = ids

                    for k in invoice_purchase_dict.keys():
                        if inv.id in invoice_purchase_dict[k]:
                            purchase_obj = purchase_order_pool.browse(cr, uid, k, context)
                            if purchase_obj.payable_document_id.is_stepped:
                                # oferta de compra asociada a la factura que ya genero solicitud de pago (purchase_obj)
                                pay_doc_lines_objs = purchase_obj.payable_document_id.line_ids
                                pay_doc_lines_ids = [p.id for p in pay_doc_lines_objs]
                                df_purchase_payment_request_line_pool = self.pool.get(
                                    'df.purchase.payment.request.line')
                                comercial_ids = df_purchase_payment_request_line_pool.search(cr, uid, [
                                    ('request_order_line_id', 'in', pay_doc_lines_ids)], context=context)
                                related_payment_request = df_purchase_payment_request_line_pool.browse(cr, uid,
                                                                                                       comercial_ids[
                                                                                                           0],
                                                                                                       context=context).request_payment_order_id.request_order_id
                                if related_payment_request.state not in ('paid', 'discarded', 'rejected'):
                                    raise osv.except_osv(_("Error !"), _(
                                        "The related payment order is not completely paid or cancel."))

                                for order in related_payment_request.payment_order_ids:
                                    self.aux_method(cr, uid, move_line1_id, order, context=context)

        return result


df_payable_invoice_purchase()