from osv import fields, osv
from osv import osv
from tools.translate import _
from datetime import datetime, timedelta
import netsvc


class df_sale_order(osv.osv):
    _inherit = 'sale.order'

    def _create_pickings_and_procurements(self, cr, uid, order, order_lines, picking_id=False, context=None):
        """Create the required procurements to supply sale order lines, also connecting
        the procurements to appropriate stock moves in order to bring the goods to the
        sale order's requested location.

        If ``picking_id`` is provided, the stock moves will be added to it, otherwise
        a standard outgoing picking will be created to wrap the stock moves, as returned
        by :meth:`~._prepare_order_picking`.

        Modules that wish to customize the procurements or partition the stock moves over
        multiple stock pickings may override this method and call ``super()`` with
        different subsets of ``order_lines`` and/or preset ``picking_id`` values.

        :param browse_record order: sale order to which the order lines belong
        :param list(browse_record) order_lines: sale order line records to procure
        :param int picking_id: optional ID of a stock picking to which the created stock moves
                               will be added. A new picking will be created if ommitted.
        :return: True
        """
        move_obj = self.pool.get('stock.move')
        picking_obj = self.pool.get('stock.picking')
        procurement_obj = self.pool.get('procurement.order')
        proc_ids = []

        for line in order_lines:
            if line.state == 'done':
                continue

            date_planned = self._get_date_planned(cr, uid, order, line, order.date_order, context=context)

            #validando cuando el producto no tiene warehouse
            if not line.product_id.store_warehouse_id and line.product_id.product_tmpl_id.type in ('product'):
                raise osv.except_osv(_("Error!"),
                                     _('You must define a store for the product "%s".') % (line.product_id.name))

            if line.product_id:
                if line.product_id.product_tmpl_id.type in ('product'):
                    if not picking_id:
                        picking_id = picking_obj.create(cr, uid, self._prepare_order_picking(cr, uid, order,
                                                                                             line.product_id.store_warehouse_id.id,
                                                                                             context=context))
                    move_id = move_obj.create(cr, uid, self._prepare_order_line_move(cr, uid, order, line, picking_id,
                                                                                     date_planned, context=context))

                    #para que no cree procurement para los productos de tipo servicio
                    proc_id = procurement_obj.create(cr, uid,
                                                 self._prepare_order_line_procurement(cr, uid, order, line, move_id,
                                                                                      date_planned, context=context))
                    proc_ids.append(proc_id)
                    line.write({'procurement_id': proc_id})
                    self.ship_recreate(cr, uid, order, line, move_id, proc_id)
                else:
                    # a service has no stock move
                    picking_id=False
                    move_id = False



        wf_service = netsvc.LocalService("workflow")
        if picking_id:
            self.pool.get('stock.picking').picking_process(cr, uid, [picking_id])

        for proc_id in proc_ids:
            wf_service.trg_validate(uid, 'procurement.order', proc_id, 'button_confirm', cr) 

        val = {}
        if order.state == 'shipping_except':
            val['state'] = 'progress'
            val['shipped'] = False

            if (order.order_policy == 'manual'):
                for line in order.order_line:
                    if (not line.invoiced) and (line.state not in ('cancel', 'draft')):
                        val['state'] = 'manual'
                        break
        order.write(val)
        return True

    def _prepare_order_picking(self, cr, uid, order, warehouse_id, context=None):

        #get the move type
        move_type_ids = self.pool.get('df.stock.move.type').search(cr, uid, [('type', '=', 'out'),
                                                                             ('invoice_config', '!=', 'not_invoice'),
                                                                             ('location_id', '=', order.partner_id.property_stock_customer.id)])
        move_types = self.pool.get('df.stock.move.type').browse(cr, uid, move_type_ids)
        if not move_types:
            raise osv.except_osv(_("Error!"), _('You must define the movement type associated to location of sale.'))
        move_type = move_types[0]

        warehouse = self.pool.get('stock.warehouse').browse(cr, uid, warehouse_id)
