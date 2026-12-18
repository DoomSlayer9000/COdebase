from osv import osv, fields
import netsvc

class procurement_order(osv.osv):
    _inherit = 'procurement.order'
    
    _columns = {
        'work_order_product_id': fields.many2one('df.work.order.product', 'Work Order Product')
    }
    
    _defaults = {
        'work_order_product_id': False
    }
    
    def action_confirm(self, cr, uid, ids, context=None):
        move_obj = self.pool.get('stock.move')
        super(procurement_order,self).action_confirm(cr, uid, ids, context)
        for procurement in self.browse(cr, uid, ids, context=context):
            if procurement.work_order_product_id:
                move_obj.write(cr, uid, [procurement.move_id.id], 
                           {'work_order_product_id': procurement.work_order_product_id.id})
        return True
    
    def action_cancel(self, cr, uid, ids):        
        wf_service = netsvc.LocalService("workflow")
        super(procurement_order,self).action_cancel(cr, uid, ids)
        for procurement in self.browse(cr, uid, ids):
            if procurement.work_order_product_id:
                wf_service.trg_validate(uid, 'df.work.order.product', 
                            procurement.work_order_product_id.id, 'button_denied', cr)
        return True
    
procurement_order()

