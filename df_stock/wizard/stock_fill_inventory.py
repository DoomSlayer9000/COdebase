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
import math
from tools.translate import _

class df_stock_fill_inventory(osv.osv_memory):
    _name = "stock.fill.inventory"
    _inherit = "stock.fill.inventory"
    _description = "Import Inventory"
    _columns = {
        'inventory_id': fields.many2one('stock.inventory', 'Inventory', required=True,readonly=True),
        'warehouse_id': fields.many2one('stock.warehouse', 'Warehouse', required=True,readonly=True),
        'location_id': fields.many2one('stock.location', 'Location', required=True),
        'account_id': fields.many2one('account.account', 'Stock Account', required=False),
        'percent': fields.integer('Inventory Percent', required=True),
        'set_stock_zero': fields.boolean("Set to zero",help="If checked, all product quantities will be set to zero to help ensure a real physical inventory is done"),
    }
    def _get_default_inventory(self,cr,uid,context):
        return context.get('active_id',False) 
    
    def _get_default_warehouse(self,cr,uid,context):
        inventory_id=context.get('active_id',False)
        if inventory_id:
            inventory=self.pool.get('stock.inventory').browse(cr,uid,inventory_id)
            return inventory.warehouse_id.id
        
        return False
    
    def _get_default_location(self,cr,uid,context):
        inventory_id=context.get('active_id',False)
        if inventory_id:
            inventory=self.pool.get('stock.inventory').browse(cr,uid,inventory_id)
            return inventory.warehouse_id.lot_stock_id.id
        
        return False
    
    _defaults={
        'percent': 10,
        'inventory_id':_get_default_inventory,
        'warehouse_id':_get_default_warehouse,
        'location_id':_get_default_location
    }
    def view_init(self, cr, uid, fields_list, context=None):
        """
         Creates view dynamically and adding fields at runtime.
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return: New arch of view with new columns.
        """
        if context is None:
            context = {}
        super(df_stock_fill_inventory, self).view_init(cr, uid, fields_list, context=context)

        if len(context.get('active_ids',[])) > 1:
            raise osv.except_osv(_('Error!'), _('You cannot perform this operation on more than one Physical Inventory.'))

        if context.get('active_id', False):
            stock = self.pool.get('stock.inventory').browse(cr, uid, context.get('active_id', False))

            if stock.state != 'draft':
                raise osv.except_osv(_('Warning!'), _('Filling is only allowed on draft inventories.'))
        return True
    
    def _build_products_last_inventary_dates(self,cr,uid,warehouse_id,products,context):
        sql="SELECT product_product.id AS product_id, max(stock_inventory.date) AS date FROM product_product, stock_inventory_line, stock_inventory WHERE stock_inventory.warehouse_id=%s AND product_product.id = stock_inventory_line.product_id AND stock_inventory_line.inventory_id = stock_inventory.id AND stock_inventory.state::text = 'done'::text AND product_product.active = true GROUP BY product_product.id" %warehouse_id
        cr.execute(sql)
        res={}
        for prod in products:
            res.update({prod.id:'1979-12-31 11:59:59'})
        
        for pid,date in cr.fetchall():
            res.update({pid:date})
        
        return res
    
    def _compare_by_last_inventory_date(self,x,y):
        if self.dates[x.id] < self.dates[y.id]:
            return -1
        else:
            return 1
        
    def _compare_by_product(self,x, y):
        return  x['product_id'] - y['product_id']
        
    def _compare_by_loc_case(self,x, y):
        if x['loc_case']< y['loc_case']:
            return -1
        elif x['loc_case']> y['loc_case']:
            return 1
        else:
            return self._compare_by_product(x,y)
        
    def _compare_by_loc_row(self,x, y):
        if x['loc_row']< y['loc_row']:
            return -1
        elif x['loc_row']> y['loc_row']:
            return 1
        else:
            return self._compare_by_loc_case(x,y)
        
    def _compare_by_loc_rack(self,x,y):
        if x['loc_rack']< y['loc_rack']:
            return -1
        elif x['loc_rack']> y['loc_rack']:
            return 1
        else:
            return self._compare_by_loc_row(x,y)
                  
    def _build_lines(self,cr,uid,ids,inventory_id,warehouse_id,account_id,inventory_percent,zero,date,context=None):
        
        lines=[]
        if inventory_percent <= 0:
            inventory_percent=1
        if inventory_percent > 100:
            inventory_percent=100
        
        product_obj=self.pool.get('product.product')
                
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang,'states': ['done'],'what': ['in','out'],'warehouse':warehouse_id,'to_date':date})
         
        if warehouse_id:
            warehouse=self.pool.get('stock.warehouse').browse(cr, uid,warehouse_id)
            
            #buscar los productos
            prod_ids=product_obj.search(cr,uid,[])
            
            product_availabilities=product_obj.get_product_available(cr, uid, prod_ids, context=context)
                        
            products=[]
            for prod in product_obj.browse(cr, uid,prod_ids):
                if account_id:
                    if prod.categ_id.property_stock_valuation_account_id.id == account_id and product_availabilities[prod.id]:
                        products.append(prod)
                elif product_availabilities[prod.id]:
                    products.append(prod)
            
            if not products:
                raise osv.except_osv(_('Warning !'), _('There are no products matching these criteria.'))
            else:
                #Existen los productos
                count=math.ceil((len(products)*inventory_percent or 100)/100.0)
                
                #organizar los productos por la fecha del ultimo inventario en la ubicacion
                self.dates=self._build_products_last_inventary_dates(cr,uid,warehouse.id, products,context)
                products.sort(cmp=self._compare_by_last_inventory_date)
                
                for product in products:
                    if count>0:
                        lines.append({
                              'inventory_id':inventory_id,
                              'account_id':product.categ_id.property_stock_valuation_account_id.id,
                              'location_id': warehouse.lot_stock_id.id,
                              'loc_rack':product.product_tmpl_id.loc_rack,
                              'loc_row':product.product_tmpl_id.loc_row,
                              'loc_case':product.product_tmpl_id.loc_case,
                              'product_id': product.id,
                              'product_uom': product.uom_id.id,
                              'product_expected_qty': product_availabilities[product.id],
                              'product_qty': (product_availabilities[product.id],0)[zero==True],
                              'price_unit':product.price_get('standard_price', context=context)[product.id],
                              'auto':True
                            })
                        count-=1
                        
                lines.sort(cmp=self._compare_by_loc_rack)
                
                for line in lines:
                    self.pool.get('stock.inventory.line').create(cr, uid, line)
    
    def fill_inventory(self, cr, uid, ids, context=None):
        """ To Import stock inventory according to products available in the selected locations.
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: the ID or list of IDs if we want more than one
        @param context: A standard dictionary
        @return:
        """
        if context is None:
            context = {}
        
        obj=self.browse(cr,uid,ids[0],context)
        
        self._build_lines(cr, uid, ids, obj.inventory_id.id,
                           obj.warehouse_id.id,
                           obj.account_id.id,
                           obj.percent,obj.set_stock_zero,
                           obj.inventory_id.date)
        
        return {'type': 'ir.actions.act_window_close'}

df_stock_fill_inventory()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
