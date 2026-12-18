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
from datetime import datetime
import time
from tools.translate import _
import decimal_precision as dp
import netsvc
import tools

class df_production_stock(osv.osv):
	"""
    Production Orders / Manufacturing Orders
    """
	_name = 'mrp.production'
	_inherit = 'mrp.production'
	
	def _check_move_type(self, cr, uid, ids, context=None):
		""" Check that the Manufacturing Moves Types are defined. """
		move_ids = self.pool.get('df.production.move.type').search(cr, uid, [], limit=1, context=context)
		return True if len(move_ids)>0 else False
		
	def product_id_change(self, cr, uid, ids, product_id, context=None):
		""" Finds UoM of changed product.
		@param product_id: Id of changed product.
		@return: Dictionary of values.
		"""
		if not product_id:
			return {'value': {
				'product_uom': False,
				'bom_id': False,
				'routing_id': False,
				'location_src_id': False,
				'location_dest_id': False
            }}
		bom_obj = self.pool.get('mrp.bom')
		product = self.pool.get('product.product').browse(cr, uid, product_id, context=context)
		bom_id = bom_obj._bom_find(cr, uid, product.id, product.uom_id and product.uom_id.id, [])
		routing_id = False
		if bom_id:
			bom_point = bom_obj.browse(cr, uid, bom_id, context=context)
			routing_id = bom_point.routing_id.id or False
		result = {
			'product_uom': product.uom_id and product.uom_id.id or False,
			'bom_id': bom_id,
			'routing_id': routing_id,
			'location_src_id': product.location_id.id,
		}
		return {'value': result}
        	
	_columns = {
		'move_lines': fields.many2many('df.production.move', 'df_production_move_ids', 'production_id', 'move_id', 'Products to Consume', domain=[('state','not in', ('done', 'cancel'))], states={'done':[('readonly',True)]}),
		'move_lines2': fields.many2many('df.production.move', 'df_production_move_ids', 'production_id', 'move_id', 'Consumed Products', domain=[('state','in', ('done', 'cancel'))]),
		'move_created_ids': fields.one2many('df.production.move', 'production_id', 'Products to Produce', domain=[('state','not in', ('done', 'cancel'))], states={'done':[('readonly',True)]}),
		'move_created_ids2': fields.one2many('df.production.move', 'production_id', 'Produced Products', domain=[('state','in', ('done', 'cancel','assigned')),('production_id','!=', False)]),
        'picking_id': fields.many2many('stock.picking', 'df_production_pickings', 'production_id', 'picking_id', 'Picking list', readonly=True, ondelete="restrict",
            help="This is the Internal Picking List that brings the finished product to the production plan"),
		'location_src_id': fields.many2one('stock.location', 'Raw Materials Location', required=False,
            readonly=True, states={'draft':[('readonly',False)]}, help="Location where the system will look for components."),
        'location_dest_id': fields.many2one('stock.location', 'Finished Products Location', required=False,
            readonly=True, states={'draft':[('readonly',False)]}, help="Location where the system will stock the finished products.")
	}
	_constraints = [
		(_check_move_type, 'Manufacturing Moves Types must be defined.', ['product_id'])
	]
	
	def _get_move_type_from_stock(self, cr, uid, pick_type, context = None):		
		""" Get df.production.move.type ID. If not found result then fire exception
		@param pick_type: Picking type, in or out
		@return: df.production.move.type move_in or move_out ID
		"""
		move_type_obj = self.pool.get('df.production.move.type')
		move_type_ids = move_type_obj.search(cr, uid, [], limit=1, context=context)
		if not move_type_ids:
			raise osv.except_osv(_('Error!'), _('Move type ID is required.'))
		if pick_type not in ['in', 'out']:
			raise osv.except_osv(_('Error!'), _('Picking type must be in or out.'))					 
		return move_type_obj.browse(cr, uid, move_type_ids[0], context=context).move_in if pick_type=='in' else move_type_obj.browse(cr, uid, move_type_ids[0], context=context).move_out
						
	def _make_production_internal_shipment(self, cr, uid, production, pick_type, context=None):
		""" Create Production Order internal picking.
		@param production: mrp.production object
		@param pick_type: Picking type, in or out
		@return: Picking ID
		"""
		ir_sequence = self.pool.get('ir.sequence')
		stock_picking = self.pool.get('stock.picking')
		routing_loc = None
		address_id = False        
		# Take routing address as a Shipment Address.
		# If usage of routing location is a internal, make outgoing shipment otherwise internal shipment
		if production.bom_id.routing_id and production.bom_id.routing_id.location_id:
			routing_loc = production.bom_id.routing_id.location_id
			if routing_loc.usage <> 'internal':
				pick_type = 'out'
			address_id = routing_loc.address_id and routing_loc.address_id.id or False

		# Take next Sequence number of shipment base on type
		pick_name = ir_sequence.get(cr, uid, 'stock.picking.' + pick_type)
		# Take move_type ID from df.production.move.type
		move_type = self._get_move_type_from_stock(cr, uid, pick_type, context = context)		
		if pick_type == 'in':
			location_id = move_type.location_id.id
			location_dest_id = production.product_id.store_location_id.id
		else:
			location_id = production.product_id.store_warehouse_id.lot_stock_id.id
			location_dest_id = move_type.location_id.id
		# Saving the picking
		picking_id = stock_picking.create(cr, uid, {
			'name': pick_name,
			'origin': (production.origin or '').split(':')[0] + ':' + production.name,
			'type': pick_type,
			'move_type': 'one',
			'state': 'auto',
			'address_id': address_id,
			'auto_picking': self._get_auto_picking(cr, uid, production),
			'company_id': production.company_id.id,
			'move_type_id': move_type.id,
            'warehouse_id': production.product_id.store_warehouse_id.id,
            'location_id': location_id,
            'location_dest_id': location_dest_id,
		})
		production.write({'picking_id': [(4,picking_id)]}, context=context)
		return picking_id
	
	def _make_production_internal_shipment_line(self, cr, uid, production_line, shipment_id, parent_move_id, context=None):
		stock_move = self.pool.get('stock.move')
		production = production_line.production_id
		date_planned = production.date_planned
		# Internal shipment is created for Stockable and Consumer Products
		if production_line.product_id.type not in ('product', 'consu'):
		    return False
		move_name = _('PROD: %s') % production.name
		source_location_id = production.product_id.store_warehouse_id.lot_stock_id.id
		destination_location_id = self._get_move_type_from_stock(cr, uid, "in").location_id.id
		return stock_move.create(cr, uid, {
                'name': move_name,
                'picking_id': shipment_id,
                'product_id': production_line.product_id.id,
                'product_qty': production_line.product_qty,
                'product_uom': production_line.product_uom.id,
                'product_uos_qty': production_line.product_uos and production_line.product_uos_qty or False,
                'product_uos': production_line.product_uos and production_line.product_uos.id or False,
                'date': date_planned,
                'move_dest_id': parent_move_id,
                'location_id': source_location_id,
                'location_dest_id': destination_location_id,
                'state': 'waiting',
                'company_id': production.company_id.id,
        })

	def _make_production_line_procurement(self, cr, uid, production_line, shipment_move_id, context=None):
		wf_service = netsvc.LocalService("workflow")
		procurement_order = self.pool.get('procurement.order')
		production = production_line.production_id
		location_id = production.product_id.store_warehouse_id.lot_stock_id.id
		date_planned = production.date_planned
		procurement_name = (production.origin or '').split(':')[0] + ':' + production.name
		procurement_id = procurement_order.create(cr, uid, {
					'name': procurement_name,
					'origin': procurement_name,
					'date_planned': date_planned,
					'product_id': production_line.product_id.id,
					'product_qty': production_line.product_qty,
					'product_uom': production_line.product_uom.id,
					'product_uos_qty': production_line.product_uos and production_line.product_qty or False,
					'product_uos': production_line.product_uos and production_line.product_uos.id or False,
					'location_id': location_id,
					'procure_method': production_line.product_id.procure_method,
					'move_id': shipment_move_id,
					'company_id': production.company_id.id,
				})
