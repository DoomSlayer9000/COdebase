from osv import fields, osv
from tools.translate import _
from openerp.addons.df_approval_committee.df_approval_committee import (
    register_approval_document,
    )
from openerp.addons.df_approval_committee.df_approval_document_sync import (
    df_approval_document_sync
    )

register_approval_document('purchase.order',
                           registry_func=lambda cr,
                                                uid,
                                                context=None:
                                                ('purchase.order', _('Request/Offer')))

class df_purchase_order_integration(df_approval_document_sync, osv.osv):
    _name = 'purchase.order'
    _inherit = 'purchase.order'
    
    _inherits = {'df.approval.committee.document': 'document_id'}
    
    _columns = {
        'document_id': fields.many2one('df.approval.committee.document', 'Document', ondelete='cascade', required=True),
    }
    
    _defaults = {
        'pending_state': 'pending',
        'document_type': _name,
        'date_field': 'date_order'
    }
    
    def action_approve(self, cr, uid, ids, context=None):
        return self.action_purhase_approved_request(cr, uid, ids, context)
    
    def action_reject(self, cr, uid, ids, context=None):        
        return self.action_refused(cr, uid, ids, context)    

df_purchase_order_integration()
