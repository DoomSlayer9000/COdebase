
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

        domain = []
        warehouse_sales_filter = context.get('warehouse_sales_filter', False)
        if warehouse_sales_filter:
            if warehouse_sales_filter == 'out_invoice':
                warehouse_id = context.get('warehouse_sales', False)
                if warehouse_id:
                    domain.extend(['|', ('store_warehouse_id', '=', warehouse_id), ('type', '!=', 'product')])
                else:
                    domain.extend([('type', '!=', 'product')])
            elif warehouse_sales_filter == 'in_invoice':
                domain.extend([('type', '!=', 'product')])


        return super(product_product, self).search(cr, uid, domain+args, offset, limit, order, context, count)

product_product()


#----------------------------------------------------------------------------
# Stock Picking for Invoice Integration
#----------------------------------------------------------------------------
class df_invoice_stock_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"
    
    def _invoice_to_draft_wf(self, cr, uid, ids, context=None):
        wf_service = netsvc.LocalService('workflow')
        if context is None:
            context = {}
        for picking in self.browse(cr, uid, ids, context):
            invoice = picking.invoice_id
            if invoice:
                wf_service.trg_validate(uid, 'account.invoice', invoice.id, 'action_invoice_to_draft', cr)

    def unlink(self, cr, uid, ids, context=None):
        self._invoice_to_draft_wf(cr, uid, ids, context)
        return super(df_invoice_stock_picking, self).unlink(cr, uid, ids, context)
    
    def picking_new(self, cr, uid, ids, context=None):
        self._invoice_to_draft_wf(cr, uid, ids, context)
        return super(df_invoice_stock_picking, self).picking_new(cr, uid, ids, context)

df_invoice_stock_picking()

class stock_move(osv.osv):

    _inherit = 'stock.move'

    _columns = {
        'invoice_line_id': fields.many2one('account.invoice.line',
            'Invoice Line', ondelete='set null', select=True,
            readonly=True),
    }

stock_move()

