
from osv import fields, osv
import decimal_precision as dp
from tools.translate import _
from datetime import datetime, date, timedelta
import netsvc 


class purchase_order(osv.osv):

    _inherit = 'purchase.order'
    
    def action_invoice_create(self, cr, uid, ids, context=None):
        
        inv_model = self.pool.get('account.invoice')
        invoice_id = super(purchase_order, self).action_invoice_create(cr, uid, ids, context)
        invoice_obj = inv_model.browse(cr, uid, invoice_id, context=context)
        invoice_obj.write({ 'provide_picking': True })
        return invoice_id
    
    def has_stockable_product(self,cr, uid, ids, *args):
        product = False
        for order in self.browse(cr, uid, ids):
            if order.invoice_method != 'invoice':
                for order_line in order.order_line:
                    if order_line.product_id and order_line.product_id.product_tmpl_id.type in ('product'):
                        product = True
                        return True
#        if product == False:
#            self.write(cr, uid, ids, {'invoice_method': 'invoice'}, context=context)
        return False

    _columns = {
       'invoice_method': fields.selection([('invoice','Based on Invoices'), ('picking','Based on receptions')], 'Invoicing Control',
              required=True, readonly=True,
            help="Based on generated invoice: create a draft invoice you can validate later.\n" \
                "Based on receptions: let you create an invoice when receptions are validated."
        ),
        'picking_ids': fields.one2many('stock.picking', 'purchase_id', 'Related Picking', readonly=True, help="This is a list of picking that has been generated for this purchase order."),
        
    }
    _defaults = {
        'invoice_method': 'picking',
    }
    
purchase_order()