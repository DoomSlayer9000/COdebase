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
import tools

class df_production_bom_subst(osv.osv):
	"""Defines bills of material for a product."""
	_name = 'mrp.bom'
	_inherit = 'mrp.bom'
	
	def __add_substitute_category(self, cr, uid, boms, bom, bom_full_qty, production, products):
		""" Add substitutes category to BoM product line list 
		@param boms: BoM list.
		@param bom: The last BoM of particular product.
		@param bom_full_qty: Full Qty of Production Order.
		@param production: Production Order.
		@param products: Product list that have the same category of Bom product.
		@return: Qty of Production Order.
		"""
		uom_obj = self.pool.get('product.uom')
		prod_model = self.pool.get("product.product")
		save_obj = self.pool.get("df.production.bom.categ2prod.line")
		for bom_subst in bom.subst_lines:
			prod_ids = prod_model.search(cr,uid,[('categ_id','=',bom_subst.categ_id.id)])
			if not len(prod_ids):
				continue
			prods = prod_model.browse(cr, uid, prod_ids)
			is_saved = False
			index = -1
			for prod in prods:
				factor_qty = uom_obj._compute_qty(cr, uid, bom_subst.subst_id.product_uom.id, bom_full_qty, bom_subst.product_uom.id) 
				factor = factor_qty / bom_subst.product_qty
				factor = factor / (bom_subst.product_efficiency or 1.0)
				factor = self._rounding(factor, bom_subst.product_rounding)
				if factor < bom_subst.product_rounding:
					factor = bom_subst.product_rounding
				bom_full_qty = bom_subst.product_qty * factor
				if bom_full_qty > 0:
					if bom_subst.subst_id.bom_id and bom_subst.subst_id.bom_id.product_id.id == prod.id:
						continue					
					#Check repeated product in boms and update qty_available
					for i in range(len(boms)):
						if boms[i].product_id.id == prod.id:
							prod.qty_available -= boms[i].product_qty
							is_saved = True
							index = i
							break
					if prod.qty_available * bom_full_qty > 0:
						#Without procurement Min Cant.
						if prod.qty_available < bom_full_qty:
							bom_subst.product_qty = prod.qty_available
							bom_full_qty = bom_full_qty - bom_subst.product_qty
						else:
							bom_subst.product_qty = bom_full_qty
							bom_full_qty = 0
						if is_saved:							
							new_qty = bom_subst.product_qty + boms[index].product_qty							
							if boms[index].typeof == "df_production_bom_categ2prod_line":
								save_obj.write(cr, uid, [boms[index].id], {
																			'product_qty': new_qty
																		})
							boms[index].product_qty = new_qty
						else:
							#Convert bom.category.line to bom.product.line
							bom2save = self._convert_categ_line2product_line(cr, uid, prod, bom_subst, production)
							save_id = save_obj.create(cr, uid, bom2save)							
							boms.append(save_obj.browse(cr, uid, save_id))						
						if not bom_full_qty:
							break
		return bom_full_qty
					
	def _explode_by_category_substitute(self, cr, uid, boms, bom, bom_full_qty, production, products=None):
		""" Finds substitute Products for related BoM for manufacturing order by Category.
			Redefine this function for add new behavior.
		@param boms: BoM list.
		@param bom: The last BoM of particular product.
		@param bom_full_qty: Full Qty of Production Order.
		@param production: Production Order.
		@param products: Product list that have the same category of Bom product
		"""
		bom_full_qty = self.__add_substitute_category(cr, uid, boms, bom, bom_full_qty, production=production, products=products)
		if bom_full_qty > 0: 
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
			
	def __add_substitute_product(self, cr, uid, boms, bom, bom_full_qty, production):
		""" Add substitutes products to BoM product line list 
		@param boms: BoM list.
		@param bom: The last BoM of particular product.
		@param bom_full_qty: Full Qty of Production Order.
		@param production: Production Order.
		@return: Qty of Production Order.
		"""
		uom_obj = self.pool.get('product.uom')
		for bom_subst in bom.subst_lines:
			factor_qty = uom_obj._compute_qty(cr, uid, bom_subst.subst_id.product_uom.id, bom_full_qty, bom_subst.product_uom.id) 
			factor = factor_qty / bom_subst.product_qty
			factor = factor / (bom_subst.product_efficiency or 1.0)
			factor = self._rounding(factor, bom_subst.product_rounding)
			if factor < bom_subst.product_rounding:
				factor = bom_subst.product_rounding
			bom_full_qty = bom_subst.product_qty * factor
			is_saved = False
			index = -1
			if bom_full_qty > 0:
				for i in range(len(boms)):
					if boms[i].product_id.id == bom_subst.product_id.id:
						bom_subst.product_id.qty_available -= boms[i].product_qty
						is_saved = True
						index = i
						break		
			if bom_subst.product_id.qty_available * bom_full_qty > 0:
				if bom_subst.product_id.qty_available < bom_full_qty:
					bom_subst.product_qty = bom_subst.product_id.qty_available
					bom_full_qty = bom_full_qty - bom_subst.product_qty
					if is_saved:
						boms[index].product_qty += bom_subst.product_qty
					else:
						boms.append(bom_subst)
				else:
					bom_subst.product_qty = bom_full_qty
					bom_full_qty = 0
					if is_saved:
						boms[index].product_qty += bom_subst.product_qty
					else:
						boms.append(bom_subst)
					break
		return bom_full_qty
			
	def _explode_by_product_substitute(self, cr, uid, boms, bom, bom_full_qty, production):
		""" Finds substitute Product for related BoM for manufacturing order by Product.
		@param boms: BoM list.
		@param bom: The last BoM of particular product.
		@param bom_full_qty: Full Qty of Production Order.
		@param production: Production Order.
		"""
		bom_full_qty = self.__add_substitute_product(cr, uid, boms, bom, bom_full_qty, production=production)
		if bom_full_qty > 0:
			for i in range(len(boms)):
				if boms[i].product_id.id == bom.product_id.id:
					boms[i].product_qty += bom_full_qty
					return
			bom.product_qty = bom_full_qty
			bom_full_qty = 0
			boms.append(bom)
