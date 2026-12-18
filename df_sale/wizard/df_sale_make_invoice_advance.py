##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
from tools.translate import _
import decimal_precision as dp

class df_sale_advance_payment_inv(osv.osv_memory):
    _name = "df.sale.advance.payment.inv"
    _description = "Sales Advance Payment Invoice"
    _columns = {
        'order_lines': fields.one2many('df.sale.order.line.memory', 'sale_advanced_id',
                            'Order Lines')
    }

    def create_invoices(self, cr, uid, ids, context=None):
        """
             To create invoices.

             @param self: The object pointer.
             @param cr: A database cursor
             @param uid: ID of the user currently logged in
             @param ids: the ID or list of IDs if we want more than one
             @param context: A standard dictionary

             @return:

        """
        list_inv = []
        invoices = []
        obj_sale = self.pool.get('sale.order')
        obj_lines = self.pool.get('account.invoice.line')
        inv_obj = self.pool.get('account.invoice')
        product_obj = self.pool.get('product.product')
        picking_obj = self.pool.get('stock.picking')

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        sale_adv_inv_payment = self.browse(cr, uid, ids, context=context)
        sales_orders = obj_sale.browse(cr, uid, context.get('active_ids', []), context=context)

        for sale_adv_obj in sale_adv_inv_payment:
            for sale in sales_orders:

                ids_inv = []
                if sale.order_policy == 'postpaid':
                    raise osv.except_osv(
                        _('Error'),
                        _("You cannot make an advance on a sales order \
                             that is defined as 'Automatic Invoice after delivery'."))

                line_product_ids = []
                line_service_ids = []
                warehouse_ids = []
                create_service_ids = []
                memory_lines = sale_adv_obj.order_lines

                for so_memory_line in memory_lines:
                    val = obj_lines.product_id_change(cr, uid, [], so_memory_line.sale_order_line.product_id.id,
                                                      uom=False, partner_id=sale.partner_id.id,
                                                      fposition_id=sale.fiscal_position.id)
                    res = val['value']
                    if not res.get('account_id'):
                        raise osv.except_osv(_('Configuration Error !'), _('There is no income account defined for this product: %s') % so_memory_line.sale_order_line.product_id.name)

                    if so_memory_line.sale_order_line.product_uom_qty < so_memory_line.product_uom_qty:
                        raise osv.except_osv(_('Error !'),
                                             _(
                                                 'Quantity to advance for product: %s is bigger that the sale order line quantity.') % \
                                             (so_memory_line.sale_order_line.product_id.name))

                    if so_memory_line.sale_order_line.product_id.type == 'product':
                        line_product_ids.append(so_memory_line.sale_order_line.id)
                        store_id = so_memory_line.sale_order_line.product_id.store_warehouse_id.id
                        if not store_id in warehouse_ids:
                            warehouse_ids.append(store_id)
                    else:
#                        line_service_ids.append(so_memory_line.sale_order_line.id)
                        inv_lines_adv = self.set_invoice_line_vals(cr, uid, res, so_memory_line, sale, context=context)
                        line_id = obj_lines.create(cr, uid, inv_lines_adv)
                        create_service_ids.append(line_id)

                        order_adv = {}
                        order_adv = self.set_order_vals(cr, uid, res, so_memory_line, sale, context=context)
                        cr.execute('insert into sale_order_line_invoice_rel (order_line_id,invoice_id) values (%s,%s)',
                                   (so_memory_line.sale_order_line.id, line_id))
                if create_service_ids:
                    inv_ser = self.set_invoice_vals(sale, create_service_ids);
