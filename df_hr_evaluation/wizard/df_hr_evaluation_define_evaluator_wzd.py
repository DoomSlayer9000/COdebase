# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_evaluation module
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


'''
Created on 24/09/2013

@author: fidel@hlg.desoft.cu
'''
from osv import fields, osv
from datetime import datetime, timedelta
from tools.translate import _

class df_hr_evaluation_evaluator_wzd(osv.osv_memory):
    _name = 'df_hr_evaluation.evaluator_wzd' 
#    _inherits = {  'hr.employee': 'employee_id'   }

    _columns = {
            'employee_id':fields.many2one('hr.employee', 'Evaluator', required=False), 
            'evaluated_wzd_ids':fields.many2many('hr.employee', 'evaluator_evaluated_rel', 'evaluated_id', 'evaluator_id', 'Evaluateds'),  
            }       
    
    def onchange_employee(self, cr, uid, ids, employee_id, context=None):
        
        if employee_id:
            evaluated_wzd_ids=[]
            for e in self.pool.get('hr.employee').browse(cr,uid,employee_id,context).evaluated_ids:
                evaluated_wzd_ids.append(e.id)                  
                #parent_id = self.pool.get('hr.employee').browse(cr,uid,employee_id,context).evaluator_id.id
            return {'value':{
                            "evaluated_wzd_ids":evaluated_wzd_ids,
                            }
                    } 
        return False
    
    
    def save_definition(self,cr, uid, ids, context=None):
        
        for e in self.browse(cr,uid,ids,context): 
            
            id = e.employee_id.id               # id of the selected evaluator (clicked item on the tree)
            usr = e.employee_id.user_id.id      # user id of the selected evaluator
            evals=[]                            # employees assigned to evaluate using the wizard (list of ids)
            for l in e.evaluated_wzd_ids:
                evals.append(l.id)
            # if the selected item is going to evaluate any employee and it has no user assigned then raise an exception
            if evals and not usr:
                raise osv.except_osv(_("Error!"), _("You must assign a user to the selected evaluator in order to set evaluator's permissions")) 
            # set the previous evaluated employees to false and unlink the evaluator from the evaluator's group
            grupo_id=self.pool.get("res.groups").search(cr,uid,[('name','=','HR Evaluator')])        
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('evaluator_id','=',id)],context=context)    
            if emp_ids:     
                self.pool.get('hr.employee').write(cr,uid,emp_ids,{'evaluator_id':False}, context=context)
                self.pool.get("res.groups").write(cr,uid,grupo_id,{'users':[(3,id)]}, context=context)
            # replace the employees to evaluate and update the evaluator's group
            if len(evals)>0:
                self.pool.get('hr.employee').write(cr,uid,evals,{'evaluator_id':id}, context=context)
                self.pool.get("res.groups").write(cr,uid,grupo_id,{'users':[(4,usr)]}, context=context)    
                     
        return True 

#    def save_definition(self,cr, uid, ids, context=None):
#        
#        for e in self.browse(cr,uid,ids,context):
#            id = e.employee_id.id
#            
#            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('evaluator_id','=',id)],context=context)
#            if emp_ids:
#                self.pool.get('hr.employee').write(cr,uid,emp_ids,{'evaluator_id':False}, context=context)
#                grupo_id=self.pool.get("res.groups").search(cr,uid,[('name','=','HR Evaluator')])
#                self.pool.get("res.groups").write(cr,uid,grupo_id,{'users':[(3,id)]}, context=context)
#                
#            #reubicar los empleados a evaluar
#            lista=[]
#            for d in e.evaluated_wzd_ids:
#                lista.append(d.id)
#            self.pool.get('hr.employee').write(cr,uid,lista,{'evaluator_id':id}, context=context)           
#            #actualizar grupo del evaluador
#            if len(lista)>0:
#                user_id=self.pool.get("hr.employee").browse(cr,uid,id,context).user_id.id
#                grupo_id=self.pool.get("res.groups").search(cr,uid,[('name','=','HR Evaluator')])
#                self.pool.get("res.groups").write(cr,uid,grupo_id,{'users':[(4,user_id)]}, context=context)    
#                     
#        return True
    
    def save_definition2(self,cr, uid, ids, context=None):
        
        for e in self.browse(cr,uid,ids,context): 
                         
            id = e.employee_id.id               # id of the selected evaluator 
            usr = e.employee_id.user_id.id      # user id of the selected evaluator
            evals=[]                            # employees assigned to evaluate using the wizard (list of ids)
            for l in e.evaluated_wzd_ids:
                evals.append(l.id)
            old_evaluator = e.evaluated_wzd_ids[0].evaluator_id.id   # id of the previous evaluator of the selected items
            # if the selected item is going to evaluate any employee and it has no user assigned then raise an exception
            if evals and not usr:
                raise osv.except_osv(_("Error!"), _("You must assign a user to the selected evaluator in order to set evaluator's permissions")) 
            # set the previous evaluated employees to false 
            grupo_id=self.pool.get("res.groups").search(cr,uid,[('name','=','HR Evaluator')]) 

            # replace the employees to evaluate and update the evaluator's group
            if len(evals)>0:
                self.pool.get('hr.employee').write(cr,uid,evals,{'evaluator_id':id}, context=context)
                self.pool.get("res.groups").write(cr,uid,grupo_id,{'users':[(4,usr)]}, context=context)
                
            # updates the group of the previous evaluator 
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('evaluator_id','=',old_evaluator)],context=context)
            if len(emp_ids)>0:
                self.pool.get("res.groups").write(cr,uid,grupo_id,{'users':[(3,old_evaluator)]}, context=context)
            
        return True 
    
    
    def change_evaluator_wzd(self, cr, uid, ids, context=None):    
        """ Launch a wizard to change the evaluator of a group of employees """    
        
        if context is None:
            context = {}
            user = self.pool.get('res.users').browse(cr, uid, uid)
            context.update({'lang': user.context_lang})
        
        if not ids:
            raise osv.except_osv(_("Error!"), _("You must select at least one employee to change the evaluator"))
                                       
        return { 
            'name': _('Redefinition of Evaluator'),
            'context': {'form_view_ref': 'df_hr_evaluation.df_hr_evaluation_redefine_evaluator_wzd_view_form',
                        'default_evaluated_wzd_ids':ids}, 
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df_hr_evaluation.evaluator_wzd',
            'target':'new',
        }
     
    
df_hr_evaluation_evaluator_wzd()



