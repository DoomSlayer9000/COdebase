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

class mrp_workcenter(osv.osv):

	_inherit = 'mrp.workcenter'
	
	def check_times(self, cr, uid, ids, context=None):
		vals = self.read(cr, uid, ids[0], ['time_cycle', 'time_start', 'time_stop'])
		if vals['time_cycle'] < 0.00 or vals['time_start'] < 0.00 or vals['time_stop'] < 0.00:
			return False
		return True

	def check_costs(self, cr, uid, ids, context=None):
		vals = self.read(cr, uid, ids[0], ['costs_hour', 'costs_cycle'])
		if vals['costs_hour'] < 0.00 or vals['costs_cycle'] < 0.00:
			return False
		return True

	_defaults = {
		'costs_hour': 0.0,
		'costs_cycle': 0.0,
	 }
	
	_constraints = [
		(check_times, 
		  _('Error! The time cycle, time start and time stop must be positive'),
		   ['time_cycle', 'time_start', 'time_stop']),
		(check_costs,
		  _('Error! The Cost per hour and cost per cycle must be positive'),
		   ['costs_hour', 'costs_cycle']),
		]

mrp_workcenter()

class mrp_property_group(osv.osv):
    """
    Group of mrp properties.
    """
    _inherit = 'mrp.property.group'
    
    _sql_constraints = [
		('name_uniq', 'unique(name)', 'There is a group with this name!'),
	]
    
mrp_property_group()

class mrp_property(osv.osv):
    """
    Properties of mrp.
    """
    _inherit = 'mrp.property'
    
    _sql_constraints = [
		('name_uniq', 'unique(name, group_id)', 'There is a property with this name in this group!'),
	]

mrp_property()