df_production_bom_subst()
		
class df_production_bom_category_line_subst(osv.osv):
	"""Defines bills of material line for category."""
	_name = 'df.production.bom.category.line'
	_inherit = 'df.production.bom.category.line'
	_description = 'Category Component'
	
	def _check_bom_category(self, cr, uid, ids, context=None):
		""" Hide the _check_bom_category parent constraint. """
		return True
	
	def _check_bom_category_subst(self, cr, uid, ids, context=None):
		""" Check that BoM line category or Substitute BoM line product isn't 
			repeated or not exist any product associate with this category. 
		"""
		prod_model = self.pool.get("product.product")
		def _check_bom_category_is_empty(prod_model, line):
			""" Check that BoM line category have any product associate. 
			@param line: BoM line
			@return: True or False
			"""
			prod_ids = prod_model.search(cr,uid,[('categ_id','=',line.categ_id.id)])			
			return True if not len(prod_ids) else False			
		boms = self.browse(cr, uid, ids, context=context)
		for bom in boms:
			if _check_bom_category_is_empty(prod_model, bom):
				return False
			if bom.subst_id:
				partial_prod_list = []
				for li in bom.subst_id.subst_lines:
					if li.categ_id.id in partial_prod_list or li.categ_id.id == bom.subst_id.categ_id.id:
						return False
					else:
						partial_prod_list.append(li.categ_id.id)
			else:
				partial_prod_list = []
				for li in bom.bom_id.bom_lines_categ:
					if li.categ_id.id in partial_prod_list:
						return False
					else:
						partial_prod_list.append(li.categ_id.id)
		return True
	
	def _check_bom_category_product(self, cr, uid, ids, context=None):
		""" Hide the _check_bom_category_produc parent constraint."""
		return True
	
	def _check_bom_category_product_subst(self, cr, uid, ids, context=None):
		""" Check that if any BoM line substitute category have only one product associate, 
		it is not the same that BoM product.
		@return: True or False
		"""
		prod_obj = self.pool.get("product.product")
		boms = self.browse(cr, uid, ids, context=context)
		def _check_product_validate(prod_obj, bom):
			""" Check that BoM line substitute category have only one product associate, 
			it is not the same that BoM product.
			@param prod_obj: Product model object
			@param bom: BoM line
			@return: True or False
			"""
			prod_ids = prod_obj.search(cr, uid, [('categ_id','=',bom.categ_id.id)])
			for prod in prod_obj.browse(cr, uid, prod_ids):
				if bom.subst_id:
					if prod.id != bom.subst_id.bom_id.product_id.id:
						return True
				else:
					if prod.id != bom.bom_id.product_id.id:
						return True
			return False
		for bom in boms:
			if _check_product_validate(prod_obj, bom):
				return True
		return False
		
	def _get_has_substitute_category(self, cr, uid, ids, field_name, arg, context=None):
		""" Return True if the category line has substitutes category 
		return: True/False
		"""
		res = {}
		res_objs = self.browse(cr, uid, ids, context=context)
		for res_obj in res_objs:			
			res[res_obj.id] = True if len(res_obj.subst_lines) else False
		return res
				
	_columns = {
		'subst_id': fields.many2one('df.production.bom.category.line', 'Parent Category', ondelete='cascade', select=True),
		'subst_lines':fields.one2many('df.production.bom.category.line', 'subst_id', 'Substitute Category Line'),
		'has_sutitute': fields.function(_get_has_substitute_category, type='boolean', method=True, store=False, string='Has Substitutes', readonly=True)
	}
	_constraints = [
		(_check_bom_category, 'BoM line category repeated or not exist any product associate with this category.', ['categ_id']),
		(_check_bom_category_subst, 'BoM line category or Substitute category BoM line product repeated or not exist any product associate with this category.', ['categ_id']),
		(_check_bom_category_product, 'Any BoM line category have only one product associate and it is the same that BoM product.', ['categ_id']),
		(_check_bom_category_product_subst, 'Any BoM line category or substitute category have only one product associate and it is the same that BoM product.', ['categ_id'])
	]
	typeof = "df_production_bom_category_line_subst"
