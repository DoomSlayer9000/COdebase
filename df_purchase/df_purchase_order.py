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

from osv import fields, osv
import decimal_precision as dp
from tools.translate import _
from datetime import datetime, date, timedelta
import time
import netsvc
from tools import DEFAULT_SERVER_DATE_FORMAT, DEFAULT_SERVER_DATETIME_FORMAT


class purchase_order(osv.osv):

    _inherit = 'purchase.order'

    def create(self, cr, uid, vals, context=None):
        seq = self.pool.get('ir.sequence').next_by_code(cr, uid,
                                                        'purchase.order')
        vals.update({'name': seq})
        return super(purchase_order, self).create(cr, uid, vals,
                                                  context=context)

    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        if context.get('search_default_draft') == 1:
            if view_type == 'form':
                return _('Request/Offer')
            else:
                return _('Requests/Offers')
        return False

    def onchange_warehouse_id(self, cr, uid, ids, warehouse_id, flag):
        if not warehouse_id:
            return {}
        if warehouse_id and not flag:
            return {'value': {'warehouse_id': False, 'flag': True}}
        elif warehouse_id and flag:
            warehouse = self.pool.get('stock.warehouse').browse(cr, uid,
                                                                warehouse_id)
            return {'value': {'location_id': warehouse.lot_input_id.id,
                              'dest_address_id': False}}

    def onchange_price_list(self, cr, uid, ids, pricelist_id, lines_ids,
                            partner_id, current_date, context=None):
        """
        onchange handler of product_id.
        """
        if context is None:
            context = {}

        res = {}
        temp_exists = {}
        lines_contract = []

        # - determine product_qty and date_planned based on seller info
        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)

        if not pricelist_id:
            return {}
        product_pricelist = self.pool.get('product.pricelist')
        pricelist_obj = product_pricelist.browse(cr, uid, pricelist_id,
                                                 context)
        currency_id = pricelist_obj.currency_id.id
        line_model = self.pool.get('purchase.order.line')
        product_product = self.pool.get('product.product')

        for line in lines_ids:
            if line[0] == 2:
                line_model.unlink(cr, uid, [line[1]])
            if line[0] == 4:
                temp_exists = {}
                line_obj = line_model.browse(cr, uid, line[1], context)
                product_qty = line_obj.product_qty  # quantity
                product = line_obj.product_id
                name = line_obj.name
                price_unit = line_obj.price_unit
                price_subtotal = line_obj.price_subtotal  # amount
                account_analytic_id = line_obj.account_analytic_id.id

                temp_exists.update({'account_analytic_id': account_analytic_id,
                                    'price_subtotal': price_subtotal,
                                    'product_qty': product_qty, 'name': name,
                                    'product_id': product.id})

            elif line[0] == 0:
                temp = line[2]
                product_qty = temp['product_qty']
                product = product_product.browse(cr, uid, temp['product_id'],
                                                 context)
                price_unit = temp['price_unit']

            elif line[0] == 1:
                temp_exists = {}
                line_obj = line_model.browse(cr, uid, line[1], context)
                temp = line[2]
                product_id = temp['product_id'] if 'product_id' in temp else \
                                                        line_obj.product_id.id
                product = product_product.browse(cr, uid, product_id, context)
                product_qty = temp['product_qty'] if \
                            'product_qty' in temp else  line_obj.product_qty
#price_unit = temp['price_unit'] if 'price_unit' in temp else
#line_obj.price_unit
                name = temp['name'] if 'name' in temp else line_obj.name
                price_subtotal = temp['price_subtotal'] if \
                        'price_subtotal' in temp else line_obj.price_subtotal
                account_analytic_id = temp['account_analytic_id'] if \
                            'account_analytic_id' in temp else \
                                            line_obj.account_analytic_id.id

                temp_exists.update({'account_analytic_id': account_analytic_id,
                                    'price_unit': price_unit,
                                    'price_subtotal': price_subtotal,
                                    'product_qty': product_qty, 'name': name,
                                    'product_id': product.id})

