# coding=utf-8
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_payment_order_document_base.df_payable_document_line_sync import df_payable_document_line_sync
from openerp.addons.df_payment_order_document_base.df_payable_document_sync import df_payable_document_sync


class df_payable_sale(df_payable_document_sync, osv.osv):
    _name = 'sale.order'
    _inherit = 'sale.order'
    _inherits = {'df.payment.order.payable.document': 'payable_document_id'}

    _columns = {
        'payable_document_id': fields.many2one('df.payment.order.payable.document', required=True, ondelete='cascade'),
        'partner_bank_id': fields.many2one('res.partner.bank', 'Bank Account', readonly=True,
                                           states={'draft': [('readonly', False)]}),
    }

    _defaults = {
        'model': 'sale.order',
    }


df_payable_sale()


class df_payable_sale_order_line(df_payable_document_line_sync, osv.osv):
    _name = 'sale.order.line'
    _inherit = 'sale.order.line'
    _inherits = {'df.payment.order.payable.document.line': 'payable_document_line_id'}

    def __init__(self, pool, cr):
        step = tuple(['step', _('Step')])
        close = tuple(['close', _('Closed')])
        self._columns['state'].selection.append(step)
        self._columns['state'].selection.append(close)
        super(df_payable_sale_order_line, self).__init__(pool, cr)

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
        Function create: We override the create function in sale.order.line model.

        @param vals: the current values for all fields to save,

        @return: Returns the function 'create' with the new values​​.
        """
        if 'order_id' in vals:
            sale_order_obj = self.pool.get('sale.order').browse(cr, uid, vals['order_id'], context)
            vals['payable_document_id'] = sale_order_obj.payable_document_id.id
        return super(df_payable_sale_order_line, self).create(cr, uid, vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if 'payable_document_id' not in vals and ids:
            #            ids = ids[0] if isinstance(ids, list) else ids
            sale_order_obj = self.browse(cr, uid, ids[0] if isinstance(ids, list) else ids, context).order_id
            if sale_order_obj:
                vals['payable_document_id'] = sale_order_obj.payable_document_id.id
        if 'id' in vals:
            del (vals['id'])

        return super(df_payable_sale_order_line, self).write(cr, uid, ids, vals, context=context)


df_payable_sale_order_line()


class df_payable_invoice_sale(osv.osv):
    _name = 'account.invoice'
    _inherit = 'account.invoice'

    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        result = super(df_payable_invoice_sale, self).write(cr, uid, ids, vals, context=context)
        if vals and 'state' in vals and vals['state']:
            if vals['state'] == 'open':
                for inv in self.browse(cr, uid, ids, context=context):
                    move_line1_id = self.pool.get('account.invoice').move_line_id_payment_get(cr, uid, [int(inv.id)])[0]
                    # verificando que procede de un pedido de venta que ya genero una orden de cobro
                    if inv.sale_order_id and inv.sale_order_id.payable_document_id and inv.sale_order_id.payable_document_id.is_stepped:
                        pay_doc_lines_objs = inv.sale_order_id.payable_document_id.line_ids
                        pay_doc_lines_ids = [p.id for p in pay_doc_lines_objs]
                        df_purchase_payment_order_line_pool = self.pool.get('df.purchase.payment.order.line')
                        comercial_ids = df_purchase_payment_order_line_pool.search(cr, uid, [
                            ('payment_order_line_id', 'in', pay_doc_lines_ids)], context=context)
                        related_payment_order = df_purchase_payment_order_line_pool.browse(cr, uid,
                                                                                           comercial_ids[0],
                                                                                           context=context).purchase_payment_order_id.inherit_order_id
                        if related_payment_order.state not in ('received', 'discarded'):
                            raise osv.except_osv(_("Error !"),
                                                 _("The related received order is not completely received or cancel."))

                        self.aux_method(cr, uid, move_line1_id, related_payment_order, context=context)

        return result


df_payable_invoice_sale()