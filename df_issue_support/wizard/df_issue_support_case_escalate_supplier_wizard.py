'''
Created on 21/08/2012

@author: kalandraka
'''
from osv import fields, osv
from osv.osv import except_osv
from tools.translate import _
import time

class df_issue_support_case_escalate_supplier_wizard(osv.osv_memory):
    _name = "df.issue.support.case.escalate.supplier.wizard"
    _description = "Wizard for Escalate Support Issues"
    
       
    def _get_suppliers( self, cr, uid, context=None ):
        if context==None:
            context={}
                
        supplier_ids = self.pool.get('res.partner').search(cr, uid,
                                  [('supplier', '=', True),
                                   ])
        suppliers = self.pool.get('res.partner').browse(cr, uid,
                                                          supplier_ids)    
        return [(r['id'], r['name']) for r in suppliers]
    
    
    def do_escalate(self, cr, uid, ids,context=None):
        
        if context['selected_supplier'] != False:
            my_issue_id=context['issue_id']
            my_level = context['level']+1
            data={'section_id': context['section_id'],'state':'open', 'level':my_level, 'supplier_id': context['selected_supplier']}
            self.pool.get('df.issue.support').write(cr, uid, [my_issue_id],data, context)  
            
            
            # Cerrando orden de servico abierta al escalar                
        
            order_id = self.pool.get('df.issue.support.service.order').search(cr, uid, 
                        [ ('state', '=', 'open'),('issue_support_id', 'in',
                                                       [my_issue_id])])  

            for servi_order in self.pool.get('df.issue.support.service.order').browse(cr,uid,
                                                         order_id, context):
                                               
                    self.pool.get('df.issue.support.service.order').write(cr, uid,
                                                               [servi_order.id],
                                {'so_result': 'unsolved', 'state': 'closed', 
                                'date_end': time.strftime('%Y-%m-%d %H:%M:00')},
                                                                        context)
                    
#           
#            if context['create_so']:
#                return {
#                      'name': _('Service Order'),
#                      'view_type': 'form',
#                      'view_mode': 'form',
#                      'res_model': 'df.issue.support.service.order',
#                      'action':'action_issue_support_service_order',
#                      'type': 'ir.actions.act_window',
#                      'target': 'new'
#                   }
#         
#            else:
#                return {'type':'ir.actions.act_window_close'}
        else:
            raise except_osv(('Report Message'),
                             "You must select a valid supplier before escalate an issue !!")        
   
    _columns = {        
        'supplier_id': fields.selection(_get_suppliers,'Choose a Supplier'),
     
     }    
   
    

df_issue_support_case_escalate_supplier_wizard()
