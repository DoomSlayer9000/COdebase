## -*- coding: utf-8 -*-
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

import time
from report import report_sxw
from osv import osv
import pooler

class df_production_substitute_bom_structure(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_production_substitute_bom_structure, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
			'time': time,
			'get_product_children': self.get_product_children,
			'get_category_children': self.get_category_children
		})

	def get_product_children(self, object, level=0):
		result = []
		def _get_rec(object,level):
			for l in object:
				res = {}
				res['name'] = l.name
				res['pname'] = l.product_id.name
				res['pcode'] = l.product_id.default_code
				res['pqty'] = l.product_qty
				res['uname'] = l.product_uom.name
				res['level'] = level
				if l.typeof != 'df_production_bom_category_line':
					res['code'] = l.code if l.typeof=='df_production_bom' else l.product_id.default_code
				else:
					res['code'] = ''
				result.append(res)
				if len(l.subst_lines):
					_get_rec(l.subst_lines, level+1)
			return result
		children = _get_rec(object,level)
		return children
		
	def get_category_children(self, object, level=0):
		result = []
		def _get_rec(object,level):
			for l in object:
				res = {}
				res['name'] = l.name
				res['pname'] = l.categ_id.name
				res['pcode'] = ''
				res['pqty'] = l.product_qty
				res['uname'] = l.product_uom.name
				res['level'] = level
				res['code'] = ''
				result.append(res)
				if len(l.subst_lines):
					_get_rec(l.subst_lines, level+1)
			return result
		children = _get_rec(object,level)
		return children

report_sxw.report_sxw('report.df.production.substitute.bom.structure','mrp.bom','df_production_substitute/report/df_production_substitute_bom_structure.rml',parser=df_production_substitute_bom_structure)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