#                uom_id = product.uom_po_id.id

            temp_rate = line_model.onchange_rate(cr, uid, ids, currency_id,
                                     product_qty, pricelist_id, price_unit,
                                     product.id, partner_id, current_date,
                                     context)['value']

            if line[0] == 4 or line[0] == 1:
                temp_exists.update(temp_rate)
                line[2] = temp_exists
                lines_contract.append((1, line[1], line[2]))
            elif line[0] == 0:
                line[2].update(temp_rate)
                lines_contract.append((0, 0, line[2]))

        if lines_contract:
            res.update({'order_line': lines_contract})

        return {'value': res}

    def onchange_line(self, cr, uid, ids, order_lines, context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        purchase_order_line = self.pool.get('purchase.order.line')
        res = {}
#        found = False
#        val = False
        purchase_need_id = False
        list_purchase_need = []
        for order_line in order_lines:
            if order_line[0] != 2:
                if order_line[0] == 4:
                    line = purchase_order_line.browse(cr, uid, order_line[1],
                                                      context)
                    purchase_need_id = line.purchase_need
                elif order_line[0] == 1:
                    if not order_line[2].get('purchase_need', False):
                        line = purchase_order_line.browse(cr, uid,
                                                      order_line[1], context)
                        purchase_need_id = line.purchase_need
                    if order_line[2].get('purchase_need', False):
                        purchase_need_id = order_line[2].get('purchase_need',
                                                             False)
                else:
                    purchase_need_id = order_line[2].get('purchase_need',
                                                         False)
            if purchase_need_id != False and purchase_need_id not in \
                                                            list_purchase_need:
                list_purchase_need.append(purchase_need_id)
            elif purchase_need_id in list_purchase_need:
                raise osv.except_osv(_('Invalid action !'), 
                         _('The purchase need %s is associated with another purchase order line of this purchase order.') % (purchase_need_id))

        return {'value': res}

    def onchange_partner_id(self, cr, uid, ids, partner_id, context=None):
        partner = self.pool.get('res.partner')
        if not partner_id:
            return {'value': {'partner_address_id': False,
                              'fiscal_position': False}}
        supplier_address = partner.address_get(cr, uid, [partner_id],
                                               ['default'])
        supplier = partner.browse(cr, uid, partner_id)
        pricelist = supplier.property_product_pricelist_purchase.id
        if pricelist:
            pricelist_object = self.pool.get("product.pricelist").browse(cr,
                                             uid, pricelist, context=context)
            currency_id = pricelist_object.currency_id.id
        fiscal_position = supplier.property_account_position and \
                            supplier.property_account_position.id or False
        return {'value': {'partner_address_id': supplier_address['default'],
                          'pricelist_id': pricelist,
                          'fiscal_position': fiscal_position,
                          'currency_id': currency_id}}

    def action_picking_create(self, cr, uid, ids, context=None):
        picking_ids = []
        for order in self.browse(cr, uid, ids):
            picking_ids.extend(self._create_pickings(cr, uid, order,
                                     order.order_line, None, context=context))

# Must return one unique picking ID: the one to connect in the subflow of the
#purchase order.
# In case of multiple (split) pickings, we should return the ID of the
#critical one, i.e. the
# one that should trigger the advancement of the purchase workflow.
# By default we will consider the first one as most important, but this
#behavior can be overridden.
# wf_service = netsvc.LocalService("workflow")
# for pick in picking_ids:
#    wf_service.trg_validate(uid, 'stock.picking', pick,
#'df_stock_picking_btn_process', cr)

        return picking_ids[0] if picking_ids else False

    def _create_pickings(self, cr, uid, order, order_lines, picking_id=False,
                         context=None):
        """Creates pickings and appropriate stock moves for given order lines,
        then confirms the moves, makes them available, and confirms
        the picking.

        If ``picking_id`` is provided, the stock moves will be added to it,
        otherwise a standard outgoing picking will be created to wrap the
        stock moves, as returned by :meth:`~._prepare_order_picking`.

        Modules that wish to customize the procurements or partition the stock
        moves over multiple stock pickings may override this method and call
        ``super()`` with different subsets of ``order_lines`` and/or preset
        ``picking_id`` values.

        :param browse_record order: purchase order to which the order lines
        belong
        :param list(browse_record) order_lines: purchase order line records
        for which picking and moves should be created.
        :param int picking_id: optional ID of a stock picking to which the
        created stock moves will be added. A new picking will be created if
        omitted.
        :return: list of IDs of pickings used/created for the given
        order lines (usually just one)
        """
#        if not picking_id:
#            picking_id = self.pool.get('stock.picking').create(cr, uid,
#self._prepare_order_picking(cr, uid, order, context=context))
#        todo_moves = []
#        stock_move = self.pool.get('stock.move')
#        wf_service = netsvc.LocalService("workflow")
#        for order_line in order_lines:
#            if not order_line.product_id:
#                continue
#            if order_line.product_id.type in ('product', 'consu'):
#                move = stock_move.create(cr, uid,
#self._prepare_order_line_move(cr, uid, order, order_line, picking_id,
#context=context))
#                if order_line.move_dest_id:
#         order_line.move_dest_id.write({'location_id': order.location_id.id})
#                todo_moves.append(move)

        # stock_move.action_confirm(cr, uid, todo_moves)
        # stock_move.force_assign(cr, uid, todo_moves)
        # wf_service.trg_validate(uid, 'stock.picking', picking_id,
#        'button_confirm', cr)

        line_product_ids = []
        line_service_ids = []
        warehouse_ids = []
        product_obj = self.pool.get('product.product')

        todo_moves = []
        stock_move = self.pool.get('stock.move')
        wf_service = netsvc.LocalService("workflow")
        for order_line in order_lines:
            if not order_line.product_id:
                continue
            if order_line.product_id.type == 'product':
                line_product_ids.append(order_line.id)
                store_id = order_line.product_id.store_warehouse_id.id
                if not store_id:
                    raise osv.except_osv(_('Error !'),
                         _('The product must have a warehouse default.'))
                if not store_id in warehouse_ids:
                    warehouse_ids.append(store_id)
            else:
                line_service_ids.append(order_line.id)
        picking_ids = []
        for warehouse_id in warehouse_ids:
            create_ids = []
            lines = []
#            invoices = {}
#            for o in self.browse(cr, uid, ids, context=context):
            for so_line in order_lines:
                if so_line.id in line_product_ids:
                    product = product_obj.browse(cr, uid,
                                                 so_line.product_id.id,
                                                 context=context)
                    if product.store_warehouse_id.id == warehouse_id:
                        lines.append(so_line.id)
                        create_ids.append(so_line)

            store_obj = self.pool.get('stock.warehouse').browse(cr, uid,
                                                                warehouse_id)

            #if not picking_id:
            picking_id = self.pool.get('stock.picking').create(cr, uid,
                                           self._prepare_order_picking(cr, uid,
                                                           order, store_obj,
                                                           context=context))
            picking_ids.append(picking_id)
            for id_line in create_ids:
                move = stock_move.create(cr, uid,
                                         self._prepare_order_line_move(cr, uid,
                                                           order, id_line,
                                                           picking_id,
                                                           context=context))
            if order_line.move_dest_id:
                order_line.move_dest_id.write(
                                      {'location_id': order.location_id.id})
            todo_moves.append(move)

        if line_service_ids:
            self.action_invoice_create(cr, uid, [order.id], context=context)

            #wf_service = netsvc.LocalService("workflow")
            #wf_service.trg_validate(uid, 'stock.picking', picking_ids,
#            'button_confirm', cr)

        return picking_ids

    def _prepare_order_picking(self, cr, uid, order, warehouse_id,
                               context=None):
        #get the move type
        move_type_ids = self.pool.get('df.stock.move.type').search(cr, uid,
                                   [('type', '=', 'in'),
                                    ('invoice_config', '!=', 'not_invoice')])
        move_types = self.pool.get('df.stock.move.type').browse(cr, uid,
                                                                move_type_ids)
        if not move_types:
            raise osv.except_osv(_("Error!"),
                            _("Can not find any incoming move type requiring "
                              "backing document"))

        move_type = move_types[0]

        #get the warehouse
#        warehouse = order.warehouse_id
#        if not warehouse:
#            order_number = 25698
#        else:
#            order_number = order.warehouse_id.last_used_order_number + 1
##
#raise osv.except_osv(_("Error!"),_('Can not find any warehouse from the
#purchase order.'))

        #vdate = str(datetime.strptime(order.date_order,'%Y-%m-%d'))
        #today = datetime.today().strftime('%Y-%m-%d 00:00:00')

        return {
            'name': self.pool.get('ir.sequence').get(cr, uid,
                                                     'stock.picking.in'),
            'origin': order.name + \
                            ((order.origin and (':' + order.origin)) or ''),
            'date': time.strftime('%Y-%m-%d %H:%M:%S'),
            'type': 'in',
            'address_id': \
                    order.dest_address_id.id or order.partner_address_id.id,
            'invoice_state': \
                '2binvoiced' if order.invoice_method == 'picking' else 'none',
            'purchase_id': order.id,
            'company_id': order.company_id.id,
            'move_type_id': move_type.id,
            'warehouse_id': warehouse_id.id,
            'location_id': order.partner_id.property_stock_supplier and \
                            order.partner_id.property_stock_supplier.id  or \
                            move_type.location_id.id,
            'location_dest_id': False,
            'partner_id': order.partner_id.id,
            'invoice_config': move_type.invoice_config,
            'state': 'draft',
            'initial_load': False,
            'requires_remote_warehouse': move_type.requires_remote_warehouse,
            'requires_remote_cost_center': \
                                        move_type.requires_remote_cost_center,
            'requires_remote_company': move_type.requires_remote_company,
            'requires_receiver': move_type.requires_receiver,
            'requires_external_receiver': move_type.requires_external_receiver,
            'requires_deliverer': move_type.requires_deliverer,
            'move_lines': [],
        }

    def _prepare_order_line_move(self, cr, uid, order, order_line, picking_id,
                                 context=None):

        res = super(purchase_order, self)._prepare_order_line_move(cr, uid,
                                       order, order_line, picking_id, context)
        picking = self.pool.get('stock.picking').browse(cr, uid, picking_id)
        vals = {
            'product_qty': 0,
            'product_uos_qty': 0,
            'location_dest_id': picking.warehouse_id.lot_stock_id.id
        }
        res.update(vals)
        return res

    def _get_expired_date(self, cr, uid, ids, field_name, args, context=None):
        res = {}

        for purchase_order in self.browse(cr, uid, ids):

            state_id = purchase_order.state
            vdate = None

            if state_id == 'approved':
                vdate = datetime.strptime(purchase_order.date_order,
                                          '%Y-%m-%d')
                today = datetime.today()
                if vdate < today:
                    res[purchase_order.id] = 1
                else:
                    res[purchase_order.id] = 0
            else:
                res[purchase_order.id] = 0
        return res

    def action_pending(self, cr, uid, ids, context=None):
        if context is None:
            context = {'lang': self.pool.get('res.users').browse(cr, uid,
                                             [uid], context)[0].context_lang}
        for obj in self.browse(cr, uid, ids, context):
            if not obj.order_line:
                raise osv.except_osv(_('Error !'),
                 _('You cannot pending a purchase order without any lines.'))
        purchase = self.browse(cr, uid, ids[0], context)
        if(purchase.order_line):
            for line in purchase.order_line:
                if line.price_unit == 0.0:
                    raise osv.except_osv(_('Error !'),
                    _('The price of the product in the line can not be zero.'))
        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=context):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'pending'})
        self.write(cr, uid, ids, {'state': 'pending', }, context=context)
        return True

    def action_refused(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=context):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'refuse'})

        self.write(cr, uid, ids, {'state': 'refuse', }, context)
        return True

    def action_approved_request(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=context):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'approved_request'})

        self.write(cr, uid, ids, {'state': 'approved_request'}, context)
        return True

    def action_purhase_approved_request(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        wf_service = netsvc.LocalService("workflow")
        wf_service.trg_validate(uid, 'purchase.order', ids[0],
                                'purchase_approved_request', cr)
        return True

    def action_done(self, cr, uid, ids, context=None):
        """Modifies the state of the current order to done, and if there is
        any need that linked to that order, modify the state of the need
        to close"""

        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=context):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                    {'state': 'done'})

        self.write(cr, uid, ids, {'state': 'done'}, context=context)
        for obj in self.browse(cr, uid, ids, context):
            for line in obj.order_line:
                if line.purchase_need:
                    wf_service = netsvc.LocalService("workflow")
                    wf_service.trg_validate(uid, 'purchase.need.line',
                                line.purchase_need.id, 'purchase_close', cr)

        return True

    def wkf_approve_order(self, cr, uid, ids, context=None):
        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=context):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                    {'state': 'approved'})
        self.write(cr, uid, ids,
                   {'state': 'approved',
                    'date_approve': fields.date.context_today(self, cr, uid,
                                                          context=context)})
        product = False
        for order in self.browse(cr, uid, ids):
            if order.invoice_method != 'invoice':
                for order_line in order.order_line:
                    if order_line.product_id and \
                     order_line.product_id.product_tmpl_id.type in ('product'):
                        product = True
        if product == False:
            self.write(cr, uid, ids, {'invoice_method': 'invoice'},
                       context=context)
        return True

    #TODO: implement messages system
    def wkf_confirm_order(self, cr, uid, ids, context=None):
        if context is None:
            context = {'lang': self.pool.get('res.users').browse(cr, uid,
                                             [uid], context)[0].context_lang}
        todo = []
        for po in self.browse(cr, uid, ids, context=context):
            if not po.order_line:
                raise osv.except_osv(_('Error !'),
                 _('You cannot confirm a purchase order without any lines.'))
            for line in po.order_line:
                if line.state == 'draft':
                    todo.append(line.id)
            message = _("Purchase order '%s' is confirmed.") % (po.name,)
            self.log(cr, uid, po.id, message)