class df_production_bom(osv.osv):
	"""Defines bills of material for a product."""
	_name = 'mrp.bom'
	_inherit = 'mrp.bom'
	
	def __init__(self, pool, cr):
		super(df_production_bom,self).__init__(pool, cr)
		self._change_manufacturing_menu(cr)
	
	def _change_manufacturing_menu(self, cr):
		#Change Manufacturing Menu
		cr.execute('delete from ir_ui_menu where name=%s', ("Bill of Material Components",))
		cr.execute('delete from ir_ui_menu where name=%s', ("Working Time",))
		cr.execute('delete from ir_ui_menu where name=%s', ("Resource Leaves",))		
		cr.execute('update ir_act_window set view_mode=%s where view_mode=%s', ("tree,form,calendar,gantt,graph","tree,form,calendar,graph,gantt"))
		cr.execute('delete from only ir_ui_menu_group_rel g using ir_ui_menu m where m.name=%s and g.menu_id=m.id', ("Planning",))
		cr.execute('delete from only ir_ui_menu_group_rel g using ir_ui_menu m where m.name=%s and g.menu_id=m.id', ("Master Bill of Materials",))
		cr.execute('delete from only ir_ui_menu_group_rel g using ir_ui_menu m where m.name=%s and g.menu_id=m.id', ("Routings",))		
		cr.execute('delete from only ir_ui_menu_group_rel g using ir_ui_menu m where m.name=%s and g.menu_id=m.id', ("Properties",))

		cr.execute('select id from ir_ui_menu where name=%s', ("Master Bill of Materials",))
		id = cr.fetchone()
	
		#Change sequence order of Master bill of materials menu items
		cr.execute('update ir_ui_menu set sequence=1 where (name=%s) and (parent_id=%s)', ("Property Groups",id))
		cr.execute('update ir_ui_menu set sequence=2 where (name=%s) and (parent_id=%s)',("Properties",id))
		cr.execute('update ir_ui_menu set sequence=3 where (name=%s) and (parent_id=%s)',("Routings",id))
		#Change parent menu of Bill of Materials menu item
		#cr.execute('update ir_ui_menu set parent_id=%s where name=%s',(id,"Bill of Materials"))
		#cr.execute('update ir_ui_menu set sequence=4 where (name=%s) and (parent_id=%s)',("Bill of Materials",id))
		#Change Actions of Bill of Materials left menu
		cr.execute('delete from ir_act_window where name=%s and res_model=%s', ("Bill of Materials Structure","mrp.bom"))
		cr.execute('delete from ir_values where name=%s and model=%s', ("Bill of Materials Structure","mrp.bom"))
		
	def _check_product(self, cr, uid, ids, context=None):
		""" Hide the _check_product parent constraint. """
		return True
	
	def _check_product_supply_method(self, cr, uid, ids, context=None):
		""" Check that supply method product is produce. """
		boms = self.browse(cr,uid,ids,context=context)
		for bom in boms:
			if bom.product_id.supply_method != 'produce':
				return False
		return True
	
	def _check_bom_exist(self, cr, uid, ids, context=None):
		""" Check that the BoM must have at least one BoM line product or BoM line category """
		boms = self.browse(cr,uid,ids,context=context)
		for bom in boms:
			if not bom.bom_lines and not bom.bom_lines_categ: 
				return False
		return True 
			
	def _rounding(self, f, r):
		import math
		if not r:
			return f
		return math.ceil(f / r) * r
			
	def _bom_explode(self, cr, uid, bom, factor, properties=[], addthis=False, level=0, routing_id=False, production=None):
		""" Finds Products and Work Centers for related BoM for manufacturing order.
		@param bom: BoM of particular product
		@param factor: Factor of product UoM
		@param properties: A List of properties Ids
		@param addthis: If BoM found then True else False
		@param level: Depth level to find BoM lines starts from 10
		@return: result: List of dictionaries containing product details
				result2: List of dictionaries containing Work Center details
		"""
		routing_obj = self.pool.get('mrp.routing')
		factor = factor / (bom.product_efficiency or 1.0)
		factor = self._rounding(factor, bom.product_rounding)
		if factor < bom.product_rounding:
			factor = bom.product_rounding
		result = []
		result2 = []
		phantom = False
		if bom.type == 'phantom' and not bom.bom_lines and not bom.bom_lines_categ:
			newbom = self._bom_find(cr, uid, bom.product_id.id, bom.product_uom.id, properties)
			if newbom:
				res = self._bom_explode(cr, uid, self.browse(cr, uid, [newbom])[0], factor*bom.product_qty, properties, addthis=True, level=level+10, production=production)
				result = result + res[0]
				result2 = result2 + res[1]
				phantom = True
			else:
				phantom = False
		if not phantom:
			if addthis and not bom.bom_lines and not bom.bom_lines_categ:
				result.append(
				{
					'name': bom.product_id.name,
					'product_id': bom.product_id.id,
					'product_qty': bom.product_qty, #* factor,
					'product_uom': bom.product_uom.id,
					'product_uos_qty': bom.product_uos and bom.product_uos_qty * factor or False,
					'product_uos': bom.product_uos and bom.product_uos.id or False,
				})
			routing = (routing_id and routing_obj.browse(cr, uid, routing_id)) or bom.routing_id or False
			if routing:
				for wc_use in routing.workcenter_lines:
					wc = wc_use.workcenter_id
					d, m = divmod(factor, wc_use.workcenter_id.capacity_per_cycle)
					mult = (d + (m and 1.0 or 0.0))
					cycle = mult * wc_use.cycle_nbr
					result2.append({
						'name': tools.ustr(wc_use.name) + ' - '  + tools.ustr(bom.product_id.name),
						'workcenter_id': wc.id,
						'sequence': level+(wc_use.sequence or 0),
						'cycle': cycle,
						'hour': float(wc_use.hour_nbr*mult + ((wc.time_start or 0.0)+(wc.time_stop or 0.0)+cycle*(wc.time_cycle or 0.0)) * (wc.time_efficiency or 1.0)),
					})			
			boms_lines_full = self._explode_optimized(cr, uid, bom, factor, production=production)
			for bom_filter in boms_lines_full:
				res = self._bom_explode(cr, uid, bom_filter, factor, properties, addthis=True, level=level+10, production=production)
				result = result + res[0]
				result2 = result2 + res[1]				
		return result, result2
		
	def _explode_optimized(self, cr, uid, bom, factor, production=None):
		""" Finds Products for related BoM for manufacturing order.
		@param bom: BoM of particular product
		@param factor: Factor of product UoM
		@param production: Production Order
		@return: BoMs: BoM list for the Production Order
		"""
		boms = []
		#By Product
		for bom_prod in bom.bom_lines:
			self._explode_by_product(cr, uid, boms, bom_prod, bom_prod.product_qty * factor, production = production)
		#By Category
		for bom_categ in bom.bom_lines_categ:	
			self._explode_by_category(cr, uid, boms, bom_categ, bom_categ.product_qty * factor, production = production)
		return boms
		
	def _explode_by_category(self, cr, uid, boms, bom, bom_full_qty, production):
		""" Finds Products for related BoM for manufacturing order by Category.
		@param boms: BoM list
		@param bom: BoM of particular product
		@param bom_full_qty: Full Qty of Production Order
		@param production: Production Order
		"""	
		prod_model = self.pool.get("product.product")
		prod_ids = prod_model.search(cr,uid,[('categ_id','=',bom.categ_id.id)])		
		if not len(prod_ids):
			return			
		prods = prod_model.browse(cr, uid, prod_ids)
		save_obj = self.pool.get("df.production.bom.categ2prod.line")
		for prod in prods:
			if bom.bom_id and bom.bom_id.product_id.id == prod.id:
				continue
			#Check repeated product in boms and update qty_available
			is_saved = False
			index = -1
			for i in range(len(boms)):
				if boms[i].product_id.id == prod.id:
					is_saved = True
					index = i
					break
			if is_saved:
				qty_available = boms[index].product_id.qty_available - boms[index].product_qty
				if qty_available * bom_full_qty > 0:
					#Without procurement Min Cant.
					if qty_available < bom_full_qty:
						boms[index].product_qty += qty_available
						bom_full_qty = bom_full_qty - qty_available
					else:
						boms[index].product_qty += bom_full_qty
						bom_full_qty = 0
					if boms[index].typeof == "df_production_bom_categ2prod_line":
						save_obj.write(cr, uid, [boms[index].id], {
																	'product_qty': boms[index].product_qty
																	})
			else:			
				if prod.qty_available * bom_full_qty > 0:
					#Without procurement Min Cant.
					if prod.qty_available < bom_full_qty:
						bom.product_qty = prod.qty_available
						bom_full_qty = bom_full_qty - bom.product_qty
					else:
						bom.product_qty = bom_full_qty
						bom_full_qty = 0				
					#Convert bom.category.line to bom.product.line
					bom2save = self._convert_categ_line2product_line(cr, uid, prod, bom, production)
					save_id = save_obj.create(cr, uid, bom2save)
					boms.append(save_obj.browse(cr, uid, save_id))	
		if len(prods) * bom_full_qty > 0:
			self._explode_by_category_substitute(cr, uid, boms, bom, bom_full_qty, production, products=prods)
				
	def _explode_by_category_substitute(self, cr, uid, boms, bom, bom_full_qty, production, products=None):
		""" Finds substitute Products for related BoM for manufacturing order by Category.
			Redefine this function for add new behavior.
		@param boms: BoM list
		@param bom: The last BoM of particular product
		@param bom_full_qty: Full Qty of Production Order
		@param production: Production Order
		@param products: Product list that have the same category of Bom product
		"""
		save_obj = self.pool.get("df.production.bom.categ2prod.line")
		for saved_bom in boms:
			if saved_bom.product_id.categ_id.id == bom.categ_id.id:
				new_qty = saved_bom.product_qty + bom_full_qty
				if saved_bom.typeof == "df_production_bom_categ2prod_line":
					save_obj.write(cr, uid, [saved_bom.id], {
																'product_qty': new_qty
															})
				saved_bom.product_qty = new_qty
				return				
		for prod in products:
			if prod.id == bom.bom_id.product_id.id:
				continue
			#Convert bom.category.line to bom.product.line
			bom.product_qty = bom_full_qty
			bom2save = self._convert_categ_line2product_line(cr, uid, prod, bom, production)
			save_id = save_obj.create(cr, uid, bom2save)
			boms.append(save_obj.browse(cr, uid, save_id))
			break		
	
	def _convert_categ_line2product_line(self, cr, uid, prod_categ, bom_categ, production):
		""" Convert df_production_bom_category_line to df_production_bom_product_line.
		@param prod_categ: Product
		@param bom_categ: df_production_bom_category_line object
		@param production: Production Order
		@return: df_production_bom_product_line object prototype
		"""
		return {
			'production_id': production.id,
			'categ_line_id': bom_categ.id,			
			'bom_id': bom_categ.bom_id.id,
			'product_id': prod_categ.id,
			'name': prod_categ.name,
			'product_qty': bom_categ.product_qty,
			'product_uom': bom_categ.product_uom.id,			
			'product_uos_qty': bom_categ.product_uos_qty,			
			'product_uos': bom_categ.product_uos,			
			'routing_id': bom_categ.routing_id,			
			'product_efficiency': bom_categ.product_efficiency,
			'product_rounding': bom_categ.product_rounding,
			'type': bom_categ.type,
			'date_start': bom_categ.date_start,
			'date_stop': bom_categ.date_stop
		}
		
	def _explode_by_product(self, cr, uid, boms, bom, bom_full_qty, production):
		""" Finds Products for related BoM for manufacturing order by Product.
		@param boms: BoM list
		@param bom: BoM of particular product
		@param bom_full_qty: Full Qty of Production Order
		@param production: Production Order
		"""
		is_saved = False
		index = -1
		for i in range(len(boms)):
			if boms[i].product_id.id == bom.product_id.id:
				is_saved = True
				index = i
				break
		if is_saved:
			qty_available = boms[index].product_id.qty_available - boms[index].product_qty
			#Without procurement Min Cant.
			if qty_available * bom_full_qty > 0:
				if qty_available < bom_full_qty:
					boms[index].product_qty += qty_available
					bom_full_qty = bom_full_qty - qty_available
				else:
					boms[index].product_qty += bom_full_qty
					bom_full_qty = 0	
		else:
			#Without procurement Min Cant.
			if bom.product_id.qty_available * bom_full_qty > 0:
				if bom.product_id.qty_available < bom_full_qty:
					bom.product_qty = bom.product_id.qty_available
					bom_full_qty = bom_full_qty - bom.product_qty
				else:
					bom.product_qty = bom_full_qty
					bom_full_qty = 0
				boms.append(bom)
		if bom_full_qty > 0:
			self._explode_by_product_substitute(cr, uid, boms, bom, bom_full_qty, production=production)
		
	def _explode_by_product_substitute(self, cr, uid, boms, bom, bom_full_qty, production):
		""" Finds substitute Product for related BoM for manufacturing order by Product.
			Redefine this function for add new behavior.
		@param boms: BoM list
		@param bom: The last BoM of particular product
		@param bom_full_qty: Full Qty of Production Order
		@param production: Production Order
		"""
		for i in range(len(boms)):
			if boms[i].product_id.id == bom.product_id.id:
				boms[i].product_qty += bom_full_qty
				return
		bom.product_qty = bom_full_qty
		bom_full_qty = 0
		boms.append(bom)
	
	def _compute_type(self, cr, uid, ids, field_name, arg, context=None):
		""" Sets particular method for the selected bom type.
		@param field_name: Name of the field
		@param arg: User defined argument
		@return:  Dictionary of values
		"""
		res = dict.fromkeys(ids, False)
		for line in self.browse(cr, uid, ids, context=context):
			if line.type == 'phantom' and not line.bom_id:
				res[line.id] = 'set'
				continue
			if line.bom_lines or line.bom_lines_categ or line.type == 'phantom':
				continue
			if line.product_id.supply_method == 'produce':
				if line.product_id.procure_method == 'make_to_stock':
					res[line.id] = 'stock'
				else:
					res[line.id] = 'order'
		return res
        	
	_columns = {
		'bom_lines': fields.one2many('df.production.bom.product.line', 'bom_id', 'BoM Lines'),
		'bom_lines_categ': fields.one2many('df.production.bom.category.line', 'bom_id', 'BoM Lines'),
		'method': fields.function(_compute_type, string='Method', type='selection', selection=[('',''),('stock','On Stock'),('order','On Order'),('set','Set / Pack')])
	}
	_constraints = [
		(_check_product, 'BoM line product should not be same as BoM product.', ['product_id']),
		(_check_product_supply_method, 'Supply method product should be produce.', ['product_id']),
		#(_check_bom_exist, 'BoM must have at least one BoM line product or BoM line category.', ['bom_lines', 'bom_lines_categ'])
	]
	typeof = "df_production_bom"
