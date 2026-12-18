from osv import osv, fields
import netsvc

class stock_move(osv.osv):    
    _inherit = 'stock.move'
    
    _columns = {
        'task_product_id': fields.many2one('df.task.product', 'Task Product')
    }
    
    _defaults = {
        'task_product_id': False
    }
    
        
    def action_done(self, cr, uid, ids, context=None):
        task_product = self.pool.get('df.task.product')
        wf_service = netsvc.LocalService("workflow")
        super(stock_move,self).action_done(cr, uid, ids, context)
        for move in self.browse(cr, uid, ids, context=context):
            if move.task_product_id:
                product = move.task_product_id
                qty = move.product_qty
                if move.location_id.id != move.product_id.location_id.id:
                    qty *= -1 
                task_product._update_qty(cr, uid, product, move.product_qty, context)
                if qty > 0:
                    wf_service.trg_validate(uid, 'df.task.product', product.id, 'button_done', cr)
        return True

stock_move()
