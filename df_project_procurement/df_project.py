# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _
import netsvc

class df_task_product(osv.osv):
    

    _inherit = "df.task.product"
    _columns = {        
        'type': fields.related('product_id', 'type', 
                  relation="product.product", string='Product Type',
                           type="char"), 
        'state': fields.selection([('new','New'),
            ('wait', 'Waiting'),
            ('done','Done'),('cancel','Canceled')], 'State', readonly = True),        
    }
    
    _defaults = {        
        'state': 'new'     
    }
    
    def onchange_product_id(self, cr, uid, ids, product_id, context=None):
        context= context or {};
        res = super(df_task_product, self).\
                  onchange_product_id(cr, uid, ids, product_id, context)
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            res['value'].update(type = product.type)
        return res
    
    def generate_procurement(self, cr, uid, product, location_id):
        procurement_pool = self.pool.get('procurement.order')  
        procurement_id = procurement_pool.create(cr, uid, {
                'name':product.task_id.code, 
                'origin':product.task_id.code, 
                'product_id':product.product_id.id, 
                'product_qty':product.product_req, 
                'product_uom':product.product_uom.id, 
                'location_id':location_id, 
                'procure_method':product.product_id.procure_method, 
                'company_id':product.task_id.company_id.id,
                'task_product_id': product.id})
        self.write(cr, uid, [product.id], {'procurement_id' : procurement_id})        
        wf_service = netsvc.LocalService('workflow')
        wf_service.trg_validate(uid, 'df.task.product', 
                                      product.id,
                                     'button_wait', cr)        
        return procurement_id

    def action_wait(self, cr, uid, ids, context=None):
        context= context or {}              
        self.write(cr, uid, ids, {'state': 'wait'}, context=context)        
        return True
        
    def action_done(self, cr, uid, ids, context=None):
        context= context or {};
        self.write(cr, uid, ids, {'state': 'done'}, context=context)
        return True
    
    def action_cancel(self, cr, uid, ids, context=None):
        context= context or {};
        self.write(cr, uid, ids, {'state': 'cancel'}, context=context)
        return True
    
    def _update_qty(self, cr, uid, product, qty, context=None):
        context= context or {};
        self.write(cr, uid, [product.id], 
                   {'product_used': product.product_used + qty},
                   context=context)
        return True
    
    def make_procurement(self, cr, uid, ids, context):
        if not context: context = {} 
        product = self.browse(cr, uid, ids[0])
        task_pool = self.pool.get('project.task')
        task_ids = task_pool.search(cr, uid, [('id', '=', product.task_id.id)])
        task = task_pool.browse(cr, uid, task_ids[0], context = context)
                    
        if task.state in ['done','canceled' ]:
                raise osv.except_osv('Error!',
                    _('You only can not make procurement orders on task in done or canceled state!'))
#        if not task.location_id:
#                raise osv.except_osv('Error!',
#                    _('You can not make procurement orders on task if Location is not define !'))
        return {
            'name': _('Select product to procure'),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.task.procurement.wizard',            
            'target': 'new',
            'type': 'ir.actions.act_window',
         } 

df_task_product()