#                    inv_ser.update({'warehouse_id': warehouse_id})
                    inv_id = inv_obj.create(cr, uid, inv_ser)
                    inv_obj.button_reset_taxes(cr, uid, [inv_id], context=context)

                    for inv_ser in sale.invoice_ids:
                        ids_inv.append(inv_ser.id)
                    ids_inv.append(inv_id)
                    list_inv.append(inv_id)

                    if sale.order_policy == 'picking':
                        order_line_adv = {}
                        for line in memory_lines:
                            order_line_adv = self.set_order_line_vals(cr, uid, res, line, sale, context)
                            self.pool.get('sale.order.line').create(cr, uid, order_line_adv, context)

                for warehouse_id in warehouse_ids:
                    create_ids = []
                    for memory_line in sale_adv_obj.order_lines:
                        val = obj_lines.product_id_change(cr, uid, [], so_memory_line.sale_order_line.product_id.id,
                                                          uom=False, partner_id=sale.partner_id.id,
                                                          fposition_id=sale.fiscal_position.id)
                        res = val['value']
                        if memory_line.sale_order_line.id in line_product_ids:
                            product = product_obj.browse(cr, uid, memory_line.sale_order_line.product_id.id,
                                                         context=context)
                            if product.store_warehouse_id.id == warehouse_id:
                                inv_lines_adv = self.set_invoice_line_vals(cr, uid, res, memory_line, sale,
                                                                           context=context)
                                line_id = obj_lines.create(cr, uid, inv_lines_adv)
                                create_ids.append(line_id)

                                order_adv = {}
                                order_adv = self.set_order_vals(cr, uid, res, memory_line, sale, context=context)
                                cr.execute(
                                    'insert into sale_order_line_invoice_rel (order_line_id,invoice_id) values (%s,%s)',
                                    (memory_line.sale_order_line.id, line_id))

                    inv = self.set_invoice_vals(sale, create_ids);
                    inv.update({'warehouse_id': warehouse_id})
                    inv_id = inv_obj.create(cr, uid, inv)
                    inv_obj.button_reset_taxes(cr, uid, [inv_id], context=context)

                    for inv in sale.invoice_ids:
                        ids_inv.append(inv.id)
                    ids_inv.append(inv_id)
#                    obj_sale.write(cr, uid, sale.id, {'invoice_ids': [(6, 0, ids_inv)]})
                    list_inv.append(inv_id)
            #
            # If invoice on picking: add the cost on the SO
            # If not, the advance will be deduced when generating the final invoice
            #
                    if sale.order_policy == 'picking':
                        order_line_adv = {}
                        for line in memory_lines:
                            order_line_adv = self.set_order_line_vals(cr, uid, res, sale_adv_obj, sale, context)
                            self.pool.get('sale.order.line').create(cr, uid, order_line_adv, context)

                pending = 0
                for line in sale.order_line:
                    if line.invoiced:
                        continue
                    quantity = obj_sale.check_available_qty_line(cr, uid, line, context)

                    if quantity != 0:
                        pending = 1
                if pending == 0:
#                    obj_sale.write(cr, uid, [sale.id], {'state': 'progress'})
                    if sale.order_policy == 'picking':
                        picking_obj.write(cr, uid, map(lambda x: x.id, sale.picking_ids), {'invoice_state': 'invoiced'})

        context.update({'invoice_id': list_inv})

