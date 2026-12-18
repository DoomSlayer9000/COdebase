# -*- coding: utf-8 -*-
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

from osv import osv, fields
from tools.translate import _
from tools import DEFAULT_SERVER_DATE_FORMAT, DEFAULT_SERVER_DATETIME_FORMAT
import netsvc
import time
import decimal_precision as dp
from datetime import datetime
from dateutil.relativedelta import relativedelta


class make_procurement(osv.osv_memory):
    _name = 'make.procurement'
    _inherit = 'make.procurement'

    def make_procurement(self, cr, uid, ids, context=None):
        """ Creates procurement order for selected product.
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of IDs selected
        @param context: A standard dictionary
        @return: A dictionary which loads Procurement form view.
        """
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context).login
        wh_obj = self.pool.get('stock.warehouse')
        procurement_obj = self.pool.get('procurement.order')
        wf_service = netsvc.LocalService("workflow")
        data_obj = self.pool.get('ir.model.data')

        for proc in self.browse(cr, uid, ids, context=context):
            wh = wh_obj.browse(cr, uid, proc.warehouse_id.id, context=context)
            if proc.product_id.supply_method == 'buy':
                move_type_ids = self.pool.get('df.stock.move.type'). \
                    search(cr, uid, [
                    ('type', '=', 'in'),
                    ('invoice_config', '!=', 'not_invoice')
                ])
                if move_type_ids:
                    move_type = self.pool.get('df.stock.move.type').browse(cr, uid, move_type_ids[0], context=context)
                    location_id = move_type.location_id.id
            else:
                move_type_ids = self.pool.get('df.stock.move.type'). \
                    search(cr, uid, [
                    ('type', '=', 'in'),
                    ('requires_received', '=', True),
                    ('requires_remote_cost_center', '=', True)
                ])
                if move_type_ids:
                    move_type = self.pool.get('df.stock.move.type').browse(cr, uid, move_type_ids[0], context=context)
                    location_id = move_type_ids[0].location_id.id

            if not location_id:
                location_id = wh.lot_stock_id.id

            procure_id = procurement_obj.create(cr, uid, {
                'name': 'INT: ' + str(user),
                'date_planned': proc.date_planned,
                'product_id': proc.product_id.id,
                'product_qty': proc.qty,
                'product_uom': proc.uom_id.id,
                'location_id': location_id,
                'procure_method': 'make_to_order',
                'type': 'in',
            })

            wf_service.trg_validate(uid, 'procurement.order', procure_id, 'button_confirm', cr)

        id2 = data_obj._get_id(cr, uid, 'procurement', 'procurement_tree_view')
        id3 = data_obj._get_id(cr, uid, 'procurement', 'procurement_form_view')

        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        if id3:
            id3 = data_obj.browse(cr, uid, id3, context=context).res_id

        return {
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model': 'procurement.order',
            'res_id': procure_id,
            'views': [(id3, 'form'), (id2, 'tree')],
            'type': 'ir.actions.act_window',
        }


make_procurement()


