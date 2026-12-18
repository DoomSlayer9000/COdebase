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

#----------------------------------------------------------------------------
# Stock Picking for Sale Integration
#----------------------------------------------------------------------------
class df_stock_sale_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"
    
    def can_change_quantities_calc(self, cr, uid, ids, name, arg, context):
        res = {}
        pickings = self.pool.get('stock.picking').browse(cr, uid, ids)
        for picking in pickings:
            if picking.sale_id and picking.state not in ('done','cancel'):
                res[picking.id] = True
            else:
                res[picking.id] =super(df_stock_sale_picking, self).can_change_quantities_calc(cr, uid, ids, name, arg, context)
        
        return res
      
        #res = super(df_stock_sale_picking, self)._prepare_invoice(cr, uid, picking, partner, inv_type, journal_id, context)
    _columns={
                'can_change_quantities':fields.function(can_change_quantities_calc,
                        type='boolean',
                        string="Can change quantities",
                        method=True,
                        store=False,
                        multi=False,
                        arg=None,
                        fnct_inv=None,
                        fnct_inv_arg=None,
                        fnct_search=None,
                        obj=None),
               }
    def _prepare_invoice(self, cr, uid, picking, partner, inv_type, journal_id, context=None):
        res = super(df_stock_sale_picking, self)._prepare_invoice(cr, uid, picking, partner, inv_type, journal_id,
                                                                  context)
        if picking.sale_id:
            res['sale_order_id'] = picking.sale_id.id
        return res

    def _get_discount_invoice(self, cursor, user, move_line):
        if move_line.product_id.type in ['consu','service']:
            if move_line:
                return move_line.discount
        elif move_line.sale_line_id:
            return move_line.sale_line_id.discount
        return super(df_stock_sale_picking, self)._get_discount_invoice(cursor, user, move_line)

    def _get_taxes_invoice(self, cursor, user, move_line, type):
        if move_line.product_id.type in ['consu','service']:
            if move_line:
                return [x.id for x in move_line.tax_id]
        elif move_line.sale_line_id and move_line.sale_line_id.product_id.id == move_line.product_id.id:
            return [x.id for x in move_line.sale_line_id.tax_id]
        return super(df_stock_sale_picking, self)._get_taxes_invoice(cursor, user, move_line, type)


df_stock_sale_picking()