df_production_bom_category_line_subst()

class df_production_bom_product_line_subst(osv.osv):
	"""Defines bills of material line for a product."""
	_name = 'df.production.bom.product.line'
	_inherit = 'df.production.bom.product.line'
	_description = 'Product Component'
	
	def _check_bom_product(self, cr, uid, ids, context=None):
		""" Hide the _check_bom_product parent constraint. """
		return True
	
	def _check_bom_product_subst(self, cr, uid, ids, context=None):
		""" Check that BoM line product should not be same as BoM product or repeated. """
		boms = self.browse(cr, uid, ids, context=context)
		for bom in boms:
			if bom.subst_id:
				partial_prod_list = []
				partial_prod_list.append(bom.subst_id.bom_id.product_id.id)				
				for li in bom.subst_id.subst_lines:
					if li.product_id.id in partial_prod_list or li.product_id.id == bom.subst_id.product_id.id:
						return False
					else:
						partial_prod_list.append(li.product_id.id)				
			else:
				partial_prod_list = []
				partial_prod_list.append(bom.bom_id.product_id.id)
				for li in bom.bom_id.bom_lines:
					if li.product_id.id in partial_prod_list:
						return False
					else:
						partial_prod_list.append(li.product_id.id)
		return True
	
	def _get_has_substitute_product(self, cr, uid, ids, field_name, arg, context=None):
		""" Return True if the product line has substitutes products 
		return: True/False
		"""
		res = {}
		res_objs = self.browse(cr, uid, ids, context=context)
		for res_obj in res_objs:			
			res[res_obj.id] = True if len(res_obj.subst_lines) else False
		return res
		
	_columns = {
		'subst_id': fields.many2one('df.production.bom.product.line', 'Parent Product', ondelete='cascade', select=True),
		'subst_lines':fields.one2many('df.production.bom.product.line', 'subst_id', 'Substitute Product Line'),
		'has_sutitute': fields.function(_get_has_substitute_product, type='boolean', method=True, store=False, string='Has Substitutes', readonly=True)
	}
	_constraints = [
		(_check_bom_product, 'BoM line product should not be same as BoM product or repeated.', ['product_id']),
		(_check_bom_product_subst, 'BoM line product or Substitute BoM line product should not be same as BoM product or repeated.', ['product_id'])
	]
	typeof = "df_production_bom_product_line_subst"
df_production_bom_product_line_subst()