class procurement_order(osv.osv):
    _name = 'procurement.order'
    _inherit = 'procurement.order'
    _description = "Procurement"
    
    _columns = {
        'picking_id': fields.many2one('stock.picking', 'Stock Picking', ondelete='set null'),
        'message': fields.text('Latest error', help="Exception occurred while computing procurement orders."), # increased to text to hold larger messages
        'request_id': fields.many2one('df.procurement.request', 'Request'),
        'location_orig_id': fields.many2one('stock.location', 'Origin Location', help="Origin location"),
    }
    _defaults = {
        'product_qty': 1.0
    }
    def _get_orderpoint_date_planned(self, cr, uid, orderpoint, start_date, context=None):
        date_planned = start_date + \
                       relativedelta(days=orderpoint.product_id.seller_delay or 0.0)
        return date_planned.strftime(DEFAULT_SERVER_DATETIME_FORMAT)

    def action_move_assigned(self, cr, uid, ids, context=None):
        """ Changes procurement state to Running and writes message.
        @return: True
        """
        self.write(cr, uid, ids, {'state': 'running',
                'message': _('Stock picking is ready to process.')})
        return True
    
    #TODO: esto era lo que tenia y es como funciona en realidad
    def _check_make_to_stock_product(self, cr, uid, procurement, context=None):
        """ Checks procurement move state.
        @param procurement: Current procurement.
        @return: True or move id.
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        context = {}
        context.update({'lang':user.context_lang})

        ok = True
        if procurement.picking_id:
            message = False
            picking_id = procurement.picking_id.id
            move_id = procurement.move_id.id
            if not (procurement.picking_id.state in ('done','ready','cancel')):
                ok = ok and self.pool.get('stock.move').action_assign(cr, uid, [move_id])
                order_point_id = self.pool.get('stock.warehouse.orderpoint').search(cr, uid, [('product_id', '=', procurement.product_id.id)], context=context)
                if not order_point_id and not ok:
                    message = _("Not enough stock and no minimum orderpoint rule defined.")
                elif not order_point_id:
                    message = _("No minimum orderpoint rule defined.")
                elif not ok:
                    message = _("Not enough stock.")

                if message:
                    self.log(cr, uid, procurement.id, _("Procurement '%s' is in exception: ") % (procurement.name) + message)
                    cr.execute('update procurement_order set message=%s where id=%s', (message, procurement.id))
        else:
            ok=False
            message = _("Stock picking not present.")
            if message:
                self.log(cr, uid, procurement.id, _("Procurement '%s' is in exception: ") % (procurement.name) + message)
                cr.execute('update procurement_order set message=%s where id=%s', (message, procurement.id))

        return ok


    def check_buy(self, cr, uid, ids):
        """ Checks product type.
        @return: True or Product Id.
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        partner_obj = self.pool.get('res.partner')


        context = {}
        context.update({'lang':user.context_lang})

        for procurement in self.browse(cr, uid, ids):
            if procurement.product_id.product_tmpl_id.supply_method <> 'buy':
                return False
            if not procurement.product_id.seller_ids:
                cr.execute('update procurement_order set message=%s where id=%s',
                        (_('No supplier defined for this product !'), procurement.id))
                return False
            partner = procurement.product_id.seller_id #Taken Main Supplier of Product of Procurement.

            if not partner:
                cr.execute('update procurement_order set message=%s where id=%s',
                           (_('No default supplier defined for this product'), procurement.id))
                return False

            if user.company_id and user.company_id.partner_id:
                if partner.id == user.company_id.partner_id.id:
                    return False

            address_id = partner_obj.address_get(cr, uid, [partner.id], ['delivery'])['delivery']
            if not address_id:
                cr.execute('update procurement_order set message=%s where id=%s',
                        (_('No address defined for the supplier'), procurement.id))
                return False
        return True


    def check_warehouse(self, cr, uid, ids):
        """ Checks product type.
        @return: True or Product Id.
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)

        context = {}
        context.update({'lang':user.context_lang})

        for procurement in self.browse(cr, uid, ids):
            if not procurement.product_id.store_warehouse_id:
                cr.execute('update procurement_order set message=%s where id=%s',
                        (_('No default warehouse is defined for this product'), procurement.id))
                return False
        return True


    def action_confirm(self, cr, uid, ids, context=None):
        """ Confirms procurement and writes exception message if any.
        @return: True
        """
        stock_picking = self.pool.get('stock.picking')
        wf_service = netsvc.LocalService("workflow")
        move_obj = self.pool.get('stock.move')
        warehouse_obj = self.pool.get('stock.warehouse')
        location_obj = self.pool.get('stock.location')
        id_picking=False

        for procurement in self.browse(cr, uid, ids, context=context):
            if procurement.product_qty <= 0.00:
                raise osv.except_osv(_('Data Insufficient!'),
                    _('Please check the quantity in procurement order(s), it should not be 0 or less!'))
            if procurement.product_id.type in ('product', 'consu'): #TODO: consu?
                if not procurement.move_id:
                    #para crear el picking que necesita
                    location_id = procurement.location_id.id

                    move_type_ids = []


                    #encontrar el tipo de movimiento que se ajusta a la salida
                    #buscar en los de ubicaciones fijas
                    if procurement:
                        move_type_ids = self.pool.get('df.stock.move.type'). \
                            search(cr, uid, [
                            ('type', '=', 'out'),
                            ('location_config', '=', 'fixed'),
                            ('location_id', '=', location_id)
                        ])
                        #si no existe buscar en los de ubicaciones hijas
                        if len(move_type_ids) == 0:
                            move_type_ids = self.pool.get('df.stock.move.type'). \
                                search(cr, uid, [
                                ('type', '=', 'out'),
                                ('location_config', '=', 'children'),
                                ('location_id', 'in', procurement.location_id._get_parent_locations())
                            ])
                        if len(move_type_ids) == 0:
                            raise osv.except_osv(_('Error !'),
                                    _("No out type of movement able to send products to this location was found!"))
                        else:
                            move_types = self.pool.get('df.stock.move.type'). \
                                browse(cr, uid, move_type_ids)
                            move_type = move_types[0]

                        #warehouse_id = procurement.product_id.store_warehouse_id.id

                        if procurement.location_orig_id:
                            location_orig_id = procurement.location_orig_id.id
                            warehouses = warehouse_obj.search(cr, uid, [])
                            ware = ''
                            for w in warehouses:
                                warehouse = warehouse_obj.browse(cr, uid, w)
                                locations = location_obj.search(cr, uid, ['|', ('location_id', 'child_of',
                                                               [warehouse.lot_stock_id.id]),
                                                               ('id', '=', warehouse.lot_stock_id.id),
                                                               ('usage', '!=', 'view'),],)
                                if location_orig_id in locations:
                                    ware = warehouse
                            if ware == '':
                                raise osv.except_osv(_('Error !'),
                                    _("No default warehouse is defined for this product"))
                        else:
                            ware = procurement.product_id.store_warehouse_id.id
                            if not ware:
                                raise osv.except_osv(_('Error !'),
                                    _("No default warehouse is defined for this product"))
                            else:
                                ware = self.pool.get('stock.warehouse').browse(cr, uid, ware)
                                location_orig_id = ware.lot_stock_id.id




                        id_picking = stock_picking.create(cr, uid,
                                                          {
                                                              'warehouse_id': ware.id,
                                                              #'order_number': warehouse_id.last_used_order_number + 1,
                                                              'location_id': location_orig_id,
                                                              'location_dest_id': location_id,
                                                              'origin': procurement.origin,
                                                              'type': 'out',
                                                              'note': procurement.name,
                                                              'move_type_id': move_type.id,
                                                              'requires_remote_company': move_type.requires_remote_company,
                                                              'requires_remote_warehouse': move_type.requires_remote_warehouse,
                                                              'zero_quantity': move_type.zero_quantity,
                                                              'auto_price': move_type.auto_price,
                                                              'invoice_config': move_type.invoice_config,
                                                              'location_config': move_type.location_config,
                                                              'requires_remote_cost_center': move_type.requires_remote_cost_center,
                                                              'requires_deliverer': move_type.requires_deliverer,
                                                              'requires_receiver': move_type.requires_receiver,
                                                              'requires_external_receiver': move_type.requires_external_receiver,
                                                              'remote_cost_center_id': (False,
                                                                                        procurement.location_id.analytic_account_id and procurement.location_id.analytic_account_id.id or False)[
                                                                  move_type.requires_remote_cost_center],
                                                              'remote_warehouse_id': (False,
                                                                                      procurement.location_id.remote_warehouse_id and procurement.location_id.remote_warehouse_id.id or False)[
                                                                  move_type.requires_remote_warehouse],
                                                              'remote_company_id': (False,
                                                                                    procurement.location_id.remote_company_id and procurement.location_id.remote_company_id.id or False)[
                                                                  move_type.requires_remote_company],
                                                          }, context
                        )

                        move_id = move_obj.create(cr, uid, {
                            'name': procurement.name,
                            'location_id': location_orig_id,
                            'location_dest_id': procurement.location_id.id,
                            'product_id': procurement.product_id.id,
                            'product_qty': procurement.product_qty,
                            'product_uom': procurement.product_uom.id,
                            'date_expected': procurement.date_planned,
                            'state': 'draft',
                            'company_id': procurement.company_id.id,
                            'picking_id': id_picking,
                        })
                        #move_obj.action_confirm(cr, uid, [id], context=context)
                        self.write(cr, uid, [procurement.id], {'move_id': move_id, 'close_move': False, 'picking_id': id_picking})

                    if id_picking:
                        wf_service.trg_validate(uid, 'stock.picking', id_picking, 'df_stock_picking_btn_process', cr)


        self.write(cr, uid, ids, {'state': 'confirmed', 'message': ''})
        return True


    def action_done(self, cr, uid, ids):
        """ Changes procurement state to Done and writes Closed date.
        @return: True
        """
        super(procurement_order, self).action_done(cr, uid, ids)

        procurements = self.browse(cr, uid, ids)
        procurement_request = self.pool.get('df.procurement.request')
        list_request = []

        for procurement in procurements:
            procurement_request.change_state(cr, uid, [procurement.request_id.id], procurement.id)
        return True

    def action_cancel(self, cr, uid, ids):
        """ Cancels procurement and writes move state to Assigned.
        @return: True
        """
        todo = []
        list_request = []
        picking_obj = self.pool.get('stock.picking')
        procurement_request = self.pool.get('df.procurement.request')
        for proc in self.browse(cr, uid, ids):
            if proc.picking_id:
                if proc.picking_id.state in ('done'):
                    raise osv.except_osv(_('Error !'),
                     _("Can not cancel this procurement order because its stock picking is already done"))

                if proc.picking_id.state not in ('done', 'cancel'):
                    todo.append(proc.move_id.id)
        
        if len(todo):
            picking_obj.action_cancel(cr, uid, todo)
        
        self.write(cr, uid, ids, {'state': 'cancel'})
        wf_service = netsvc.LocalService("workflow")
        for id in ids:
            procurement = self.browse(cr, uid, id)
            procurement_request.change_state(cr, uid, [procurement.request_id.id], procurement.id)
            wf_service.trg_trigger(uid, 'procurement.order', id, cr)

        return True


procurement_order()


class df_procurement_request(osv.osv):
    _name = "df.procurement.request"
    _description = "Request for Procurement"
    _rec_name = 'code'

    def __update_values(self, cr, uid, vals, context):
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        vals.update({'company_id': user.company_id.id})

    _columns = {
        'code': fields.char('Number of the request', size=120),
        #'description': fields.char('Description', size=255, required=True,help=''),
        'state': fields.selection([('draft', 'Draft'), ('request', 'Requested'), ('done', 'Done'),
                                   ('cancel', 'Canceled')], 'State', required=True),
        'emission_date': fields.datetime('Emission Date', help="Emission date of the request", required=True, readonly=True),
        'date_planned': fields.datetime('Scheduled date', required=True, select=True),
        'delivery_date': fields.datetime('Delivery Date', help="Delivery Date"),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'line_ids': fields.one2many('df.procurement.request.line',
                                       'procurement_request_id', 'Requested Products'),
        'location_id': fields.many2one('stock.location', 'Origin Location', help="Origin location"),
        'location_dest_id': fields.many2one('stock.location', 'Destination Location', required=True, help="Destination location"),
        'remote_warehouse_id': fields.many2one('stock.warehouse', 'Requester Warehouse'),


    }
    _defaults = {
        'code': lambda self, cr, uid, context={}: self.pool.get('ir.sequence').get(cr, uid, 'asset_request_sequence'),
        'state': 'draft',
        'emission_date': time.strftime('%Y-%m-%d %H:%M:%S'),
        'company_id': lambda s, cr, uid, c: s.pool.get('res.company'). \
            _company_default_get(cr, uid, 'df.procurement.request', context=c),
    }

    def change_state(self, cr, uid, ids, procurement):
        #TODO: check this
        if ids[0] != False:
            requests = self.browse(cr, uid, ids)
            procurement_order = self.pool.get('procurement.order')
            request_line = self.pool.get('df.procurement.request.line')
            obj_procurement_order = procurement_order.browse(cr, uid, procurement)

            for request in requests:
                #para cancelar o confirmar las lineas de la solicitud
                request_lines = request_line.search(cr, uid, [
                    ('procurement_id', '=', procurement),
                    ('procurement_request_id', '=', request.id)
                ])

                if obj_procurement_order.state == 'cancel':
                    request_line.write(cr, uid, request_lines, {'state': 'cancel'}, context=None)
                elif obj_procurement_order.state == 'done':
                    request_line.write(cr, uid, request_lines, {'state': 'done'}, context=None)


                request_lines_list = request_line.search(cr, uid, [
                    ('state', 'not in', ['done', 'cancel']),
                    ('procurement_request_id', '=', request.id)
                ])
                if len(request_lines_list) == 0:
                    request_lines_list = request_line.search(cr, uid, [
                        ('state', 'in', ['done']),
                        ('procurement_request_id', '=', request.id)
                    ])
                    if len(request_lines_list) > 0:
                        self.write(cr, uid, [request.id], {'state': 'done'}, context=None)
                    else:
                        self.write(cr, uid, [request.id], {'state': 'cancel'}, context=None)
        return True

    def request(self, cr, uid, ids, context=None):
        procurement_request = self.browse(cr, uid, ids[0], context)
        procurement_obj = self.pool.get('procurement.order')
        product_obj = self.pool.get('product.product')

        for line in procurement_request.line_ids:
            if procurement_request.location_id.id:
                location = procurement_request.location_id.id
            else:
                if not line.product_id.store_warehouse_id.lot_stock_id:
                    raise osv.except_osv(_('Error !'),
                         _("No default warehouse is defined for the product: '%s'") % line.product_id.name)

                location = line.product_id.store_warehouse_id.lot_stock_id.id

            context.update({
                'states': ['done'],
                'what': ['in', 'out'],
                'location': [location]
            })
            availability = product_obj.get_product_available(cr, uid, [line.product_id.id], context=context)
            product_qty_available = availability[line.product_id.id]

            if product_qty_available >= line.required_qty:
                procure_method = 'make_to_stock'
            else:
                procure_method = 'make_to_order'
            
            #changed to this
            #procure_method = 'make_to_stock'
            #
            #if line.product_id.store_warehouse_id:
            #    if line.product_id.store_warehouse_id.lot_stock_id.id==procurement_request.location_id.id:
            #        procure_method = 'make_to_order'
            #

            #if procurement_request.location_id.usage == 'asset' and line.product_id.categ_id.asset == False:
            #    raise osv.except_osv(_('Error !'),
            #         _("Location of asset should select products of the category of asset products"))

            procurement_id = procurement_obj.create(cr, uid, {
                'name': procurement_request.code,
                'origin': procurement_request.code,
                'date_planned': procurement_request.date_planned,
                'product_id': line.product_id.id,
                'product_qty': line.required_qty,
                'product_uom': line.product_id.uom_id.id,
                'location_id': procurement_request.location_dest_id.id,
                'location_orig_id': procurement_request.location_id.id,
                'procure_method': procure_method,
                'company_id': procurement_request.company_id.id,
                'request_id': procurement_request.id,
            })
            self.pool.get('df.procurement.request.line').write(cr, uid, line.id, {'procurement_id': procurement_id, 'state': 'request'}, context=context)

            #log the creation of procurement orders
            ctx = context.copy()
            procurement = procurement_obj.browse(cr, uid, procurement_id)
            message = _("Procurement order '%s' was created.") % procurement.name
            self.pool.get('procurement.order').log(cr, uid, procurement_id, message, context=ctx)
        
        self.write(cr, uid, ids, {'state': 'request'}, context=context)
        return ids

    def create(self, cr, uid, vals, context=None):
        context = context or {};
        if vals['line_ids'] == [] or not vals['line_ids']:
            raise osv.except_osv(_('Warning !'), _('Must exist one supply request at least.'))
        return super(df_procurement_request, self).create(cr, uid, vals, context)

    def unlink(self, cr, uid, ids, context=None):
        for request in self.browse(cr, uid, ids, context=context):
            if request.state not in ('draft', 'cancel'):
                raise osv.except_osv(_('Warning !'), _("Can not delete a non 'draft' or 'canceled' procurement request."))
        return super(df_procurement_request, self).unlink(cr, uid, ids, context=context)


df_procurement_request()


class df_procurement_request_line(osv.osv):
    _name = "df.procurement.request.line"
    _description = "Request Procurement Detail Line"
    
    def name_get(self,cr,uid,ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        lines = self.browse(cr, uid, ids, context=context)
        res = []
        for record in lines:
            qty=record.required_qty
            product_name = record.product_id.name_get()
            product_uom_name = record.product_id.product_uom.name_get()
            location_name = record.location_id.name_get()
            
            name = str(qty) + ' ' + product_uom_name + ' ' + product_name +' '+location_name
            res.append((record.id, name))
        return res
    
    def onchange_product_id(self,cr,uid,ids,product_id):
        if product_id:
            product=self.pool.get('product.product').browse(cr,uid,product_id)
            res = {'value':{'product_uom':product.uom_id.id}}
        else:
            res = {'value':{'product_uom':False}}
            
        return res
    
    _columns = {
        'product_id': fields.many2one('product.product', 'Product',required=True),
        'required_qty': fields.float('Required Quantity', required=True),
        'product_uom': fields.many2one('product.uom', 'Product UOM', required=True),
        'procurement_request_id': fields.many2one('df.procurement.request', 'Request for Procurement',
                                                  ondelete='cascade', required=True),
        'state': fields.selection([('draft', 'Draft'), ('request', 'Requested'), ('done', 'Done'),
                                   ('cancel', 'Canceled')], 'State', required=True),
        'procurement_id': fields.many2one('procurement.order', 'Procurement')
    }
    _defaults = {
        'required_qty': 1.0,
        'state': 'draft'
    }
df_procurement_request_line()


class df_stock_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"

    def picking_done(self, cr, uid, ids, context=None):
        picking_obj = self.pool.get('stock.picking')
        procurement = self.pool.get('procurement.order')
        picking = picking_obj.browse(cr, uid, ids[0])
        move_list = []
        procurement_list = []
        context = context

        ids_procurement = procurement.search(cr, uid, [
            ('state', '!=', 'done'),
        ])
        list_procurement = procurement.browse(cr, uid, ids_procurement)
        for l in list_procurement:
            move_list.append(l.move_id.id)

        for move in picking.move_lines:
            if move.id in move_list:
                ids_procurement = procurement.search(cr, uid, [
                    ('state', '!=', 'done'),
                    ('move_id', '=', move.id)
                ])
                procurement_list.append(ids_procurement[0])

        procurement.action_done(cr, uid, procurement_list)

        return super(df_stock_picking, self).picking_done(cr, uid, ids, context)

    def unlink(self, cr, uid, ids, context=None):
        pickings = self.browse(cr, uid, ids)
        procurement_order = self.pool.get('procurement.order')

        for picking in pickings:
            ids_procurement = procurement_order.search(cr, uid, [
                ('picking_id', '=', picking.id)
            ])
            procurement_order.action_cancel(cr, uid, ids_procurement)

        return super(df_stock_picking, self).unlink(cr, uid, ids)

    def picking_cancel(self, cr, uid, ids, context=None):
        picking_obj = self.pool.get('stock.picking')
        picking = picking_obj.browse(cr, uid, ids[0])
        procurement_order = self.pool.get('procurement.order')

        ids_procurement = procurement_order.search(cr, uid, [
            ('picking_id', '=', picking.id)
        ])
        procurement_order.action_cancel(cr, uid, ids_procurement)

        return super(df_stock_picking, self).picking_cancel(cr, uid, ids, context)


df_stock_picking()

class df_stock_warehouse_orderpoint(osv.osv):
    """
    Defines Minimum stock rules.
    """
    _name = "stock.warehouse.orderpoint"
    _inherit = 'stock.warehouse.orderpoint'
    _description = "Minimum Inventory Rule"

    def _default_uom(self, cr, uid, context):
        if context.has_key('default_product_id'):
            product_id = self.pool.get('product.product').browse(cr, uid, context['default_product_id'])
            return product_id.uom_id.id
        else:
            return False
    _defaults = {
        'product_uom': _default_uom,

    }
df_stock_warehouse_orderpoint()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: