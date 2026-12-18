# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import datetime,date,timedelta


class df_sale_lead(osv.osv):
    """ Reference on opportunity from sale order """
    
    _inherit = 'crm.lead'
    
    def _refs(self, cr, uid, ids, field='', arg=None, context=None):
        res = {}
        if context is None:
            context = {}
            
        sale_obj = self.pool.get('sale.order')
#        ref = context.get('ref', False)
#        if ref:
#            if not ids:
#                ids = [0]
#            res = dict.fromkeys(ids, ref and isinstance(ref, (str, unicode)) and ref.split(',')[0] or False)
#        else:
#            if ids:
#                for lead in self.read(cr, uid, ids, ['ref'], context=context):
#                    ref = lead['ref']
#                    res[lead['id']] = ref and isinstance(ref, (str, unicode)) and ref.split(',')[0] or False
#        return res

#        if ref:
#            if not ids:
#                ids = [0]
#            res = dict.fromkeys(ids, ref and isinstance(ref, (str, unicode)) and ref.split(',')[0] or False)
#        else:
#            if ids:
        for id in ids:
            res[id] = sale_obj.search_count(cr, uid, [('opportunity_id', '=', id)], context=context) > 0
        return res
    
    _columns = {
        'sale_order_ref': fields.function(_refs, string='Sale Order Reference', type='boolean'),
    }
    
#    def onchange_ref(self, cr, uid, ids, ref, context=None):
#        if not ids: ids = [0]
#        for id in ids:
#            return {'value': {'text': self._refs(cr, uid, ids, context= {'ref': ref})[id]}}

df_sale_lead()

class df_sale_order(osv.osv):
    """ Reference on opportunity from sale order """
    
    _inherit = 'sale.order'
    
    def create_order(self, cr, uid, partner_id, lines_to_create, obj, context=None):
        res = {}
        
        res = super(df_sale_order, self).create_order(cr, uid, partner_id, lines_to_create, obj, context=context)
        
        res.update({
            'categ_id': obj.categ_id.id,
            'section_id': obj.section_id.id,
         })

        return res
    
    _columns = {
        'opportunity_id': fields.many2one('crm.lead', 'Opportunity Reference'),
    }

df_sale_order()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