#		wf_service.trg_validate(uid, procurement_order._name, procurement_id, 'button_confirm', cr)
		return procurement_id
	
	def _create_pickings(self, cr, uid, production, produce_product, produced_qty, context=None):
		""" Create picking action for stock move final product.
		@param order: mrp.production object
		@param produce_product: stock.move object of move final product
		@param produced_qty: Produced qty
		@return: Pickings list
		"""
		if produced_qty>0:
			shipment_id = self._make_production_internal_shipment(cr, uid, production, 'in', context=context)
			produce_move_id = self._make_production_produce_line(cr, uid, production, shipment_id, context=context)
	
	def test_production_done(self, cr, uid, ids):
		""" Tests whether production is done or not.
		@return: True or False
		"""
		for production in self.browse(cr, uid, ids):
			if production.move_lines:
				return False
			if production.move_created_ids:
				for prod_to_move in production.move_created_ids:
					if prod_to_move.product_id.id == production.product_id.id:
						continue
					return False
		return True
	
	def action_produce(self, cr, uid, production_id, production_qty, production_mode, context=None):
		""" To produce final product based on production mode (consume/consume&produce).
		If Production mode is consume, all stock move lines of raw materials will be done/consumed.
		If Production mode is consume & produce, all stock move lines of raw materials will be done/consumed
		and stock move lines of final product will be send to stock.picking workflow.
		@param production_id: the ID of mrp.production object
		@param production_qty: specify qty to produce
		@param production_mode: specify production mode (consume/consume&produce).
		@return: True
		"""
		stock_mov_obj = self.pool.get('df.production.move')
		production = self.browse(cr, uid, production_id, context=context)
		
		produced_qty = 0
		for produced_product in production.move_created_ids2:
			if (produced_product.scrapped) or (produced_product.product_id.id <> production.product_id.id):
				continue
			produced_qty += produced_product.product_qty
		
		if production_mode in ['consume','consume_produce']:
			consumed_data = {}
			
			# Calculate already consumed qtys
			for consumed in production.move_lines2:
				if consumed.scrapped:
					continue
				if not consumed_data.get(consumed.product_id.id, False):
					consumed_data[consumed.product_id.id] = 0
				consumed_data[consumed.product_id.id] += consumed.product_qty
			
			# Find product qty to be consumed and consume it
			for scheduled in production.product_lines:
				
				# total qty of consumed product we need after this consumption
				total_consume = ((production_qty + produced_qty) * scheduled.product_qty / production.product_qty)
				
				# qty available for consume and produce
				qty_avail = scheduled.product_qty - consumed_data.get(scheduled.product_id.id, 0.0)
				
				if qty_avail <= 0.0:
					# there will be nothing to consume for this raw material
					continue
				
				raw_product = [move for move in production.move_lines if move.product_id.id==scheduled.product_id.id]
				if raw_product:
					# qtys we have to consume
					qty = total_consume - consumed_data.get(scheduled.product_id.id, 0.0)
					
					if qty > qty_avail:
						# if qtys we have to consume is more than qtys available to consume
						prod_name = scheduled.product_id.name_get()[0][1]
						raise osv.except_osv(_('Warning!'), _('You are going to consume total %s quantities of "%s".\nBut you can only consume up to total %s quantities.') % (qty, prod_name, qty_avail))
					if qty <= 0.0:
						# we already have more qtys consumed than we need 
						continue
					
					raw_product[0].action_consume(qty, raw_product[0].location_id.id, context=context)
			
		if production_mode == 'consume_produce':
			produced_products = {}
			for produced_product in production.move_created_ids2:
				if produced_product.scrapped:
					continue
				if not produced_products.get(produced_product.product_id.id, False):
					produced_products[produced_product.product_id.id] = 0
				produced_products[produced_product.product_id.id] += produced_product.product_qty

			for produce_product in production.move_created_ids:
				produced_qty = produced_products.get(produce_product.product_id.id, 0)
				subproduct_factor = self._get_subproduct_factor(cr, uid, production.id, produce_product.id, context=context)
				rest_qty = (subproduct_factor * production.product_qty) - produced_qty

				if rest_qty < production_qty:
					prod_name = produce_product.product_id.name_get()[0][1]
					raise osv.except_osv(_('Warning!'), _('You are going to produce total %s quantities of "%s".\nBut you can only produce up to total %s quantities.') % (production_qty, prod_name, rest_qty))
				
				if rest_qty > 0 :
					stock_mov_obj.action_consume(cr, uid, [produce_product.id], (subproduct_factor * production_qty), context=context)
					self._create_pickings(cr, uid, production, produce_product, (subproduct_factor * production_qty), context=context)
		
		wf_service = netsvc.LocalService("workflow")
		wf_service.trg_validate(uid, 'mrp.production', production_id, 'button_produce_done', cr)
		return True
	
	def _check_picking_state(self, picking_ids):
		for picking in picking_ids:
			if picking.state in ('draft', 'cancel'):
				return False
		return True
	
	def action_cancel(self, cr, uid, ids, context=None):
		""" Cancels the production order and related stock moves.
		@return: True
		"""
		if context is None:
		    context = {}
		move_obj = self.pool.get('stock.move')
		for production in self.browse(cr, uid, ids, context=context):
		    if production.state == 'confirmed' and self._check_picking_state(production.picking_id):
		        raise osv.except_osv(
		            _('Could not cancel manufacturing order !'),
		            _('You must first cancel related internal picking attached to this manufacturing order.'))
		    if production.move_created_ids:
		        move_obj.action_cancel(cr, uid, [x.id for x in production.move_created_ids])
		    df_move_obj = self.pool.get('df.production.move')
		    for move in production.move_lines:
		    	df_move_obj.write(cr, uid, [move.id], {'state': 'cancel'})
		self.write(cr, uid, ids, {'state': 'cancel'})
		return True
	
	def force_production(self, cr, uid, ids, *args):
		""" Assigns products.
		@param *args: Arguments
		@return: True
		"""
		return False
	
	def _get_auto_picking(self, cr, uid, production):
		""" Define the auto_picking field that will be use stock.picking flow
		@param order: mrp.production object
		@return: True or False
		"""
		return False
	
	def _make_production_produce_line(self, cr, uid, production, shipment_id=None, context=None):

		source_location_id = production.product_id.store_warehouse_id.lot_stock_id.id
		destination_location_id = production.product_id.store_warehouse_id.lot_stock_id.id

		if shipment_id is not None:
			picking_obj = self.pool.get('stock.picking').browse(cr, uid, shipment_id)
			source_location_id = picking_obj.location_id.id
			destination_location_id = picking_obj.location_dest_id.id
			
			stock_move = self.pool.get('stock.move')
		else:
			stock_move = self.pool.get('df.production.move')

		move_name = _('PROD: %s') + production.name 
		data = {
		    'name': move_name,
		    'date': production.date_planned,
			'date_expected': production.date_planned,
		    'product_id': production.product_id.id,
		    'product_qty': production.product_qty,
		    'product_uom': production.product_uom.id,
		    'product_uos_qty': production.product_uos and production.product_uos_qty or False,
		    'product_uos': production.product_uos and production.product_uos.id or False,
		    'location_id': source_location_id,
		    'location_dest_id': destination_location_id,
		    'move_dest_id': production.move_prod_id.id,
		    'state': 'waiting',
		    'company_id': production.company_id.id,
		    'picking_id': shipment_id if not None else False
		}
		move_id = stock_move.create(cr, uid, data, context=context)
		if shipment_id is None:
			production.write({'move_created_ids': [(6, 0, [move_id])]}, context=context)
		return move_id
		
	def _make_production_consume_line(self, cr, uid, production_line, parent_move_id, context=None):
		stock_move = self.pool.get('df.production.move')
		production = production_line.production_id
	    # Internal shipment is created for Stockable and Consumer Products
		if production_line.product_id.type not in ('product', 'consu'):
			return False
		move_name = _('PROD: %s') % production.name
		destination_location_id = production.product_id.location_id.id
		source_location_id = self._get_move_type_from_stock(cr, uid, "out").location_id.id
		move_id = stock_move.create(cr, uid, {
			'name': move_name,
			'date': production.date_planned,
			'date_expected': production.date_planned,
			'product_id': production_line.product_id.id,
			'product_qty': production_line.product_qty,
			'product_uom': production_line.product_uom.id,
			'product_uos_qty': production_line.product_uos and production_line.product_uos_qty or False,
		    'product_uos': production.product_uos and production.product_uos.id or False,
			'location_id': source_location_id,
			'location_dest_id': destination_location_id,
			'move_dest_id': production.move_prod_id.id,
			'state': 'waiting',
			'company_id': production.company_id.id,
		})
		production.write({'move_lines': [(4, move_id)]}, context=context)
		return move_id
	
	def _pickings_by_warehouse(self, cr, uid, production, context=None):
		pickings = {}
		for line in production.product_lines:
			shipment_id = False
			for key in pickings.keys():
				if key == str(line.product_id.store_warehouse_id.id):
					shipment_id = pickings[key]
			if shipment_id == False:
				shipment_id = self._make_production_internal_shipment(cr, uid, production, 'out', context=context)
				pickings[str(line.product_id.store_warehouse_id.id)] = shipment_id
		return pickings

	def test_if_product(self, cr, uid, ids):
		"""
		@return: True or False
		"""
		res = True
		for production in self.browse(cr, uid, ids):
			if not production.product_lines:
				if not self.action_compute(cr, uid, [production.id]):
					produce_move_id = self._make_production_produce_line(cr, uid, production, context=None)
					res = False
		return res
	
	def action_confirm(self, cr, uid, ids, context=None):
		""" Confirms production order.
		@return: Newly generated Shipment Id.
		"""
		picking_ids = False
		lang = str(self.pool.get('res.users').browse(cr, uid, uid).context_get()['lang'])[:2]
		wf_service = netsvc.LocalService("workflow")
		uncompute_ids = filter(lambda x:x, [not x.product_lines and x.id or False for x in self.browse(cr, uid, ids, context=context)])
		self.action_compute(cr, uid, uncompute_ids, context=context)
		for production in self.browse(cr, uid, ids, context=context):
			produce_move_id = self._make_production_produce_line(cr, uid, production, context=context)
			if len(production.product_lines) > 0:
			    picking_ids = []            
			# Take routing location as a Source Location.
			source_location_id = production.location_src_id.id
			pickings = self._pickings_by_warehouse(cr, uid, production, context)
			for line in production.product_lines:
				warehouse_id = str(line.product_id.store_warehouse_id.id)
				shipment_id = pickings[warehouse_id]
				consume_move_id = self._make_production_consume_line(cr, uid, line, production.move_prod_id.id,\
				                 context=context)
				shipment_move_id = self._make_production_internal_shipment_line(cr, uid, line, shipment_id,\
								production.move_prod_id.id, context=context)
				self._make_production_line_procurement(cr, uid, line, shipment_move_id, context=context)
			production.write({'state':'confirmed'}, context=context)
			message = _("Manufacturing order '%s' is scheduled for the %s.") % (
			    production.name,
			    datetime.strptime(production.date_planned,'%Y-%m-%d %H:%M:%S').strftime('%m/%d/%Y'),
			)
			if lang == 'es':
				message = _("Orden '%s' planificada para el %s") % (
				    production.name,
				    datetime.strptime(production.date_planned,'%Y-%m-%d %H:%M:%S').strftime('%m/%d/%Y'),
				)
			self.log(cr, uid, production.id, message)
		return picking_ids
	
	def check_picking_state(self, cr, uid, ids):
		"""
		@return: True or False
		"""
		for production in self.browse(cr, uid, ids):
			for picking in production.picking_id:
				if picking.state != 'done':
					return False
		return True
		
