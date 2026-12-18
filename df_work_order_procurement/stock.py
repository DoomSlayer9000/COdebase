from osv import osv, fields
import netsvc

class stock_move(osv.osv):    
    _inherit = 'stock.move'
    
    _columns = {
        'work_order_product_id': fields.many2one('df.work.order.product', 'Work Order Product')
    }
    
    _defaults = {
        'work_order_product_id': False
    }
    
        
    def action_done(self, cr, uid, ids, context=None):
        work_order_product = self.pool.get('df.work.order.product')
        wf_service = netsvc.LocalService("workflow")
        super(stock_move,self).action_done(cr, uid, ids, context)
        for move in self.browse(cr, uid, ids, context=context):
            if move.work_order_product_id:
                product = move.work_order_product_id
                qty = move.product_qty
                if move.location_id.id != move.product_id.location_id.id:
                    qty *= -1 
                work_order_product._update_qty(cr, uid, product, qty, context)
                if qty > 0:
                    wf_service.trg_validate(uid, 'df.work.order.product', product.id, 'button_done', cr)
        return True
    
    def action_cancel(self, cr, uid, ids, context=None):        
        wf_service = netsvc.LocalService("workflow")
        super(stock_move,self).action_cancel(cr, uid, ids, context)
        for move in self.browse(cr, uid, ids, context=context):
            if move.work_order_product_id:
                wf_service.trg_validate(uid, 'df.work.order.product', 
                            move.work_order_product_id.id, 'button_denied', cr)
        return True

stock_move()