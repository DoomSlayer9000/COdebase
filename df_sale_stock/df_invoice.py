from osv import fields, osv
import decimal_precision as dp
from tools.translate import _
from datetime import datetime, date, timedelta
import netsvc
from openerp.osv import orm


class df_account_invoice(osv.osv):

    _inherit = 'account.invoice'

    def action_provide_picking(self, cr, uid, ids, invoice_obj=None, context=None):
        """Creates pickings and appropriate stock moves for given order lines, then
        confirms the moves, makes them available, and confirms the picking.

        If ``picking_id`` is provided, the stock moves will be added to it, otherwise
        a standard outgoing picking will be created to wrap the stock moves, as returned
        by :meth:`~._prepare_order_picking`.

        Modules that wish to customize the procurements or partition the stock moves over
        multiple stock pickings may override this method and call ``super()`` with
        different subsets of ``order_lines`` and/or preset ``picking_id`` values.

        :param browse_record order: purchase order to which the order lines belong
        :param list(browse_record) order_lines: purchase order line records for which picking
                                                and moves should be created.
        :param int picking_id: optional ID of a stock picking to which the created stock moves
                               will be added. A new picking will be created if omitted.
        :return: list of IDs of pickings used/created for the given order lines (usually just one)
        """
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang':user.context_lang})

        invoice_obj = invoice_obj or self.browse(cr, uid, ids[0], context)

        if invoice_obj.invoice_line_ids == []:
            raise orm.except_orm(_('Warning!'), _("You can't pending a sale order without detail lines."))

        # if invoice_obj.type=='in_invoice' or invoice_obj.type=='in_refound':
        #     sql = "select purchase_id from purchase_invoice_rel where invoice_id = %d" %ids[0]
        #     cr.execute(sql)
        #     sql_py = cr.dictfetchone()
        #     if sql_py['purchase_id']:
        #         context.update({'order_id': sql_py['purchase_id']})
        #     model_order = self.pool.get('purchase.order')

        if (invoice_obj.type == 'out_invoice' or invoice_obj.type == 'out_refound') and invoice_obj.sale_order_id.id:
            context.update({'order_id': invoice_obj.sale_order_id.id})
            model_order = self.pool.get('sale.order')
            order_obj = model_order.browse(cr, uid, context['order_id'], context)
            order_obj.write({'shipped': True})

        super(df_account_invoice, self).action_provide_picking(cr, uid, ids, invoice_obj, context)

        # self.pool.get('stock.picking').create_from_invoice(cr, uid, ids, invoice_obj.id, context)
        # invoice_obj.write({'provide_picking': False})
        # invoice_obj.write({'state': 'pending'})

    _defaults = {
        'provide_picking': lambda self, cr, uid, context: context['type'] == 'out_invoice' or context['type'] == 'out_refund' \
            if context and 'type' in context else False,
        }

df_account_invoice()

class df_sale_order_line(osv.osv):
    _name = "sale.order.line"
    _inherit = 'sale.order.line'
    
    def _prepare_order_line_invoice_line(self, cr, uid, line, account_id=False, context=None):
        res = {}
        res = super(df_sale_order_line, self)._prepare_order_line_invoice_line(cr, uid, line, account_id, context=context)
        
        if line.order_id.order_policy=='postpaid' and line.move_ids:
            quantity = 0
            for move_line in line.move_ids:
                move = self.pool.get('stock.move').browse(cr, uid, move_line.id, context)
                quantity += move.product_qty
                res.update({
                    'quantity': quantity,
                })

        return res

df_sale_order_line()