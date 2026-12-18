from osv import osv, fields
import netsvc

class procurement_order(osv.osv):
    _inherit = 'procurement.order'
    
    _columns = {
        'material_resource_id': fields.many2one('df.issue.asset', 'Material Resource')
    }
    
    _defaults = {
        'material_resource_id': False
    }
    
    def action_confirm(self, cr, uid, ids, context=None):
        move_obj = self.pool.get('stock.move')
        super(procurement_order,self).action_confirm(cr, uid, ids, context)
        for procurement in self.browse(cr, uid, ids, context=context):
            if procurement.material_resource_id:
                move_obj.write(cr, uid, [procurement.move_id.id], 
                           {'material_resource_id': procurement.material_resource_id.id})
        return True
    
procurement_order()