#        current_name = self.name_get(cr, uid, ids)[0][1]
        self.pool.get('purchase.order.line').action_confirm(cr, uid, todo,
                                                            context)

        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=context):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'confirmed'})
        for id_ in ids:
            self.write(cr, uid, [id_], {'state': 'confirmed',
                                        'validator': uid})
        return True

    def wkf_cancel_order(self, cr, uid, ids, context=None):
        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=None):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'cancel'})
        self.write(cr, uid, ids, {'state': 'cancel'})
        return True

    def action_cancel_draft(self, cr, uid, ids, *args):
        if not len(ids):
            return False
        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=None):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'draft'})
        self.write(cr, uid, ids, {'state': 'draft', 'shipped': 0})
        wf_service = netsvc.LocalService("workflow")
        for p_id in ids:
            # Deleting the existing instance of workflow for PO
            wf_service.trg_delete(uid, 'purchase.order', p_id, cr)
            wf_service.trg_create(uid, 'purchase.order', p_id, cr)
        for (id_, name) in self.name_get(cr, uid, ids):
            message = _("Purchase order '%s' has been set in draft state.") % name
            self.log(cr, uid, id_, message)
        return True

    def action_cancel(self, cr, uid, ids, context=None):
        wf_service = netsvc.LocalService("workflow")
        for purchase in self.browse(cr, uid, ids, context=context):
            for pick in purchase.picking_ids:
                if pick.state not in ('draft', 'cancel'):
                    raise osv.except_osv(
                        _('Unable to cancel this purchase order!'),
                        _('You must first cancel all receptions related to this purchase order.'))
            for pick in purchase.picking_ids:
                wf_service.trg_validate(uid, 'stock.picking', pick.id,
                                        'button_cancel', cr)
            for inv in purchase.invoice_ids:
                if inv and inv.state not in ('cancel', 'draft'):
                    raise osv.except_osv(
                        _('Unable to cancel this purchase order!'),
                        _('You must first cancel all invoices related to this purchase order.'))
                if inv:
                    wf_service.trg_validate(uid, 'account.invoice', inv.id,
                                            'invoice_cancel', cr)
        self.write(cr, uid, ids, {'state': 'cancel'})

        purchase_order_line_obj = self.pool.get('purchase.order.line')
        for purchase in self.browse(cr, uid, ids, context=None):
            purchase_order_line_obj.write(cr, uid,
                                          [l.id for l in  purchase.order_line],
                                          {'state': 'cancel'})

        for (id_, name) in self.name_get(cr, uid, ids):
            wf_service.trg_validate(uid, 'purchase.order', id,
                                    'purchase_cancel', cr)
            message = _("Purchase order '%s' is cancelled.") % name
            self.log(cr, uid, id_, message)
        return True

    def action_invoice_create(self, cr, uid, ids, context=None):
        """Generates invoice for given ids of purchase orders and links that
        invoice ID to purchase order.
        :param ids: list of ids of purchase orders.
        :return: ID of created invoice.
        :rtype: int
        """
        if context is None:
            context = {'lang': self.pool.get('res.users').browse(cr, uid,
                                             [uid], context)[0].context_lang}
        for order in self.browse(cr, uid, ids, context):
            if not order.partner_id.property_account_payable:
                raise osv.except_osv(_('Error !'),
                    _('Supplier has no account payable defined.'))

        res = False

        journal_obj = self.pool.get('account.journal')
        inv_obj = self.pool.get('account.invoice')
        inv_line_obj = self.pool.get('account.invoice.line')
        fiscal_obj = self.pool.get('account.fiscal.position')
        property_obj = self.pool.get('ir.property')

        for order in self.browse(cr, uid, ids, context=context):
            pay_acc_id = order.partner_id.property_account_payable.id
            journal_ids = journal_obj.search(cr, uid,
                                 [('type', '=', 'purchase'),
                                  ('company_id', '=', order.company_id.id)],
                                             limit=1)
            if not journal_ids:
                raise osv.except_osv(_('Error !'),
                    _('There is no purchase journal defined for this company: "%s" (id:%d)') % (order.company_id.name, order.company_id.id))
