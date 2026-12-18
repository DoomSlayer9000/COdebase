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


from osv import fields, osv, orm
from tools.translate import _
import time
import warning
import netsvc
import decimal_precision as dp

#----------------------------------------------------------
# Product Category
#----------------------------------------------------------
class product_category(osv.osv):
    _name = "product.category"
    _inherit = "product.category"
    _description = "Product Category"
    _columns = {
        'asset': fields.boolean('Asset Control', help="Products that in this category are fixed assets"),
    }
    _defaults = {
        'asset': False,

    }


product_category()

class df_stock_product(osv.osv):
    _name = 'product.product'
    _inherit = 'product.product'
    _description = "Product"
    def _is_asset_calc(self, cr, uid, ids, name, arg, context):
        res = {}
        for _id in ids:
            res[_id] =self.browse(cr,uid,_id,context).categ_id.asset
        return res
    _columns = {
        'is_asset': fields.function(_is_asset_calc, type='boolean', method=True, store=True, multi=False, arg=None,
                                    fnct_inv=None, fnct_inv_arg=None, fnct_search=None, obj=None),
    }
df_stock_product()

class df_stock_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"


    def picking_done(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})

        picking = self.browse(cr, uid, ids[0])
        product_obj = self.pool.get('product.product')
        context.update({
                        'states': ['done'],
                        'what': ['in','out'],
                        'location': [picking.warehouse_id.lot_stock_id.id]
                    })

        for move in picking.move_lines:
            product = product_obj.browse(cr, uid, move.product_id.id)
            product_standard_price=product.price_get('standard_price', context=context)[product.id]

            if move.product_id.categ_id.asset and picking.move_type_id.type == 'in' and move.price_unit != product_standard_price and product_standard_price != 0:
                raise osv.except_osv(_('Error!'),
                                     _("Product '%s' is an asset and can not enter with different price")%move.product_id.name)


        return super(df_stock_picking, self).picking_done(cr, uid, ids, context)

df_stock_picking()