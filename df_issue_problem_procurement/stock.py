from osv import osv, fields
import netsvc

class stock_move(osv.osv):    
    _inherit = 'stock.move'
    
    _columns = {
        'material_resource_id': fields.many2one('df.issue.asset', 'Work Order Product')
    }
    
    _defaults = {
        'material_resource_id': False
    }
    
        
    def action_done(self, cr, uid, ids, context=None):
        issue_asset_pool = self.pool.get('df.issue.asset')
        wf_service = netsvc.LocalService("workflow")
        super(stock_move,self).action_done(cr, uid, ids, context)
        for move in self.browse(cr, uid, ids, context=context):
            if move.material_resource_id:
                product = move.material_resource_id
                qty = move.product_qty
                if move.location_id.id != move.product_id.location_id.id:
                    qty *= -1 
                issue_asset_pool._update_qty(cr, uid, product, qty, context)
                if qty > 0:
                    wf_service.trg_validate(uid, 'df.issue.asset', product.id, 'button_done', cr)
        return True

stock_move()