# generate invoice line correspond to PO line and link that to
#created invoice (inv_id) and PO line
            inv_lines = []
            for po_line in order.order_line:
                if po_line.product_id.type != 'product':
                    if po_line.product_id:
                        acc_id = po_line.product_id.product_tmpl_id.property_account_expense.id
                        if not acc_id:
                            acc_id = po_line.product_id.categ_id.property_account_expense_categ.id
                        if not acc_id:
                            raise osv.except_osv(_('Error !'), _('There is no expense account defined for this product: "%s" (id:%d)') % (po_line.product_id.name, po_line.product_id.id,))
                    else:
                        acc_id = property_obj.get(cr, uid,
                                          'property_account_expense_categ',
                                          'product.category').id
                    fpos = order.fiscal_position or False
                    acc_id = fiscal_obj.map_account(cr, uid, fpos, acc_id)

                    inv_line_data = self._prepare_inv_line(cr, uid, acc_id,
                                                   po_line, context=context)
                    inv_line_id = inv_line_obj.create(cr, uid, inv_line_data,
                                                      context=context)
                    inv_lines.append(inv_line_id)

                    po_line.write({'invoiced': True,
                                   'invoice_lines': [(4, inv_line_id)]},
                                  context=context)

            # get invoice data and create invoice
            inv_data = {
                'name': order.partner_ref or order.name,
                'reference': order.partner_ref or order.name,
                'account_id': pay_acc_id,
                'type': 'in_invoice',
                'partner_id': order.partner_id.id,
                'currency_id': order.pricelist_id.currency_id.id,
                'address_invoice_id': order.partner_address_id.id,
                'address_contact_id': order.partner_address_id.id,
                'journal_id': len(journal_ids) and journal_ids[0] or False,
                'invoice_line': [(6, 0, inv_lines)],
                'origin': order.name,
                'fiscal_position': order.fiscal_position.id or \
                                order.partner_id.property_account_position.id,
                'payment_term': order.partner_id.property_payment_term and \
                            order.partner_id.property_payment_term.id or False,
                'company_id': order.company_id.id,
#                'payment_instrument': False,
            }
            inv_id = inv_obj.create(cr, uid, inv_data, context=context)

            # compute the invoice
            inv_obj.button_compute(cr, uid, [inv_id], context=context,
                                   set_total=True)

            # Link this new invoice to related purchase order
            order.write({'invoice_ids': [(4, inv_id)]}, context=context)
            res = inv_id
        return res

    def unlink(self, cr, uid, ids, context=None):
        """Delete the lines linked with current order"""
        purchase_order_line_model = self.pool.get('purchase.order.line')
        for obj in self.browse(cr, uid, ids, context):
            unlink_ids = []
            if obj['state'] in ['draft', 'cancel']:
                for line in obj.order_line:
                    unlink_ids.append(line.id)
                purchase_order_line_model.unlink(cr, uid, unlink_ids, context)
            else:
                raise osv.except_osv(_('Invalid action !'),
                 _('Only delete the purchase order in draft or cancel state'))
        return osv.osv.unlink(self, cr, uid, ids, context)

    def _amount_all(self, cr, uid, ids, field_name, arg, context=None):
        res = {}
        cur_obj = self.pool.get('res.currency')
        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = {
                'amount_untaxed': 0.0,
                'amount_tax': 0.0,
                'amount_total': 0.0,
            }
            val = val1 = 0.0
            cur = order.pricelist_id.currency_id
            for line in order.order_line:
                val1 += line.price_subtotal
                for c in self.pool.get('account.tax').compute_all(cr, uid,
                                              line.taxes_id, line.price_unit,
                                              line.product_qty,
                                              order.partner_address_id.id,
                                              line.product_id.id,
                                              order.partner_id)['taxes']:
                    val += c.get('amount', 0.0)
            res[order.id]['amount_tax'] = cur_obj.round(cr, uid, cur, val)
            res[order.id]['amount_untaxed'] = cur_obj.round(cr, uid, cur, val1)
            res[order.id]['amount_total'] = res[order.id]['amount_untaxed'] + \
                                                    res[order.id]['amount_tax']
        return res

    def _get_order(self, cr, uid, ids, context=None):
        result = {}
        for line in self.pool.get('purchase.order.line').browse(cr, uid, ids,
                                                            context=context):
            result[line.order_id.id] = True
        return result.keys()

    def _get_order_tax(self, cr, uid, ids, context=None):
        result = {}
        purchase_line = self.pool.get('purchase.order.line')
        line_ids = purchase_line.search(cr, uid, [('taxes_id', 'in', ids)])
        for line in purchase_line.browse(cr, uid, line_ids, context):
            if line.state == 'draft':
                result[line.order_id.id] = True
        return result.keys()

    def _invoiced(self, cursor, user, ids, name, arg, context=None):
        res = {}
        state = False
        for purchase in self.browse(cursor, user, ids, context=context):
            for invoice in purchase.invoice_ids:
                if invoice.state == 'paid':
                    state = True
        for purchase in self.browse(cursor, user, ids, context=context):
            invoiced = False
            if purchase.invoiced_rate == 100.00 and state == True:
                invoiced = True
            res[purchase.id] = invoiced
        return res

    def _shipped(self, cursor, user, ids, name, arg, context=None):
        res = {}
        state = False
        for purchase in self.browse(cursor, user, ids, context=context):
            for invoice in purchase.picking_ids:
                if invoice.state == 'done':
                    state = True
        for purchase in self.browse(cursor, user, ids, context=context):
            shipped = False
            if state == True:
                shipped = True
            res[purchase.id] = shipped
        return res

    def _get_default_user(self, cr, uid, context=None):
        """Gives current user id
       :param context: if portal in context is false return false anyway
        """
        if context and context.get('portal', False):
            return False
        return uid

    def _get_default_location(self, cr, uid, context=None):

        location_object = self.pool.get("stock.location")
        location = location_object.search(cr, uid,
                                          [('usage', '=', 'supplier')])[0]
        return location

    def _associated_procurement(self, cr, uid, ids, field_name, args,
                                                                context=None):
        res = dict.fromkeys(ids, False)
        procurement_object = self.pool.get("procurement.order")
        procurement_ids = procurement_object.search(cr, uid,
                                                [('purchase_id', 'in', ids)])
        for pro in procurement_object.browse(cr, uid, procurement_ids,
                                             context=context):
            res[pro.purchase_id.id] = True
        return res

    def _get_currency_id(self, cr, uid, ids, name, arg, context=None):
        res = {}
        for purchase in self.browse(cr, uid, ids, context=context):
            if purchase.pricelist_id:
                res[purchase.id] = purchase.pricelist_id.currency_id.id
        return res
    #
    #redefine field state to modify translate [Request for Quotation for Offer]

    def _check_detail_lines(self, cr, uid, ids):
        order_obj = self.browse(cr, uid, ids)
        for order in order_obj:
            if not order.order_line:
                return False
            else:
                return True

    STATE_SELECTION = [
        ('draft', 'Offer'),
        ('wait', 'Waiting'),
        ('confirmed', 'Waiting Approval'),
        ('approved', 'Confirmed'),
        ('except_picking', 'Shipping Exception'),
        ('except_invoice', 'Invoice Exception'),
        ('done', 'Done'),
        ('pending', 'Pending'),
        ('approved_request', 'Approved'),
        ('refuse', 'Refused'),
        ('cancel', 'Cancelled')
    ]

    _columns = {
        'state':
            fields.selection(STATE_SELECTION, 'State', readonly=True,
                             help="The state of the purchase order or the quotation request. A quotation is a purchase order in a 'Draft' state. Then the order has to be confirmed by the user, the state switch to 'Confirmed'. Then the supplier must confirm the order to change the state to 'Approved'. When the purchase order is paid and received, the state becomes 'Done'. If a cancel action occurs in the invoice or in the reception of goods, the state becomes in exception.", select=True),
        'expired_date':
            fields.function(_get_expired_date, type='boolean',
                            string='Expired', method=True),
        'partner_ref':
            fields.char('Supplier Reference', size=64,
                        help="Supply reference delivered by the supplier."),
        'partner_id':
            fields.many2one('res.partner', 'Supplier',
                            domain=[('supplier', '=', True)], required=True,
                            states={'confirmed': [('readonly', True)],
                                    'approved': [('readonly', True)],
                                    'done': [('readonly', True)]},
                            change_default=True),
        'location_id':
            fields.many2one('stock.location', 'Destination',
                            domain=[('usage', '<>', 'view'),
                                    ('usage', '=', 'supplier')]),
        'invoice_method':
            fields.selection([('manual', 'Based on Purchase Order lines'),
                              ('order', 'Based on generated draft invoice'),
                              ('picking', 'Based on receptions')],
                             'Invoicing Control', required=True,
            help="Based on Purchase Order lines: place individual lines in 'Invoice Control > Based on P.O. lines' from where you can selectively create an invoice.\n" \
                "Based on generated invoice: create a draft invoice you can validate later.\n" \
                "Based on receptions: let you create an invoice when receptions are validated."
        ),
        'invoiced':
            fields.function(_invoiced, string='Invoiced & Paid',
                            type='boolean',
                            help="It indicates that an invoice has been paid"),
        'amount_untaxed':
            fields.function(_amount_all,
                            digits_compute=dp.get_precision('Purchase Price'),
                            string='Untaxed Amount',
                            store={
                                'purchase.order': (lambda self, cr, uid, ids,
                                               c={}: ids, ['order_line'], 10),
                                'purchase.order.line': (_get_order,
                                                        ['taxes_id',
                                                         'price_unit',
                                                         'product_qty',
                                                         'product_id'], 10),
                                'account.tax': (_get_order_tax,
                                                ['amount', 'type'], 10),
                            }, multi="sums", help="The amount without tax"),
        'amount_tax':
            fields.function(_amount_all,
                            digits_compute=dp.get_precision('Purchase Price'),
                            string='Taxes',
                            store={
                                'purchase.order': (lambda self, cr, uid, ids,
                                               c={}: ids, ['order_line'], 10),
                                'purchase.order.line': (_get_order,
                                                        ['taxes_id',
                                                         'price_unit',
                                                         'product_qty',
                                                         'product_id'], 10),
                                'account.tax': (_get_order_tax,
                                                ['amount', 'type'], 10),
                            }, multi="sums", help="The tax amount"),
        'amount_total':
            fields.function(_amount_all,
                            digits_compute=dp.get_precision('Purchase Price'),
                            string='Total',
                            store={
                                'purchase.order': (lambda self, cr, uid, ids,
                                               c={}: ids, ['order_line'], 10),
                                'purchase.order.line': (_get_order,
                                                        ['taxes_id',
                                                         'price_unit',
                                                         'product_qty',
                                                         'product_id'], 10),
                                'account.tax': (_get_order_tax,
                                                ['amount', 'type'], 10),
                            }, multi="sums", help="The total amount"),
        'warehouse_id':
            fields.many2one('stock.warehouse', 'Warehouse',
                            states={'confirmed': [('readonly', True)],
                                    'approved': [('readonly', True)],
                                    'done': [('readonly', True)]}),
        'validator':
            fields.many2one('res.users', 'Validated by',
                            states={'confirmed': [('readonly', True)],
                                    'approved': [('readonly', True)],
                                    'done': [('readonly', True)],
                                    'approved_request': [('readonly', True)]}),
        'date_approve':
            fields.date('Date Approved', select=True,
                        states={'confirmed': [('readonly', True)],
                                'approved': [('readonly', True)],
                                'done': [('readonly', True)],
                                'approved_request': [('readonly', True)]},
                        help="Date on which purchase order has been approved"),
        'invoice_ids':
            fields.many2many('account.invoice', 'purchase_invoice_rel',
                             'purchase_id', 'invoice_id', 'Invoices',
                             states={'draft': [('invisible', True)],
                                     'pending': [('invisible', True)],
                                     'approved_request': [('readonly', True)]},
                             help="Invoices generated for a purchase order"),
        'picking_ids':
            fields.one2many('stock.picking', 'purchase_id', 'Picking List',
                            readonly=True, help="This is the list of picking list that have been generated for this purchase"),
        'flag':
            fields.boolean('Invoiced', readonly=True),
        'associated_procurement':
            fields.function(_associated_procurement,
                            string='Associated to Procurement',
                            type='boolean'),
        'currency_id':
            fields.related('pricelist_id', 'currency_id', type='many2one',
                           relation='res.currency', string='Currency',
                           readonly=True),
        'shipped':
            fields.function(_shipped, string='Received', type='boolean',
                            help="It indicates that a picking has been done"),
#        'currency_id': fields.function(_get_currency_id, string='Currency'),

    }

    _defaults = {
        'name': False,
        'validator': _get_default_user,
        'date_approve': fields.date.context_today,
        'location_id': _get_default_location,
    }

    _constraints = [
        (_check_detail_lines,
                    "Error! You can't create a purchase offer without "
                        "detail lines.",
                    ['order_line']),
    ]

    def __init__(self, pool, cr):
        cols = ['expired_date', 'warehouse_id', 'date_order', 'partner_id',
                'partner_ref', 'partner_address_id', 'pricelist_id', 'origin',
                'dest_address_id', 'invoice_method', 'minimum_planned_date',
                'fiscal_position', 'location_id', 'notes', 'order_line',
                'name', 'company_id']
        for column in cols:
            if column != 'partner_ref':
                self._columns[column].states.update(
                                            {'approved': [('readonly', True)]})

            self._columns[column].states.update(
                                    {'wait': [('readonly', True)],
                                     'confirmed': [('readonly', True)],
                                     'except_picking': [('readonly', True)],
                                     'except_invoice': [('readonly', True)],
                                     'done': [('readonly', True)],
                                     'approved_request': [('readonly', True)],
                                     'pending': [('readonly', True)],
                                     'cancel': [('readonly', True)]})

            if column == 'notes':
                self._columns[column].states.update(
                                    {'cancel': [('readonly', False)],
                                     'pending': [('readonly', False)],
                                     'approved_request': [('readonly', False)],
                                     'approved': [('readonly', False)],
                                     'refuse': [('readonly', False)]})
        super(purchase_order, self).__init__(pool, cr)