df_production_stock()

class df_production_picking(osv.osv):
	_name = "stock.picking"
	_inherit = "stock.picking"
	
	def action_picking_signal(self, cr, uid, ids, context=None):
		wf_service = netsvc.LocalService("workflow")
		production_pool = self.pool.get('mrp.production')
		production_ids = production_pool.search(cr, uid, [])
		for production_obj in production_pool.browse(cr, uid, production_ids):
			for picking in production_obj.picking_id:
				if ids[0] == picking.id:
					wf_service.trg_validate(uid, 'mrp.production', production_obj.id, 'picking_done', cr)

df_production_picking()

class df_production_move(osv.osv):
	_name = "df.production.move"
	_description = "Production move"
	
	_columns = {
        'name': fields.char('Name', size=250, required=True, select=True),
        'date': fields.datetime('Date', required=True, select=True, help="Move date: scheduled date until move is done, then date of actual move processing", states={'done': [('readonly', True)]}),
        'date_expected': fields.datetime('Scheduled Date', states={'done': [('readonly', True)]},required=True, select=True, help="Scheduled date for the processing of this move"),
        'product_id': fields.many2one('product.product', 'Product', required=True, select=True, domain=[('type','<>','service')],states={'done': [('readonly', True)]}),
        'product_qty': fields.float('Quantity', digits_compute=dp.get_precision('Product UoM'), required=True,states={'done': [('readonly', True)]}),
        'product_uom': fields.many2one('product.uom', 'Unit of Measure', required=True,states={'done': [('readonly', True)]}),
        'location_id': fields.many2one('stock.location', 'Source Location', required=False, select=True,states={'done': [('readonly', True)]}, help="Sets a location if you produce at a fixed location. This can be a partner location if you subcontract the manufacturing operations."),
        'location_dest_id': fields.many2one('stock.location', 'Destination Location', required=False,states={'done': [('readonly', True)]}, select=True, help="Location where the system will stock the finished products."),
        'state': fields.selection([('draft', 'New'), ('waiting', 'Waiting Another Move'), ('confirmed', 'Waiting Availability'), ('assigned', 'Available'), ('done', 'Done'), ('cancel', 'Cancelled')], 'State', readonly=True, select=True,
              help='When the stock move is created it is in the \'Draft\' state.\n After that, it is set to \'Not Available\' state if the scheduler did not find the products.\n When products are reserved it is set to \'Available\'.\n When the picking is done the state is \'Done\'.\
              \nThe state is \'Waiting\' if the move is waiting for another one.'),
		'company_id': fields.many2one('res.company', 'Company', required=True, select=True),
        'production_id': fields.many2one('mrp.production', 'Production', select=True),
        'prodlot_id': fields.many2one('stock.production.lot', 'Production Lot', states={'done': [('readonly', True)]}, help="Production lot is used to put a serial number on the production", select=True),
        'scrapped': fields.related('location_dest_id','scrap_location',type='boolean',relation='stock.location',string='Scrapped', readonly=True),
        'picking_id': fields.many2one('stock.picking', 'Reference', select=True,states={'done': [('readonly', True)]}),
        'product_uos_qty': fields.float('Quantity (UOS)', digits_compute=dp.get_precision('Product UoM'), states={'done': [('readonly', True)]}),
        'move_dest_id': fields.many2one('stock.move', 'Destination Move', help="Optional: next stock move when chaining them", select=True),
        'product_uos': fields.many2one('product.uom', 'Product UOS', states={'done': [('readonly', True)]}),
	}
	
	def copy(self, cr, uid, id, default=None, context=None):
		default = default.copy()
		return super(df_production_move, self).copy(cr, uid, id, default, context=context)
	
	def action_consume(self, cr, uid, ids, quantity, location_id=False, context=None):
		""" Consumed product with specific quatity from specific source location
		@param cr: the database cursor
		@param uid: the user id
		@param ids: ids of stock move object to be consumed
		@param quantity : specify consume quantity
		@param location_id : specify source location
		@param context: context arguments
		@return: Consumed lines
		"""
		#quantity should in MOVE UOM
		if context is None:
		    context = {}
		if quantity <= 0:
		    raise osv.except_osv(_('Warning!'), _('Please provide Proper Quantity !'))
		res = []
		for move in self.browse(cr, uid, ids, context=context):
			move_qty = move.product_qty
			if move_qty <= 0:
			    raise osv.except_osv(_('Error!'), _('Can not consume a move with negative or zero quantity !'))
			quantity_rest = move.product_qty
			quantity_rest -= quantity
			uos_qty_rest = quantity_rest / move_qty * move.product_uos_qty
			if quantity_rest <= 0:
			    quantity_rest = 0
			    uos_qty_rest = 0
			    quantity = move.product_qty
			
			uos_qty = quantity / move_qty * move.product_uos_qty
			if quantity_rest > 0:
				default_val = {
				    'product_qty': quantity,
				    'product_uos_qty': uos_qty,
				    'state': move.state,
				    'location_id': location_id or move.location_id.id,
				}
				current_move = self.copy(cr, uid, move.id, default_val)
				res += [current_move]
				update_val = {}
				update_val['product_qty'] = quantity_rest
				update_val['product_uos_qty'] = uos_qty_rest
				self.write(cr, uid, [move.id], update_val)
			else:
				quantity_rest = quantity
				uos_qty_rest =  uos_qty
				res += [move.id]
				update_val = {
				        'product_qty' : quantity_rest,
				        'product_uos_qty' : uos_qty_rest,
				        'location_id': location_id or move.location_id.id,
				}
				self.write(cr, uid, [move.id], update_val)		
