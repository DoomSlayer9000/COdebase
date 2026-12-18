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

import netsvc
import time

from osv import osv,fields
from tools.translate import _
import decimal_precision as dp

class df_stock_picking_change_quantities_line(osv.osv_memory):
    _name = 'df.stock.picking.change.quantities.line'
    _description = 'Picking Quantities Changer Line'
    
    _columns = {
       'wizard_id':fields.many2one('df.stock.picking.change.quantities', 'Wizard', required=False),
       'product_id': fields.many2one('product.product', 'Product', required=True),
       'product_uom': fields.many2one('product.uom', 'UoM', required=True),
       'product_qty': fields.float('Quantity',digits_compute=dp.get_precision('Product UoM')),
       'move_id': fields.many2one('stock.move', 'Stock Move', required=True),
    }
df_stock_picking_change_quantities_line()

class df_stock_picking_change_quantities(osv.osv_memory):
    _name = 'df.stock.picking.change.quantities'
    _description = 'Picking Quantities Changer'
    
    _columns = {
        'picking_id': fields.many2one('stock.picking',
                                      'Stock Picking',
                                      required=True, select=1,
                                      readonly=False),
        'can_change_quantities': fields.related('picking_id',
                                       'can_change_quantities',
                                       type='boolean',
                                       string="Can change quantities?",
                                       store=False,
                                       select=True),
        'line_ids': fields.one2many('df.stock.picking.change.quantities.line','wizard_id','Lines'), 
     }
    
    def default_get(self, cr, uid, fields, context=None):
        """
         To get default values for the object.
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param fields: List of fields for which we want default values
         @param context: A standard dictionary
         @return: A dictionary with default values for all field in ``fields``
        """
        #result1 = []
        if context is None:
            context = {}
        res = super(df_stock_picking_change_quantities, self).default_get(cr, uid, fields, context=context)
        record_id = context and context.get('active_id', False) or False
        pick_obj = self.pool.get('stock.picking')
        pick = pick_obj.browse(cr, uid, record_id, context=context)
        lines=[]
        if pick:
            for line in pick.move_lines:
                lines.append({'product_id':line.product_id.id,'product_uom':line.product_uom.id,'product_qty':line.product_qty,'move_id':line.id})
            
            res.update({'picking_id': record_id,'line_ids':lines,'can_change_quantities':pick.can_change_quantities})
        return res

    def change_quantities(self, cr, uid, ids, context=None):
        """ 
         Update moves.
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param ids: List of ids selected
         @param context: A standard dictionary
         @return: A dictionary which of fields with values.
        """
        if context is None:
            context = {} 
        record_id = context and context.get('active_id', False) or False
        line_obj = self.pool.get('df.stock.picking.change.quantities.line')
        pick_obj = self.pool.get('stock.picking')
        move_obj = self.pool.get('stock.move')
        pick = pick_obj.browse(cr, uid, record_id, context=context)
        data = self.read(cr, uid, ids[0], context=context)
        
        if not pick.can_change_quantities:
            raise osv.except_osv(_('Error !'), _("You can only change quantities on pickings in ready state having a purchase or sale order associated!"))
        
        line_ids = data.get('line_ids',[])
        lines=line_obj.browse(cr,uid,line_ids)
        errors=''
        for v in lines:
            new_qty=v.product_qty
            if new_qty !=v.move_id.product_qty:
                try:
                    if v.move_id.sale_line_id:
                        if new_qty<=v.move_id.sale_line_id.product_uom_qty:
                            move_obj.write(cr,uid,[v.move_id.id],{'product_qty':new_qty},context)
                        else:
                            errors+=_("Can not set '%s' as new quantity to stock move '%s' because it is greater than ordered. ") % (str(new_qty),v.move_id.name)
                except Exception,e:
                    pass
                
                try:
                    if v.move_id.purchase_line_id:
                        if new_qty<=v.move_id.purchase_line_id.product_uom_qty:
                            move_obj.write(cr,uid,[v.move_id.id],{'product_qty':new_qty},context)
                        else:
                            errors+=_("Can not set '%s' as new quantity to stock move '%s' because it is greater than ordered. ") % (str(new_qty),v.move_id.name)
                except Exception,e:
                    pass
                
                if errors is not '':
                    raise osv.except_osv(_('Error!'),errors)
        return {'type': 'ir.actions.act_window_close'}

df_stock_picking_change_quantities()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