purchase_order()


class purchase_order_line(osv.osv):

    _inherit = 'purchase.order.line'

    def onchange_product_uom(self, cr, uid, ids, pricelist_id, product_id, qty,
                             uom_id, partner_id, taxes_ids, date_order=False,
                             fiscal_position_id=False, date_planned=False,
                             name=False, price_unit=False, notes=False,
                             product_change=False, context=None):
        """
        onchange handler of product_uom.
        """
        if not uom_id:
            return {'value': {'price_unit': price_unit or 0.0,
                              'taxes_id': taxes_ids, 'name': name or '',
                              'notes': notes or'',
                              'product_uom': uom_id or False}}
        return self.onchange_product_id(cr, uid, ids, pricelist_id, product_id,
                                        qty, uom_id, partner_id, taxes_ids,
                                        date_order=date_order,
                                        fiscal_position_id=fiscal_position_id,
                                        date_planned=date_planned,
                                        _change=product_change,
                                        context=context)

    def onchange_product_id(self, cr, uid, ids, pricelist_id, product_id, qty,
                            uom_id, partner_id, taxes_ids, date_order=False,
                            fiscal_position_id=False, date_planned=False,
                            name=False, price_unit=False, notes=False,
                            product_change=False, context=None):
        """
        onchange handler of product_id.
        """
        purchase_need_id = 0
        if context:
            purchase_need_id = context.get('purchase_need', False)
        purchase_need = self.pool.get('purchase.need.line').browse(cr, uid,
                                                   purchase_need_id, context)
        if context is None:
            context = {}

        res = {'value': {'price_unit': price_unit or 0.0, 'name': name or '',
                         'notes': notes or '', 'product_uom': uom_id or False}}
        if not product_id:
            return res

        product_product = self.pool.get('product.product')
        product_uom = self.pool.get('product.uom')
        res_partner = self.pool.get('res.partner')
        product_supplierinfo = self.pool.get('product.supplierinfo')
        product_pricelist = self.pool.get('product.pricelist')
        account_fiscal_position = self.pool.get('account.fiscal.position')
        account_tax = self.pool.get('account.tax')

        # - check for the presence of partner_id and pricelist_id
        if not pricelist_id:
            raise osv.except_osv(_('No Pricelist !'), _('You have to select a pricelist or a supplier in the purchase form !\nPlease set one before choosing a product.'))
        if not partner_id:
            raise osv.except_osv(_('No Partner!'), _('You have to select a partner in the purchase form !\nPlease set one partner before choosing a product.'))

        # - determine name and notes based on product in partner lang.
        lang = res_partner.browse(cr, uid, partner_id).lang
        context_partner = {'lang': lang, 'partner_id': partner_id}
        product = product_product.browse(cr, uid, product_id,
                                         context=context_partner)
        res['value'].update({'name': product.name,
                             'notes': notes or product.description_purchase})

        # - set a domain on product_uom
        res['domain'] = {'product_uom': [('category_id', '=',
                                          product.uom_id.category_id.id)]}

        # - check that uom and product uom belong to the same category
        product_uom_po_id = product.uom_po_id.id
        if not uom_id:
            uom_id = product_uom_po_id

        if product.uom_id.category_id.id != product_uom.browse(cr, uid, uom_id,
                                                       context).category_id.id:
            res['warning'] = {'title': _('Warning'), 'message': _('Selected UOM does not belong to the same category as the product UOM')}
            uom_id = product_uom_po_id

        # - determine product_qty and date_planned based on seller info
        if not date_order:
            date_order = fields.date.context_today(cr, uid, context)

        if purchase_need and purchase_need.id != 0:
            date_planned = purchase_need.date_need_end
            price = purchase_need.price_unit
            uom_id = purchase_need.product_uom.id
            qty = purchase_need.product_qty
        else:
            price = product_pricelist.price_get(cr, uid, [pricelist_id],
                    product.id, qty or 1.0, partner_id,
                    {'uom': uom_id, 'date': date_order})[pricelist_id]
            qty = qty or 1.0
            supplierinfo = False
            supplierinfo_ids = product_supplierinfo.search(cr, uid,
                                           [('name', '=', partner_id),
                                            ('product_id', '=', product.id)])
            if supplierinfo_ids:
                supplierinfo = product_supplierinfo.browse(cr, uid,
                                               supplierinfo_ids[0], context)
                if supplierinfo.product_uom.id != uom_id:
                    res['warning'] = {'title': _('Warning'), 'message': _('The selected supplier only sells this product by %s') % supplierinfo.product_uom.name }
                min_qty = product_uom._compute_qty(cr, uid,
                                       supplierinfo.product_uom.id,
                                       supplierinfo.min_qty, to_uom_id=uom_id)
