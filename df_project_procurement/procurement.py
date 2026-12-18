from osv import osv, fields
import netsvc

class procurement_order(osv.osv):
    _inherit = 'procurement.order'
    
    _columns = {
        'task_product_id': fields.many2one('df.task.product', 'Task Product')
    }
    
    _defaults = {
        'task_product_id': False
    }
    
    def action_confirm(self, cr, uid, ids, context=None):
        move_obj = self.pool.get('stock.move')
        super(procurement_order,self).action_confirm(cr, uid, ids, context)
        for procurement in self.browse(cr, uid, ids, context=context):
            if procurement.task_product_id:
                move_obj.write(cr, uid, [procurement.move_id.id], 
                           {'task_product_id': procurement.task_product_id.id})
        return True
    
    def action_cancel(self, cr, uid, ids):        
        wf_service = netsvc.LocalService("workflow")
        super(procurement_order,self).action_cancel(cr, uid, ids)
        for procurement in self.browse(cr, uid, ids):
            if procurement.task_product_id:
                wf_service.trg_validate(uid, 'df.task.product', 
                            procurement.task_product_id.id, 'button_cancel', cr)
        return True
    
procurement_order()