#			product_obj = self.pool.get('product.product')
#			for new_move in self.browse(cr, uid, res, context=context):
#			    for (id, name) in product_obj.name_get(cr, uid, [new_move.product_id.id]):
#			        message = _("Product  '%s' is consumed with '%s' quantity.") %(name, new_move.product_qty)
#			        self.log(cr, uid, new_move.id, message)
		self.action_done(cr, uid, res, context=context)		
		return res
	
	def action_done(self, cr, uid, ids, context=None):
		""" Makes the move done.
        @return:
        """
		for move in self.browse(cr, uid, ids, context=context):
			self.write(cr, uid, move.id, {'state': 'done', 'date': time.strftime('%Y-%m-%d %H:%M:%S')}, context=context)
		return True
	
df_production_move()

class df_production_move_type(osv.osv):
	"""Define the production move type."""
	_name = "df.production.move.type"
	_description = "Production move type"
	
	def _get_first_value(self, cr, uid, m_type, context=None):
		""" Get the In and Out move type.
		@param m_type: Id name of move type, the correct values are move_in or move_out.
		@return: Id of move type or False
		"""
		move_ids = self.search(cr, uid, [], limit=1, context=context)
		if len(move_ids) > 0:
			if str(m_type) == "move_in":
				return self.browse(cr, uid, move_ids[0], context=context).move_in.id
			if str(m_type) == "move_out":
				return self.browse(cr, uid, move_ids[0], context=context).move_out.id
		return False;
		
	def create(self, cr, uid, vals, context=None):
		""" Override the parent create function. """
		move_ids = self.search(cr, uid, [], limit=1, context=context)
		if len(move_ids) > 0:
			super(df_production_move_type, self).write(cr, uid, move_ids, vals, context=context)
			return move_ids[0]
		return super(df_production_move_type, self).create(cr, uid, vals, context=context)
	
	def do_move_type(self, cr, uid, ids, context=None):
		""" Function that will be invoke from the Moves Types wizard. """
		return {
			#This is not necessary because is the default behavior
			#'type': 'ir.actions.act_window_close'
		}
        		
	_columns = {
		'move_in': fields.many2one('df.stock.move.type', 'Move In', required=True),
		'move_out': fields.many2one('df.stock.move.type', 'Move Out', required=True)
	}
	_defaults = {
		'move_in': lambda self,cr,uid,context: self.pool.get('df.production.move.type')._get_first_value(cr, uid, "move_in", context=context),
		'move_out': lambda self,cr,uid,context: self.pool.get('df.production.move.type')._get_first_value(cr, uid, "move_out", context=context)
	}

df_production_move_type()  