# If the supplier quantity is greater than entered from user, set minimal.
                if qty < min_qty:
                    res['warning'] = {'title': _('Warning'), 'message': _('The selected supplier has a minimal quantity set to %s %s, you should not purchase less.') % (supplierinfo.min_qty, supplierinfo.product_uom.name)}
                    qty = min_qty
        res['value'].update({'product_uom': uom_id})
#        dt = self._get_date_planned(cr, uid, supplierinfo, date_order,
#context).strftime(DEFAULT_SERVER_DATETIME_FORMAT)

        res['value'].update({'date_planned': date_planned or date_order,
                             'product_qty': qty})

        # - determine price_unit and taxes_id
        taxes = account_tax.browse(cr, uid,
                               map(lambda x: x.id, product.supplier_taxes_id))
        fpos = fiscal_position_id and account_fiscal_position.browse(cr, uid,
                                         fiscal_position_id, context) or False

        #modified the tax
        taxes_temp_ids = account_fiscal_position.map_tax(cr, uid, fpos, taxes)

        if product_change:
            taxes_ids = taxes_temp_ids
        else:
            for tax_id in taxes_temp_ids:
                for t_id in taxes_ids:
                    if tax_id not in t_id[2]:
                        taxes_ids[0][2].append(tax_id)

        res['value'].update({'price_unit': price, 'taxes_id': taxes_ids})

        return res

    def onchange_rate(self, cr, uid, ids, currency_id, quantity, pricelist_id,
                      price_unit, product_id, partner_id, current_date,
                      context=None):

        res = {}

        if not product_id:
            return res

        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)

        currency = None
        product_pricelist = self.pool.get('product.pricelist')

        product_product = self.pool.get('product.product')
        product = product_product.browse(cr, uid, product_id, context)
        product_uom_po_id = product.uom_po_id.id
        uom_id = product_uom_po_id

        price_list_obj = product_pricelist.browse(cr, uid, [pricelist_id],
                                                  context)[0]
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        if currency_id:
            currency = self.pool.get('res.currency').browse(cr, uid,
                                                        currency_id, context)
        else:
            currency = self.pool.get('res.company').browse(cr, uid,
                                                           user.company_id.id,
                                                           context).currency_id

        if price_list_obj.currency_id.id != currency.id:
            res['price_unit'] = price_unit * currency.rate
        else:
            res['price_unit'] = product_pricelist.price_get(cr, uid,
                                        [pricelist_id], product_id,
                                        quantity or 1.0, partner_id,
                                        {'uom': uom_id,
                                         'date': current_date})[pricelist_id]
        res['amount'] = res['price_unit'] * quantity

        return {'value': res}

    def create(self, cr, uid, vals, context=None):
        """Modifies the state of the need to step, if this is linked with
        this line"""