#        message = _("Created %s from Offer %s, go to the Procurement menu to manage it.") % (type_prof, res['name'])
#        self.pool.get("sale.order").log(cr, uid, sale_order.id, message)
#        return {
#            'name': _('Open Invoice'),
#            'view_type': 'form',
#            'view_mode': 'form',
#            'res_model': 'sale.open.invoice',
#            'type': 'ir.actions.act_window',
#            'target': 'new',
#            'context': context
#        }
        return {'type':'ir.actions.act_window_close', 'context': context}
    
    def set_order_vals(self, cr, uid, res, so_memory_line, sale, context=None):
        order_adv = {}
        
        order_adv = {
            'name': so_memory_line.product_id.name,
            'account_id': res['account_id'],
            'price_unit': so_memory_line.price_unit,
            'quantity': so_memory_line.product_uom_qty,
            'discount': so_memory_line.discount,
            'uos_id': res.get('uos_id'),
            'product_id': so_memory_line.product_id.id,
            'invoice_line_tax_id': [(6, 0, res.get('invoice_line_tax_id'))],
            'account_analytic_id': so_memory_line.sale_order_line.account_analytic_id and so_memory_line.sale_order_line.account_analytic_id.id or False,
            'sale_order_lines': [(4, so_memory_line.sale_order_line.id)]
            #'note':'',
        }
        return order_adv

    def set_order_line_vals(self, cr, uid, res, memory_line, sale, context=None):
        order_line_adv = {}
        
        order_line_adv = {
            'order_id': sale.id,
            'line_partner_id': sale.partner_id and sale.partner_id.id or False,
            'name': memory_line.product_id.name,
            'price_unit': memory_line.price_unit,
            'product_uom_qty': memory_line.product_uom_qty,
            'product_uos_qty': memory_line.product_uos_qty,
            'product_uos': memory_line.product_uos and memory_line.product_uos.id or False,
            #            '''res.get('uos_id')'''
            'product_uom': memory_line.product_uom and memory_line.product_uom.id or False,
            #            '''res.get('uos_id')'''
            'product_id': memory_line.product_id.id,
            'discount': False,
            'tax_id': [(6, 0, res.get('invoice_line_tax_id'))],
            }
        return order_line_adv
    
    def set_invoice_vals(self, sale, create_ids, context=None):
        inv = {
            'name': sale.client_order_ref or sale.name,
            'sale_order_id': sale.id,
            'origin': sale.name,
            'type': 'out_invoice',
            'reference': False,
            'account_id': sale.partner_id.property_account_receivable.id,
            'partner_id': sale.partner_id.id,
            'address_invoice_id': sale.partner_invoice_id.id,
            'address_contact_id': sale.partner_order_id.id,
            'invoice_line': [(6, 0, create_ids)],
            'currency_id': sale.pricelist_id.currency_id.id,
            'comment': '',
            'payment_term': sale.payment_term.id,
            'fiscal_position': sale.fiscal_position.id or sale.partner_id.property_account_position.id,
            'is_advance': True
        }
        return inv
    
    def set_invoice_line_vals(self, cr, uid, res, sale_adv_obj, sale, context=None):
        invoice_line_adv = {}
        
        invoice_line_adv = {
            'name': sale_adv_obj.product_id.name,
            'product_id': sale_adv_obj.product_id.id,
            'account_id': res['account_id'],
            'price_unit': sale_adv_obj.price_unit,
            'quantity': sale_adv_obj.product_uom_qty,
            'discount': False,
            'uos_id': res.get('uos_id'),
            'invoice_line_tax_id': [(6, 0, res.get('invoice_line_tax_id'))],
            'account_analytic_id': sale.project_id.id or False,
            'discount': sale_adv_obj.discount,
#            'note': sale_adv_obj.notes,
            }
        return invoice_line_adv

    def compute_advance_lines(self, cr, uid, ids, context=None):
        return True

df_sale_advance_payment_inv()


class df_sale_order_line_memory(osv.osv_memory):
    _name = "df.sale.order.line.memory"
    _description = "Sales Advance Payment Invoice Line"
    
    def _amount_line(self, cr, uid, ids, field_name, arg, context=None):
        tax_obj = self.pool.get('account.tax')
        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            price = line.price_unit * (1 + (line.discount or 0.0) / 100.0)
            taxes = tax_obj.compute_all(cr, uid, line.tax_id, price, line.product_uom_qty,
                                        line.sale_order_line.order_id.partner_invoice_id.id, line.product_id,
                                        line.sale_order_line.order_id.partner_id)
            cur = line.sale_order_line.order_id.pricelist_id.currency_id
            res[line.id] = cur_obj.round(cr, uid, cur, taxes['total'])
        return res

    _columns = {
        'sale_advanced_id': fields.many2one('df.sale.advance.payment.inv', 'Advanced Line'),
        'sale_order_line': fields.many2one('sale.order.line', 'Line'),
        'product_uom_qty': fields.float('Quantity (UoM)', digits_compute=dp.get_precision('Product UoS'), required=True,
                                        readonly=False),
        'product_uom': fields.many2one('product.uom', 'Unit of Measure ', required=True, readonly=True),
        'product_uos_qty': fields.float('Quantity (UoS)', digits_compute=dp.get_precision('Product UoS'),
                                        readonly=False),
        'product_uos': fields.many2one('product.uom', 'Product UoS'),
        'price_unit': fields.float('Unit Price', required=True, digits_compute=dp.get_precision('Sale Price'),
                                   readonly=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'discount': fields.float('Discount (%)', digits=(16, 2), readonly=True),
        'price_subtotal': fields.function(_amount_line, string='Subtotal',
                                          digits_compute=dp.get_precision('Sale Price')),
        'tax_id': fields.many2many('account.tax', 'sale_order_tax', 'order_line_id', 'tax_id', 'Taxes', readonly=True),
    }
    
df_sale_order_line_memory()
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
