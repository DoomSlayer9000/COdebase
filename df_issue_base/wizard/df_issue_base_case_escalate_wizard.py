'''
Created on 21/08/2012

@author: kalandraka
'''
from osv import fields, osv
from osv.osv import except_osv
from openerp.tools.translate import _
import time

class df_issue_base_case_escalate_wizard(osv.osv_memory):
    _name = "df.issue.base.case.escalate.wizard"
    _description = "Wizard for Escalate Issues"
    
       
    def _get_departments( self, cr, uid, context=None ):
        if context==None:
            context={}
             
        par_section_id =context['section_id']
        section_ids = self.pool.get('crm.case.section').search(cr,
            uid, [('parent_id', '=', par_section_id),
                                  ])
        #('category', '=', 'support')
        departments = self.pool.get('crm.case.section').browse(cr, uid,
                                                          section_ids)    
        return [(r['id'], r['name']) for r in departments]
    
    
    def do_escalate(self, cr, uid, ids,context=None):
        
        if context['selected_dept'] != False:
            user_pool = self.pool.get('res.users')
            user = user_pool.browse(cr,uid, uid, context=context)
            context['lang'] = user.context_lang    
            my_issue_id=context['issue_id']
            my_level=context['level'] + 1
            data={'section_id': context['selected_dept'],'state':'open',
                   'level': my_level}
            self.pool.get('df.issue.base').write(cr, uid, [my_issue_id],
                                                 data, context)  
           
            # Cerrando orden de servico abierta al escalar                
        
            order_id = self.pool.get('df.issue.base.service.order').search(cr, uid, 
                        [ ('state', '=', 'open'),('issue_base_id', 'in',
                                                       [my_issue_id])])  

            for servi_order in self.pool.get('df.issue.base.service.order').browse(cr,uid,
                                                         order_id, context):
                                               
                    self.pool.get('df.issue.base.service.order').write(cr, uid,
                                                               [servi_order.id],
                                {'so_result': 'unsolved', 'state': 'closed', 
                                'date_end': time.strftime('%Y-%m-%d %H:%M:00')},
                                                                        context)
           
            if context['create_so']:
                return {
                      'name': _('Service Order'),
                      'view_type': 'form',
                      'view_mode': 'form',
                      'res_model': 'df.issue.base.service.order',
                      'action':'df_action_issue_base_service_order_form',
                      'type': 'ir.actions.act_window',
                      'target': 'new'
                   }
            else:
                return {'type':'ir.actions.act_window_close'}
        else:
            raise except_osv(('Report Message'),
                             _('You must select a valid work team before escalate an issue !!'))            
    
   
    _columns = {        
        'section_id': fields.selection(_get_departments,'Choose Work Team'),
        'create_service_order':fields.boolean('Create Service Order')
     }    
   
    

df_issue_base_case_escalate_wizard()