#        order_date = datetime.strptime(order.date_order, "%Y-%m-%d")
#        picking_date = order_date + timedelta(hours=datetime.today().hour, minutes=datetime.today().minute)
        today = fields.date.context_today(self, cr, uid, context=context)
        date_today = datetime.strptime(today, "%Y-%m-%d")
        date = date_today + timedelta(hours=datetime.today().hour, minutes=datetime.today().minute, seconds=datetime.today().second)

        pick_name = self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out')
        return {
            'name': pick_name,
            'origin': order.name,
            'date': date,
            'type': 'out',
            'move_type': order.picking_policy,
            'sale_id': order.id,
            'address_id': order.partner_shipping_id.id,
            'note': order.note,
            'invoice_id': False,
#            'invoice_config': (order.order_policy == 'picking' and 'creates_manual_invoice') or move_type.invoice_config,
            'invoice_config': (order.order_policy != 'prepaid' and 'creates_manual_invoice') or 'requires_invoice_closed',
            'invoice_state': (order.order_policy == 'picking' and '2binvoiced') or 'invoiced',
            'company_id': order.company_id.id,
            'move_type_id': move_type.id,
            'warehouse_id': warehouse.id,
            'location_id': False,
            'location_dest_id': order.partner_id.property_stock_customer.id,
            'partner_id': order.partner_id.id,
            'state': 'draft'
        }
    
    def _prepare_order_line_move(self, cr, uid, order, line, picking_id, date_planned, context=None):
        picking=self.pool.get('stock.picking').browse(cr, uid,picking_id,context)
        location_id = picking.warehouse_id.lot_stock_id.id
        output_id = picking.location_dest_id.id
        
        today = fields.date.context_today(self, cr, uid, context=context)
        date_today = datetime.strptime(today, "%Y-%m-%d")
        date = date_today + timedelta(hours=datetime.today().hour, minutes=datetime.today().minute, seconds=datetime.today().second)

        return {
            'name': line.name[:250],
            'picking_id': picking_id,
            'product_id': line.product_id.id,
            'date': date,
            'date_expected': date_planned,
            'product_qty': line.product_uom_qty,
            'product_uom': line.product_uom.id,
            'product_uos_qty': (line.product_uos and line.product_uos_qty) or line.product_uom_qty,
            'product_uos': (line.product_uos and line.product_uos.id)\
                    or line.product_uom.id,
            'product_packaging': line.product_packaging.id,
            'address_id': line.address_allotment_id.id or order.partner_shipping_id.id,
            'location_id': location_id,
            'location_dest_id': output_id,
            'sale_line_id': line.id,
            'tracking_id': False,
            'state': 'draft',
            #'state': 'waiting',
            'note': line.notes,
            'company_id': order.company_id.id,
            'price_unit': 0.0
        }
    
    def _prepare_order_line_procurement(self, cr, uid, order, line, move_id, date_planned, context=None):
        move = False
        if move_id:
            move=self.pool.get('stock.move').browse(cr,uid,move_id)
        return {
            'name': line.name,
            'origin': order.name,
            'date_planned': date_planned,
            'product_id': line.product_id.id,
            'product_qty': line.product_uom_qty,
            'product_uom': line.product_uom.id,
            'product_uos_qty': (line.product_uos and line.product_uos_qty)\
                    or line.product_uom_qty,
            'product_uos': (line.product_uos and line.product_uos.id)\
                    or line.product_uom.id,
            'location_id': order.partner_id.property_stock_customer.id,
            'procure_method': line.type,
            'move_id': move_id,
            'picking_id': move and move.picking_id.id or False,
            'company_id': order.company_id.id,
            'note': line.notes,
        }
            
    def action_invoice_picking_create(self, cr, uid, ids, context=None):
        inv_model = self.pool.get('account.invoice')
        order_model = self.pool.get('sale.order')
        invoice_id = super(df_sale_order, self).action_invoice_create(cr, uid, ids, context)
        invoice_obj = inv_model.browse(cr, uid, invoice_id, context=context)
        order = order_model.browse(cr, uid, ids[0], context=context)
        if order.order_policy == 'prepaid':
            invoice_obj.write({'provide_picking': True})
        return invoice_id

df_sale_order()


class df_sale_advance_payment_inv(osv.osv_memory):
    _inherit = "df.sale.advance.payment.inv"

    def create_invoices(self, cr, uid, ids, context=None):
        inv_model = self.pool.get('account.invoice')
        order_model = self.pool.get('sale.order')
        invoice = super(df_sale_advance_payment_inv, self).create_invoices(cr, uid, ids, context)
        invoice_id = invoice['context']['invoice_id']
        invoice_obj = self.pool.get('account.invoice')
        order = order_model.browse(cr, uid, context['sale_order_id'], context=context)
        if order.order_policy == 'prepaid':
            invoice_obj.write(cr, uid, invoice_id, {'provide_picking': True}, context=context)
#        return {
#            'name': _('Open Invoice'),
#            'view_type': 'form',
#            'view_mode': 'form',
#            'res_model': 'sale.open.invoice',
#            'type': 'ir.actions.act_window',
#            'target': 'new',
#            'context': context
#        }
        return {'type':'ir.actions.act_window_close'}


df_sale_advance_payment_inv()