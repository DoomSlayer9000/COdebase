from osv import fields, osv
from tools.translate import _
from openerp.addons.df_payment_order_document_base.df_payable_document_line_sync import df_payable_document_line_sync
from openerp.addons.df_payment_order_document_base.df_payable_document_sync import df_payable_document_sync

class df_payable_purchase(df_payable_document_sync, osv.osv):
    
    _name = 'purchase.order'
    _inherit = 'purchase.order'
    _inherits = {'df.payment.order.payable.document': 'payable_document_id'}
    
    _columns = {
        'payable_document_id': fields.many2one('df.payment.order.payable.document', required=True, ondelete='cascade'),
        'partner_bank_id':fields.many2one('res.partner.bank', 'Bank Account', readonly=True, states={'draft':[('readonly', False)]}),
        }
    
    _defaults = {
        'model': 'purchase.order',
        }
    
df_payable_purchase()    
    
    
class df_payable_purchase_order_line(df_payable_document_line_sync, osv.osv):
    
    _name = 'purchase.order.line'
    _inherit = 'purchase.order.line'
    _inherits = {'df.payment.order.payable.document.line': 'payable_document_line_id'}
    
    def __init__(self, pool, cr):
        step = tuple(['step', _('Step')])
        close = tuple(['close', _('Closed')])        
        self._columns['state'].selection.append(step)
        self._columns['state'].selection.append(close)        
        super(df_payable_purchase_order_line, self).__init__(pool, cr)    
    
    _columns = {
               'payable_document_line_id': fields.many2one('df.payment.order.payable.document.line', required=True, ondelete='cascade'),
    }
    
    _defaults = {
        'model': _name,
        'state': 'draft'        
    }
    
    def create(self, cr, uid, vals, context=None):
        """
        Function create: We override the create function in purchase.order.line model.

        @param vals: the current values for all fields to save,

        @return: Returns the function 'create' with the new values​​.
        """
        if 'order_id' in vals:
            purchase_order_obj = self.pool.get('purchase.order').browse(cr, uid, vals['order_id'], context)
            vals['payable_document_id'] = purchase_order_obj.payable_document_id.id        
        return super(df_payable_purchase_order_line, self).create(cr, uid, vals, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):
        if 'payable_document_id' not in vals and ids:
#            ids = ids[0] if isinstance(ids, list) else ids
            purchase_order_obj = self.browse(cr, uid, ids[0] if isinstance(ids, list) else ids, context).order_id
            if purchase_order_obj:
                vals['payable_document_id'] = purchase_order_obj.payable_document_id.id
        
        return super(df_payable_purchase_order_line, self).write(cr, uid, ids, vals, context=context)
    
df_payable_purchase_order_line()
