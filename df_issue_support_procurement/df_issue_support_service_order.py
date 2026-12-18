# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _


class df_issue_support_service_order(osv.osv):
    _name = "df.issue.support.service.order"
    _inherit = "df.issue.support.service.order"

    def case_close(self, cr, uid, ids, context=None):        
        for work_order in self.browse(cr, uid, ids):
            for product in work_order.product_ids:
                if product.state != 'done':
                    raise osv.except_osv('Error!',
                                         _('You only can close a service order with products in done state!'))
        return super(df_issue_support_service_order, self).case_close(cr, uid,ids, context)
    
    def case_cancel(self, cr, uid, ids, context=None):        
        for work_order in self.browse(cr, uid, ids):
            for product in work_order.product_ids:
                if product.state != 'new':
                    raise osv.except_osv('Error!',
                                         _('You only can cancel a service order with products in new state!'))
        return super(df_issue_support_service_order, self).case_cancel(cr, uid,ids, context)


df_issue_support_service_order()


class df_work_order_product(osv.osv):
    
    _name = "df.work.order.product"
    _inherit = "df.work.order.product"
    
          
    def make_procurement(self, cr, uid, ids, context):
        if not context: context = {} 
        product = self.browse(cr, uid, ids[0])
        work_order_pool = self.pool.get('df.issue.support.service.order')
        work_order_ids = work_order_pool.search(cr, uid, [('work_order_id', '=', product.order_id.id)])
        if work_order_ids:
            work_order = work_order_pool.browse(cr, uid, work_order_ids[0], context = context)
            if work_order.state != 'open':
                    raise osv.except_osv('Error!',
                        _('You only can make procurement orders on service order in open state!'))
            return {
                'name': _('Select product to procure'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.work.order.procurement.wizard',            
                'target': 'new',
                'type': 'ir.actions.act_window',
             } 
        
        
        
        
        
 
df_work_order_product()