df_production_bom()
		
class df_production_bom_category_line(osv.osv):
	"""Defines bills of material line for category."""
	_name = 'df.production.bom.category.line'
	_description = 'Bill of Material'	
			
	def _check_bom_category(self, cr, uid, ids, context=None):
		""" Check that BoM line category isn't repeated."""
		prod_model = self.pool.get("product.product")
		def _check_bom_category_is_empty(prod_model, line):
			""" Check that BoM line category have any product associate. 
			@param line: BoM line
			@return: True or False
			"""
			prod_ids = prod_model.search(cr,uid,[('categ_id','=',line.categ_id.id)])
			return True if not len(prod_ids) else False
		all_prod = []
		boms = self.browse(cr, uid, ids, context=context)
		res = True
		for bom in boms:
			if _check_bom_category_is_empty(prod_model, bom):
				res = False
				break
			lines = bom.bom_id.bom_lines_categ
			for line in lines:
				if line.categ_id.id in all_prod:
					res = res and False
				all_prod.append(line.categ_id.id)
		return res
		
	def _check_bom_category_product(self, cr, uid, ids, context=None):
		""" Check that if any BoM line category have only one product associate, 
		it is not the same that BoM product.
		@return: True or False
		"""
		prod_obj = self.pool.get("product.product")
		boms = self.browse(cr, uid, ids, context=context)
		def _check_product_validate(prod_obj, bom):
			""" Check that BoM line category have only one product associate, 
			it is not the same that BoM product.
			@param prod_obj: Product model object
			@param bom: BoM line
			@return: True or False
			"""
			prod_ids = prod_obj.search(cr, uid, [('categ_id','=',bom.categ_id.id)])
			for prod in prod_obj.browse(cr, uid, prod_ids):
				if prod.id != bom.bom_id.product_id.id:
					return True
			return False
		for bom in boms:
			if _check_product_validate(prod_obj, bom):
				return True
		return False
		
	def onchange_categ_id_line(self, cr, uid, ids, categ_id, context=None):
		if categ_id:
			categ = self.pool.get('product.category').browse(cr, uid, categ_id, context=context)
			return {'value': {'name': categ.name}}
		return {}
		
	_columns = {
		'bom_id': fields.many2one('mrp.bom', 'Parent BoM', ondelete='cascade', select=True),
		'parent_line_id': fields.many2one('df.production.bom.category.line', 'Parent Line BoM', ondelete='cascade', select=True),
		'categ_id': fields.many2one('product.category','Category', required=True, help="Select category for the current product"),
		'name': fields.char('Name', size=64, required=True),
		'product_qty': fields.float('Category Qty', required=True, digits_compute=dp.get_precision('Category UoM')),
		'product_uom': fields.many2one('product.uom', 'Product UOM', required=True, help="UoM (Unit of Measure) is the unit of measurement for the inventory control"),
		'product_uos_qty': fields.float('Product UOS Qty'),
        'product_uos': fields.many2one('product.uom', 'Product UOS', help="Product UOS (Unit of Sale) is the unit of measurement for the invoicing and promotion of stock."),
		'routing_id': fields.many2one('mrp.routing', 'Routing', help="The list of operations (list of work centers) to produce the finished product. The routing is mainly used to compute work center costs during operations and to plan future loads on work centers based on production planning."),
		'product_efficiency': fields.float('Manufacturing Efficiency', required=True, help="A factor of 0.9 means a loss of 10% within the production process."),
		'product_rounding': fields.float('Product Rounding', help="Rounding applied on the product quantity."),
		'type': fields.selection([('normal','Normal BoM'),('phantom','Sets / Phantom')], 'BoM Type', required=True,
                                 help= "If a sub-product is used in several products, it can be useful to create its own BoM. "\
                                 "Though if you don't want separated production orders for this sub-product, select Set/Phantom as BoM type. "\
                                 "If a Phantom BoM is used for a root product, it will be sold and shipped as a set of components, instead of being produced."),	
		'date_start': fields.date('Valid From', help="Validity of this BoM or component. Keep empty if it's always valid."),
        'date_stop': fields.date('Valid Until', help="Validity of this BoM or component. Keep empty if it's always valid."),
		'bom_lines': fields.one2many('df.production.bom.category.line', 'parent_line_id', 'BoM Lines'),
		'bom_lines_categ': fields.one2many('df.production.bom.category.line', 'parent_line_id', 'BoM Lines')
	}
	_defaults = {
		'product_efficiency': lambda *a: 1.0,
		'product_qty': lambda *a: 1.0,
		'product_rounding': lambda *a: 0.0,
		'type': lambda *a: 'normal',
	}
	_sql_constraints = [
        ('bom_categ_qty_zero', 'CHECK (product_qty>0)', 'All category quantities must be greater than 0!'),
    ]
	_constraints = [
		(_check_bom_category, 'BoM line category repeated or not exist any product associate with this category.', ['categ_id']),
		(_check_bom_category_product, 'Any BoM line category have only one product associate and it is the same that BoM product.', ['categ_id'])
	]
	typeof = "df_production_bom_category_line"
