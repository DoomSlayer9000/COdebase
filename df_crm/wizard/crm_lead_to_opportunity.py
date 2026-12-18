# -*- coding: utf-8 -*-

from osv import osv
from osv import osv, fields

class crm_lead2opportunity_partner(osv.osv_memory):
    _inherit = 'crm.lead2opportunity.partner'
    
    _columns = {
       
        'partner_id': fields.many2one('res.partner', 'Partner', domain=[('customer', '=', 'True')])
    }
   
    def _select_partner(self, cr, uid, context=None):
        if context is None:
            context = {}
        partner_id = super(crm_lead2opportunity_partner, self)._select_partner(
                                    cr, uid, context=context)
        if not partner_id:
            lead = self.pool.get('crm.lead')
            partner = self.pool.get('res.partner')
            lead_ids = list(context and context.get('active_ids', []) or [])
            if not len(lead_ids):
                return False
            this = lead.browse(cr, uid, lead_ids[0], context=context)
            # Find partner of the lead
            partner_id = this.partner_id and this.partner_id.id or False
        return partner_id
   

crm_lead2opportunity_partner()



