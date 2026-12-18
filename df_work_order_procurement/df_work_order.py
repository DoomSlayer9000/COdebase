# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _
import netsvc

class df_work_order_product(osv.osv):
    
    _name = "df.work.order.product"
    _inherit = "df.work.order.product"
    _columns = {        
        'type': fields.related('product_id', 'type', 
                  relation="product.product", string='Product Type',
                           type="char"), 
        'state': fields.selection([('new','New'),
            ('wait', 'Waiting'),
            ('canceled', 'Canceled'),
            ('done','Done')], 'State', readonly = True),        
    }
    
    _defaults = {        
        'state': 'new'     
    }
    
    def onchange_product_id(self, cr, uid, ids, product_id, context=None):
        context= context or {};
        res = super(df_work_order_product, self).\
                  onchange_product_id(cr, uid, ids, product_id, context)
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            res['value'].update(type = product.type)
        return res
    
    def generate_procurement(self, cr, uid, product, location_id):
        wf_service = netsvc.LocalService('workflow')
        procurement_pool = self.pool.get('procurement.order')  
        procurement_id = procurement_pool.create(cr, uid, {
                'name':product.order_id.order_no, 
                'origin':product.order_id.order_no, 
                'product_id':product.product_id.id, 
                'product_qty':product.product_req, 
                'product_uom':product.product_uom.id, 
                'location_id':location_id, 
                'procure_method':product.product_id.procure_method, 
                'company_id':product.order_id.company_id.id,
                'work_order_product_id': product.id})
        self.write(cr, uid, [product.id], {'procurement_id' : procurement_id})
        wf_service.trg_validate(uid, 'df.work.order.product', 
                                              product.id,
                                             'button_wait', cr) 
        return procurement_id

    def action_new(self, cr, uid, ids, context=None):
        context= context or {} 
        self.write(cr, uid, ids, {'state': 'new'}, context=context)        
        return True
    
    def action_wait(self, cr, uid, ids, context=None):
        context= context or {} 
        self.write(cr, uid, ids, {'state': 'wait'}, context=context)        
        return True
    
    def action_cancel(self, cr, uid, ids, context=None):
        context= context or {} 
        self.write(cr, uid, ids, {'state': 'canceled'}, context=context)        
        return True
        
    def action_done(self, cr, uid, ids, context=None):
        context= context or {};
        self.write(cr, uid, ids, {'state': 'done'}, context=context)
        return True
    
    def _update_qty(self, cr, uid, product, qty, context=None):
        context= context or {};
        self.write(cr, uid, [product.id], 
                   {'product_qty': product.product_qty + qty},
                   context=context)
        return True
    

df_work_order_product()