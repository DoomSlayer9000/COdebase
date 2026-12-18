# -*- coding: utf-8 -*-
from osv import fields, osv, orm
from tools.translate import _
from lxml import etree

class df_invoice_finance(osv.osv):
    
    _inherit = 'account.invoice'
    
    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the
                                  view for account.invoice model.

        @pararm view_id: Model View.

        @pararm view_type: Model Type View.

        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        res = super(df_invoice_finance, self).fields_view_get(cr, uid, view_id, view_type, context, toolbar=toolbar, submenu=submenu)
        doc = etree.XML(res['arch'])
        if view_type in ['form']:
            payment_instrument_node = doc.xpath("//field[@name='payment_instrument']")[0]
            if 'type' in context and context.get('type', False) in ['in_invoice', 'in_refund']:
                payment_instrument_node.set('domain', "[('type','in',['check','transfer','change_letter','be_payment','credit_letter']), ('nature','=','debit')]")
            else:
                payment_instrument_node.set('domain', "[('type','in',['check','transfer','change_letter','be_payment','credit_letter']), ('nature','=','credit')]")
        res['arch'] = etree.tostring(doc)
        
        return res

    _columns = {
        'payment_instrument': fields.many2one('df.finance.document.category',
                                    'Category document', help="Financial Document through which payments will be made in the bills associated with the contract."),
        
    }
    
   
df_invoice_finance()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
