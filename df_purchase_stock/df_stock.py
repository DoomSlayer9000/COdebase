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
class df_stock_purchase_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"
    
    def can_change_quantities_calc(self, cr, uid, ids, name, arg, context):
        res = {}
        pickings = self.pool.get('stock.picking').browse(cr, uid, ids)
        for picking in pickings:
            if picking.purchase_id and picking.state not in ('done','cancel'):
                res[picking.id] = True
            else:
                res[picking.id] =super(df_stock_purchase_picking, self).can_change_quantities_calc(cr, uid, ids, name, arg, context)
        
        return res
    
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

df_stock_purchase_picking()