#        need_puchase_model = self.pool.get('purchase.need.line')
        if 'purchase_need' in vals and vals['purchase_need']:
            wf_service = netsvc.LocalService("workflow")
            wf_service.trg_validate(uid, 'purchase.need.line',
                                    vals.get('purchase_need'),
                                    'purchase_step', cr)

        return super(purchase_order_line, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context=None):
        """Modifies the state of the need to step if this is linked to
        the line, unlinked the old need and modifies the state to pending"""
        if 'purchase_need' in vals:
            wf_service = netsvc.LocalService("workflow")
            wf_service.trg_validate(uid, 'purchase.need.line',
                                vals.get('purchase_need'), 'purchase_step', cr)

            for obj in self.browse(cr, uid, ids, context):
                if obj.purchase_need:
                    wf_service = netsvc.LocalService("workflow")
                    wf_service.trg_validate(uid, 'purchase.need.line',
                                            obj.purchase_need.id,
                                            'purchase_step_pending', cr)

        return super(purchase_order_line, self).write(cr, uid, ids, vals,
                                                      context)

    def action_approved(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'approved'}, context=context)
        return True

    def unlink(self, cr, uid, ids, context=None):
        """Modifies the state of the need to pending, if this is linked to the line, and
        delete the current line"""
        unlink_ids = []
        need_puchase_model = self.pool.get('purchase.need.line')
        for obj in self.browse(cr, uid, ids, context):
            if obj.purchase_need:
                wf_service = netsvc.LocalService("workflow")
                wf_service.trg_validate(uid, 'purchase.need.line', obj.purchase_need.id, 'purchase_step_pending', cr)

        return osv.osv.unlink(self, cr, uid, ids, context)

    def change_purchase_need(self, cr, uid, ids, purchase_need, context=None):
        """Modifies the line data with the data of the need
        :param purchase_need: if purchase_need is false return empty dictionary anyway
        """
        res = {}
        purchase_need = self.pool.get('purchase.need.line').browse(cr, uid, purchase_need, context)

        if purchase_need and purchase_need.id !=0:
            res['name'] = purchase_need.name
            res['price_unit'] = purchase_need.price_unit
            res['product_id'] = purchase_need.product_id.id
            res['product_uom'] = purchase_need.product_uom.id
            res['date_planned'] = purchase_need.date_need_end
            res['product_qty'] = purchase_need.product_qty
            res['company_id'] = purchase_need.company_id.id
            res['account_analytic_id'] = purchase_need.account_analytic_id.id
        else:
            res['name'] = ""
            res['price_unit'] = 0.0
            res['product_id'] = ""
            res['product_uom'] = ""
            res['date_planned'] = ""
            res['product_qty'] = ""
            res['company_id'] = ""
            res['account_analytic_id'] = ""

        return { 'value': res }

    def _check_price_unit(self, cr, uid, ids, context=None):
        """
        This function verifies that the price unit of the purchase order line
        be less than 999999999999.99
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of purchase order lines IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if isinstance(ids, (int, long)):
            ids = [ids]
        # For each purchase order line object
        for order_obj in self.browse(cr, uid, ids, context):
            if order_obj.price_unit < 999999999999.99:
                return True
            else:
                return False

    def _check_price_unit_cero(self, cr, uid, ids, context=None):
        """
        This function verifies that the price unit of the purchase order line
        be bigger than zero
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of purchase order lines IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if isinstance(ids, (int, long)):
            ids = [ids]
        # For each purchase order line object
        for order_obj in self.browse(cr, uid, ids, context):
            if order_obj.price_unit <= 0 and order_obj.state != 'draft':
                return False
            else:
                return True

    def _check_quantity(self, cr, uid, ids, context=None):
        order_obj = self.browse(cr, uid, ids[0], context)
        if order_obj.product_qty < 9999999999999:
            return True
        else:
            return False

    def _check_quantity_cero(self, cr, uid, ids, context=None):
        order_obj = self.browse(cr, uid, ids[0], context)
        if order_obj.product_qty > 0:
            return True
        else:
            return False

    STATE_SELECTION = [
        ('draft', 'Offer'),
        ('wait', 'Waiting'),
        ('confirmed', 'Waiting Approval'),
        ('approved', 'Confirmed'),
        ('except_picking', 'Shipping Exception'),
        ('except_invoice', 'Invoice Exception'),
        ('done', 'Done'),
        ('pending', 'Pending'),
        ('approved_request', 'Approved'),
        ('refuse', 'Refused'),
        ('cancel', 'Cancelled')
    ]

    _columns = {
        'purchase_need': fields.many2one('purchase.need.line', 'Purchase Need', ),
        'order_id': fields.many2one('purchase.order', 'Order Reference', select=True, required=True, ),
        'state': fields.selection(STATE_SELECTION, 'State', readonly=True, help="The state of the purchase order or the quotation request. A quotation is a purchase order in a 'Draft' state. Then the order has to be confirmed by the user, the state switch to 'Confirmed'. Then the supplier must confirm the order to change the state to 'Approved'. When the purchase order is paid and received, the state becomes 'Done'. If a cancel action occurs in the invoice or in the reception of goods, the state becomes in exception.", select=True),
        'account_analytic_id':fields.many2one('account.analytic.account', 'Analytic Account',),
        'price_unit': fields.float('Unit Price', digits_compute= dp.get_precision('Purchase Price')),
        'company_id': fields.related('order_id','company_id',type='many2one',relation='res.company',string='Company', store=True),

    }
    _defaults = {
         'product_uom' : None,
         'company_id': lambda self,cr,uid,c: self.pool.get('res.company')._company_default_get(cr, uid, 'purchase.order', context=c),
    }
    _constraints = [
        (_check_price_unit,
        "Error! The price of the product in the line can not be a big number.",
        ['price_unit']),
        (_check_price_unit_cero,
         "Error! The price of the product in the line can not be zero or negative.",
         ['price_unit']),
        (_check_quantity,
         "Error! The quantity of product in the line can not be a big number.",
         ['product_qty']),
        (_check_quantity_cero,
         "Error! The quantity of product in the line can not be zero or negative.",
         ['product_qty']),
    ]


