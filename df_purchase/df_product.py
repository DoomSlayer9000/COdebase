from osv import fields, osv
import decimal_precision as dp
from tools.translate import _
from datetime import datetime, date, timedelta
import netsvc 


class product_product(osv.osv):
    _inherit = 'product.product'

    def search(self, cr, uid, args, offset=0, limit=None, order=None, context=None, count=False):

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang':user.context_lang})

        domain = []
        warehouse_id = context.get('warehouse_purchase', False)
        if warehouse_id:
            domain.extend([('store_warehouse_id', '=', warehouse_id)])

        return super(product_product, self).search(cr, uid, domain+args, offset, limit, order, context, count)

product_product()
