from osv import fields, osv
from tools.translate import _
from openerp.addons.df_approval_committee.df_approval_committee import (
    register_approval_document,
    )
from openerp.addons.df_approval_committee.df_approval_document_sync import (
    df_approval_document_sync
    )

register_approval_document('df.contract',
                           registry_func=lambda cr,
                                                uid,
                                                context=None:
                                                ('df.contract', _('Contract')))

class df_contract_integration(df_approval_document_sync, osv.osv):
    _name = 'df.contract'
    _inherit = 'df.contract'
    
    _inherits = {'df.approval.committee.document': 'document_id'}
    
    _columns = {
        'document_id': fields.many2one('df.approval.committee.document', 'Document',
                                       ondelete='cascade', required=True),
    }
    
    _defaults = {
        'pending_state': 'proform',
        'document_type': _name,
        'date_field': 'filing_date'
    }
    
    def action_approve(self, cr, uid, ids, context=None):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        return self.case_approval(cr, uid, ids)
    
    def action_reject(self, cr, uid, ids, context=None):
        return self.case_pending(cr, uid, ids)    

df_contract_integration()