df_production_bom_category_line()

class df_production_bom_product_line(osv.osv):
	"""Defines bills of material line for a product."""
	_name = 'df.production.bom.product.line'
	_description = 'Bill of Material'
	
	def _check_bom_product(self, cr, uid, ids, context=None):
		""" Check that BoM line product should not be same as BoM product or repeated. """
		all_prod = []
		boms = self.browse(cr, uid, ids, context=context)
		res = True
		for bom in boms:
			lines = bom.bom_id.bom_lines
			for line in lines:
				if line.product_id.id in all_prod or line.product_id.id == bom.bom_id.product_id.id:
					res = res and False
				all_prod.append(line.product_id.id)
		return res
		
	def onchange_product_id_line(self, cr, uid, ids, product_id, name, context=None):
		""" Changes UoM, name and by_type if product_id changes.
		@param name: Name of the field
		@param product_id: Changed product_id
		@return:  Dictionary of changed values
		"""
		if product_id:
			prod = self.pool.get('product.product').browse(cr, uid, product_id, context=context)
			return {'value': {'name': prod.name, 'product_uom': prod.uom_id.id}}
		return {}
		
	_columns = {
		'bom_id': fields.many2one('mrp.bom', 'Parent BoM', ondelete='cascade', select=True),
		'parent_line_id': fields.many2one('df.production.bom.product.line', 'Parent Line BoM', ondelete='cascade', select=True),
		'product_id': fields.many2one('product.product', 'Product', required=True),
		'name': fields.char('Name', size=64, required=True),
		'product_qty': fields.float('Product Qty', required=True, digits_compute=dp.get_precision('Product UoM')),
		'product_uom': fields.many2one('product.uom', 'Product UOM', required=True, help="UoM (Unit of Measure) is the unit of measurement for the inventory control"),
		'product_uos_qty': fields.float('Product UOS Qty'),
        'product_uos': fields.many2one('product.uom', 'Product UOS', help="Product UOS (Unit of Sale) is the unit of measurement for the invoicing and promotion of stock."),
		'routing_id': fields.many2one('mrp.routing', 'Routing', help="The list of operations (list of work centers) to produce the finished product. The routing is mainly used to compute work center costs during operations and to plan future loads on work centers based on production planning."),
		'product_efficiency': fields.float('Manufacturing Efficiency', required=True, help="A factor of 0.9 means a loss of 10% within the production process."),
		'product_rounding': fields.float('Product Rounding', help="Rounding applied on the product quantity."),
		'type': fields.selection([('normal','Normal BoM'),('phantom','Sets / Phantom')], 'BoM Type', required=True,
                                 help= "If a sub-product is used in several products, it can be useful to create its own BoM. "\
                                 "Though if you don't want separated production orders for this sub-product, select Set/Phantom as BoM type. "\
                                 "If a Phantom BoM is used for a root product, it will be sold and shipped as a set of components, instead of being produced."),
		'date_start': fields.date('Valid From', help="Validity of this BoM or component. Keep empty if it's always valid."),
        'date_stop': fields.date('Valid Until', help="Validity of this BoM or component. Keep empty if it's always valid."),
		'bom_lines': fields.one2many('df.production.bom.product.line', 'parent_line_id', 'BoM Lines'),
		'bom_lines_categ': fields.one2many('df.production.bom.product.line', 'parent_line_id', 'BoM Lines')
	}
	_defaults = {
		'product_efficiency': lambda *a: 1.0,
		'product_qty': lambda *a: 1.0,
		'product_rounding': lambda *a: 0.0,
		'type': lambda *a: 'normal',
	}
	_sql_constraints = [
        ('bom_product_qty_zero', 'CHECK (product_qty>0)', 'All product quantities must be greater than 0!'),
    ]
	_constraints = [
		(_check_bom_product, 'BoM line product should not be same as BoM product or repeated.', ['product_id'])
	]
	typeof = "df_production_bom_product_line"
