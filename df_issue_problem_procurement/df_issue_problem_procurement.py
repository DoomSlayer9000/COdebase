# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _
import netsvc

class df_issue_asset(osv.osv):
    
    _name = "df.issue.asset"
    _inherit = "df.issue.asset"
    _columns = {        
        'type': fields.related('name', 'type', 
                  relation="product.product", string='Product Type',
                           type="char"), 
        'state': fields.selection([('new','New'),
            ('wait', 'Waiting'),
            ('cancel', 'Canceled'),
            ('done','Done')], 'State', readonly = True),        
    }
    
    _defaults = {        
        'state': 'new'     
    }
    
    def onproduct_changed(self, cr, uid, ids, product_id):
        res = super(df_issue_asset, self).\
                  onproduct_changed(cr, uid, ids, product_id)
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, product_id)
            res['value'].update(type = product.type)
        return res
    
    def make_procurement(self, cr, uid, ids, context):
        if not context: context = {} 
        return {
            'name': _('Select product to procure'),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.issue.problem.procurement.wizard',            
            'target': 'new',
            'type': 'ir.actions.act_window',
         }        
 
    
    def generate_procurement(self, cr, uid, product, location_id):
        wf_service = netsvc.LocalService('workflow')
        procurement_pool = self.pool.get('procurement.order')  
        procurement_id = procurement_pool.create(cr, uid, {
                'name':product.problem_id.ref, 
                'origin':product.problem_id.ref, 
                'product_id':product.name.id, 
                'product_qty':product.product_req, 
                'product_uom':product.mu.id, 
                'location_id':location_id, 
                'procure_method':product.name.procure_method, 
                'company_id':product.problem_id.company_id.id,
                'material_resource_id': product.id})
        self.write(cr, uid, [product.id], {'procurement_id' : procurement_id})
        wf_service.trg_validate(uid, 'df.issue.asset', product.id,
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
    
    def action_denied(self, cr, uid, ids, context=None):
        context= context or {} 
        self.write(cr, uid, ids, {'state': 'denied'}, context=context)        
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
    

df_issue_asset()