purchase_order_line()

class procurement_order(osv.osv):
    _inherit = 'procurement.order'

    def make_po(self, cr, uid, ids, context=None):
        """ Make purchase order from procurement
        @return: New created Purchase Orders procurement wise
        """
        res = {}
        if context is None:
            context = {}
        company = self.pool.get('res.users').browse(cr, uid, uid, context=context).company_id
        partner_obj = self.pool.get('res.partner')
        uom_obj = self.pool.get('product.uom')
        pricelist_obj = self.pool.get('product.pricelist')
        prod_obj = self.pool.get('product.product')
        acc_pos_obj = self.pool.get('account.fiscal.position')
        seq_obj = self.pool.get('ir.sequence')
        warehouse_obj = self.pool.get('stock.warehouse')
        for procurement in self.browse(cr, uid, ids, context=context):
            res_id = procurement.move_id.id
            partner = procurement.product_id.seller_id # Taken Main Supplier of Product of Procurement.
            seller_qty = procurement.product_id.seller_qty
            partner_id = partner.id
            address_id = partner_obj.address_get(cr, uid, [partner_id], ['delivery'])['delivery']
            pricelist_id = partner.property_product_pricelist_purchase.id
            warehouse_id = warehouse_obj.search(cr, uid, [('company_id', '=', procurement.company_id.id or company.id)], context=context)
            uom_id = procurement.product_id.uom_po_id.id

            qty = uom_obj._compute_qty(cr, uid, procurement.product_uom.id, procurement.product_qty, uom_id)
            if seller_qty:
                qty = max(qty,seller_qty)

            price = pricelist_obj.price_get(cr, uid, [pricelist_id], procurement.product_id.id, qty, partner_id, {'uom': uom_id})[pricelist_id]

            schedule_date = self._get_purchase_schedule_date(cr, uid, procurement, company, context=context)
            purchase_date = self._get_purchase_order_date(cr, uid, procurement, company, schedule_date, context=context)

            #Passing partner_id to context for purchase order line integrity of Line name
            context.update({'lang': partner.lang, 'partner_id': partner_id})

            product = prod_obj.browse(cr, uid, procurement.product_id.id, context=context)
            taxes_ids = procurement.product_id.product_tmpl_id.supplier_taxes_id
            taxes = acc_pos_obj.map_tax(cr, uid, partner.property_account_position, taxes_ids)

            line_vals = {
                'name': product.partner_ref,
                'product_qty': qty,
                'product_id': procurement.product_id.id,
                'product_uom': uom_id,
                'price_unit': price or 0.0,
                'date_planned': schedule_date.strftime(DEFAULT_SERVER_DATETIME_FORMAT),
                'move_dest_id': res_id,
                'notes': product.description_purchase,
                'taxes_id': [(6,0,taxes)],
            }
            name = seq_obj.get(cr, uid, 'purchase.order') or _('PO: %s') % procurement.name
            po_vals = {
                'name': name,
                'origin': procurement.origin,
                'partner_id': partner_id,
                'partner_address_id': address_id,
                'location_id': procurement.location_id.id,
                'warehouse_id': warehouse_id and warehouse_id[0] or False,
                'pricelist_id': pricelist_id,
                'date_order': purchase_date.strftime(DEFAULT_SERVER_DATETIME_FORMAT),
                'company_id': procurement.company_id.id,
                'fiscal_position': partner.property_account_position and partner.property_account_position.id or False,
                # added by df_purchase
                'flag': True,
            }
            res[procurement.id] = self.create_procurement_purchase_order(cr, uid, procurement, po_vals, line_vals, context=context)
            self.write(cr, uid, [procurement.id], {'state': 'running', 'purchase_id': res[procurement.id]})
        return res

procurement_order()