df_production_bom_product_line()

class df_production_bom_categ2prod_line(osv.osv):
	_name = 'df.production.bom.categ2prod.line'
	_columns = {
		'production_id': fields.many2one('mrp.production', 'MRP Production'),
		'categ_line_id': fields.many2one('df.production.bom.category.line','Category', help="Select category for the current product"),
		'bom_id': fields.many2one('mrp.bom', 'Parent BoM', ondelete='cascade', select=True),
		'product_id': fields.many2one('product.product', 'Product'),
		'name': fields.char('Name', size=64),
		'product_qty': fields.float('Product Qty', digits_compute=dp.get_precision('Product UoM')),
		'product_uom': fields.many2one('product.uom', 'Product UOM', help="UoM (Unit of Measure) is the unit of measurement for the inventory control"),
		'product_uos_qty': fields.float('Product UOS Qty'),
        'product_uos': fields.many2one('product.uom', 'Product UOS', help="Product UOS (Unit of Sale) is the unit of measurement for the invoicing and promotion of stock."),
		'routing_id': fields.many2one('mrp.routing', 'Routing', help="The list of operations (list of work centers) to produce the finished product. The routing is mainly used to compute work center costs during operations and to plan future loads on work centers based on production planning."),
		'product_efficiency': fields.float('Manufacturing Efficiency', help="A factor of 0.9 means a loss of 10% within the production process."),
		'product_rounding': fields.float('Product Rounding', help="Rounding applied on the product quantity."),
		'type': fields.selection([('normal','Normal BoM'),('phantom','Sets / Phantom')], 'BoM Type',
                                 help= "If a sub-product is used in several products, it can be useful to create its own BoM. "\
                                 "Though if you don't want separated production orders for this sub-product, select Set/Phantom as BoM type. "\
                                 "If a Phantom BoM is used for a root product, it will be sold and shipped as a set of components, instead of being produced."),
		'date_start': fields.date('Valid From', help="Validity of this BoM or component. Keep empty if it's always valid."),
        'date_stop': fields.date('Valid Until', help="Validity of this BoM or component. Keep empty if it's always valid."),
		'bom_lines': fields.one2many('df.production.bom.product.line', 'bom_id', 'BoM Lines'),
		'bom_lines_categ': fields.one2many('df.production.bom.category.line', 'bom_id', 'BoM Lines')
	}
	_defaults = {
		'product_efficiency': lambda *a: 1.0,
		'product_qty': lambda *a: 1.0,
		'product_rounding': lambda *a: 0.0,
		'type': lambda *a: 'normal',
	}
	typeof = "df_production_bom_categ2prod_line"
