'''
Created on 22/10/2014

@author: sandor
'''

from osv import fields, osv
from datetime import datetime, timedelta
from tools.translate import _

class df_hr_evaluation_manager_wzd(osv.osv_memory):
    _name = 'df_hr_evaluation.manager_wzd' 
#    _inherits = {  'hr.employee': 'employee_id'   }

    _columns = {
            'employee_id':fields.many2one('hr.employee', 'Evaluator', required=False), 
            'subordinates_wzd_ids':fields.many2many('hr.employee', 'manager_subordinate_rel', 'subordinate_id', 'manager_id', 'Subordinates'),  
            }       
    
    def onchange_employee(self, cr, uid, ids, employee_id, context=None):
        
        if employee_id:
            subordinates_wzd_ids=[]
            for e in self.pool.get('hr.employee').browse(cr,uid,employee_id,context).child_ids:
                subordinates_wzd_ids.append(e.id)                  
                #parent_id = self.pool.get('hr.employee').browse(cr,uid,employee_id,context).evaluator_id.id
            return {'value':{
                            "subordinates_wzd_ids":subordinates_wzd_ids,
                            }
                    } 
        return False
    
    
    def save_definition(self,cr, uid, ids, context=None):
        
        for e in self.browse(cr,uid,ids,context): 
            
            id = e.employee_id.id               # id of the selected manager (clicked item on the tree)
            subs=[]                             # subordinates assigned using the wizard (list of ids)
            for l in e.subordinates_wzd_ids:
                subs.append(l.id)
            # set the previous subordinates to false       
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('parent_id','=',id)],context=context)    
            if emp_ids:     
                self.pool.get('hr.employee').write(cr,uid,emp_ids,{'parent_id':False}, context=context)
            # replace the subordinates 
            if len(subs)>0:
                self.pool.get('hr.employee').write(cr,uid,subs,{'parent_id':id}, context=context)    
                     
        return True 

    
    def save_definition2(self,cr, uid, ids, context=None):
                
        for e in self.browse(cr,uid,ids,context): 
            
            id = e.employee_id.id               # id of the selected manager (clicked item on the tree)
            subs=[]                             # subordinates assigned using the wizard (list of ids)
            for l in e.subordinates_wzd_ids:
                subs.append(l.id)    
            # replace the subordinates 
            if len(subs)>0:
                self.pool.get('hr.employee').write(cr,uid,subs,{'parent_id':id}, context=context)    
                     
        return True   
    
    
    def change_manager_wzd(self, cr, uid, ids, context=None):    
        """ Launch a wizard to change the manager of a group of employees """    
        
        if context is None:
            context = {}
            user = self.pool.get('res.users').browse(cr, uid, uid)
            context.update({'lang': user.context_lang})
                                       
        return { 
            'name': _('Redefinition of Manager'),
            'context': {'form_view_ref': 'df_hr_evaluation.df_hr_evaluation_redefine_manager_wzd_view_form',
                        'default_subordinates_wzd_ids':ids}, 
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df_hr_evaluation.manager_wzd', 
            'target':'new',
        }
         
df_hr_evaluation_manager_wzd()