df_production_bom_categ2prod_line()

class df_production_production(osv.osv):
	"""
    Production Orders / Manufacturing Orders
    """
	_name = 'mrp.production'
	_inherit = 'mrp.production'
	
	def action_ready(self, cr, uid, ids):
		""" Changes the production state to Ready and location id of stock move.
		@return: True
		"""		
		lang = str(self.pool.get('res.users').browse(cr, uid, uid).context_get()['lang'])[:2]
		move_obj = self.pool.get('stock.move')
		self.write(cr, uid, ids, {'state': 'ready'})		
		for (production_id,name) in self.name_get(cr, uid, ids):
			production = self.browse(cr, uid, production_id)
			if production.move_prod_id:
			    move_obj.write(cr, uid, [production.move_prod_id.id],
			            {'location_id': production.location_dest_id.id})
			message = _("Manufacturing order '%s' is ready to produce.") % ( name,)
			if lang == 'es':
				message = _("Orden '%s' lista para producir.") % ( name,)
			self.log(cr, uid, production_id, message)
		return True
	
	def action_confirm(self, cr, uid, ids, context=None):
		""" Confirms production order.
		@return: Newly generated Shipment Id.
		"""
		shipment_id = False
		lang = str(self.pool.get('res.users').browse(cr, uid, uid).context_get()['lang'])[:2]
		wf_service = netsvc.LocalService("workflow")
		uncompute_ids = filter(lambda x:x, [not x.product_lines and x.id or False for x in self.browse(cr, uid, ids, context=context)])
		self.action_compute(cr, uid, uncompute_ids, context=context)
		for production in self.browse(cr, uid, ids, context=context):
		    shipment_id = self._make_production_internal_shipment(cr, uid, production, context=context)
		    produce_move_id = self._make_production_produce_line(cr, uid, production, context=context)
		    
		    # Take routing location as a Source Location.
		    source_location_id = production.location_src_id.id
		    if production.bom_id.routing_id and production.bom_id.routing_id.location_id:
		        source_location_id = production.bom_id.routing_id.location_id.id
		
		    for line in production.product_lines:
		        consume_move_id = self._make_production_consume_line(cr, uid, line, produce_move_id, source_location_id=source_location_id, context=context)
		        shipment_move_id = self._make_production_internal_shipment_line(cr, uid, line, shipment_id, consume_move_id,\
		                         destination_location_id=source_location_id, context=context)
		        self._make_production_line_procurement(cr, uid, line, shipment_move_id, context=context)
		            
		    wf_service.trg_validate(uid, 'stock.picking', shipment_id, 'button_confirm', cr)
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
		return shipment_id
	
	def action_compute(self, cr, uid, ids, properties=[], context=None):
		""" Computes bills of material of a product.
		@param properties: List containing dictionaries of properties
		@return: No. of products
		"""
		results = []
		bom_obj = self.pool.get('mrp.bom')
		uom_obj = self.pool.get('product.uom')
		prod_line_obj = self.pool.get('mrp.production.product.line')
		workcenter_line_obj = self.pool.get('mrp.production.workcenter.line')
		for production in self.browse(cr, uid, ids):
			cr.execute('delete from mrp_production_product_line where production_id=%s', (production.id,))
			cr.execute('delete from mrp_production_workcenter_line where production_id=%s', (production.id,))
			bom_point = production.bom_id
			bom_id = production.bom_id.id
			if not bom_point:
				bom_id = bom_obj._bom_find(cr, uid, production.product_id.id, production.product_uom.id, properties)
				if bom_id:
					bom_point = bom_obj.browse(cr, uid, bom_id)
					routing_id = bom_point.routing_id.id or False
					self.write(cr, uid, [production.id], {'bom_id': bom_id, 'routing_id': routing_id})

			if not bom_id:
				raise osv.except_osv(_('Error'), _("Couldn't find a bill of material for this product."))
			factor = uom_obj._compute_qty(cr, uid, production.product_uom.id, production.product_qty, bom_point.product_uom.id)
			res = bom_obj._bom_explode(cr, uid, bom_point, factor / bom_point.product_qty, properties, routing_id=production.routing_id.id, production=production)
			results = res[0]
			results2 = res[1]
			#df_production_bom_categ2prod_line instance
			to_delete = self.pool.get('df.production.bom.categ2prod.line')
			for line in results:
				line['production_id'] = production.id
				if not self._check_product_line_exist(cr, uid, line, context=context):
					prod_line_obj.create(cr, uid, line)
				#Delete records of df_production_bom_categ2prod_line
				ids_to_delete = to_delete.search(cr, uid, [('production_id','=',production.id)])
				to_delete.unlink(cr, uid, ids_to_delete)					
			for line in results2:
				line['production_id'] = production.id
				if not self._check_workcenter_line_exist(cr, uid, line, context=context):
					workcenter_line_obj.create(cr, uid, line)
		return len(results)
	
	def _check_product_line_exist(self, cr, uid, line, context=None):
		""" Check that production product line exist.
		@param line: Product line
		@return: True or False
		"""
		prod_line_obj = self.pool.get('mrp.production.product.line') 
		ids_line = prod_line_obj.search(cr, uid, [('production_id','=',line['production_id']),('product_id','=',line['product_id'])], context=context)
		return len(ids_line)
	
	def _check_workcenter_line_exist(self, cr, uid, line, context=None):
		""" Check that production workcenter line exist.
		@param line: Workcenter line
		@return: True or False
		"""
		workcenter_line_obj = self.pool.get('mrp.production.workcenter.line')
		ids_line = workcenter_line_obj.search(cr, uid, [('production_id','=',line['production_id']),('workcenter_id','=',line['workcenter_id'])], context=context)
		return len(ids_line)

	_columns = {
		'product_qty': fields.float('Product Qty', digits_compute=dp.get_precision('Product UoM'), required=True, 
									help="Quantity to produce.",
									states={'draft':[('readonly',False)]}, readonly=True),
		'product_uom': fields.many2one('product.uom', 'Product UOM', required=True, 
									help="Unit of measure of the product.",
									states={'draft':[('readonly',False)]}, readonly=True),
	}	
df_production_production()

class df_production_routing(osv.osv):
	"""
    For specifying the routings of Work Centers.
    """
	_name = 'mrp.routing'
	_inherit = 'mrp.routing'
	
	def _check_usage(self, cr, uid, ids, context=None):
		""" Check that the Product Location type can't be view."""
		r_objs = self.browse(cr, uid, ids, context=context)
		for r_obj in r_objs:
			if r_obj.location_id.usage == 'view':
				return False
		return True
				
	_columns = {
		'location_id': fields.many2one('stock.location', 'Production Location', domain=[('usage','!=','view')],
				help="Keep empty if you produce at the location where the finished products are needed." \
					"Set a location if you produce at a fixed location. This can be a partner location " \
					"if you subcontract the manufacturing operations."
			)
	}		
	_constraints = [
        (_check_usage, 'Product Location type can not be view.', ['location_id']),
    ]
df_production_routing()

class mrp_routing_workcenter(osv.osv):
    """
    Defines working cycles and hours of a Work Center using routings.
    """
    _name = 'mrp.routing.workcenter'
    _inherit = 'mrp.routing.workcenter'
    _description = 'Work Center Usage'
    _columns = {
        'cycle_nbr': fields.integer('Number of Cycles', required=True,
            help="Number of iterations this work center has to do in the specified operation of the routing."),
    }
    _defaults = {
        'cycle_nbr': lambda *a: 1,
        'hour_nbr': lambda *a: 0.0,
    }
mrp_routing_workcenter()
