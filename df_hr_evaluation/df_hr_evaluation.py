# -*- coding: utf-8 -*-
'''
Created on 18/05/2012

@author: johandra
'''
from osv import fields, osv

import time
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from dateutil import parser
from tools.translate import _
from df_hr_base.df_hr_utils import _check_unique

import logging
_logger = logging.getLogger(__name__)
 #==============================================================================
 # RE-CODING BY  fidel@hlg.desoft.cu 
 # ON feb 26, 2013 
 #==============================================================================
#===============================================================================
# HR EMPLOYEE
#===============================================================================

class hr_employee(osv.osv):
    """
    Adds employees to evaluate or evaluator employee to the employee
    """
    _inherit = "hr.employee"  
    _description = 'Employee'
    _columns = {
                'evaluated_ids':fields.one2many('hr.employee', 'evaluator_id', 'Employee to evaluate', required=False, ),
                'evaluator_id':fields.many2one('hr.employee', 'Evaluator', required=False, help="Employee's Evaluator"),
                'plan_ids':fields.many2many('hr_evaluation.plan', 'df_hr_evaluation_employee_plans', 'employee_id', 'plan_id', 'Plans'),
                'evaluation_ids':fields.one2many('hr_evaluation.evaluation', 'employee_id', 'Evaluations', required=False),
                }
   
    def _check_recursion(self, cr, uid, ids, context=None):
        """ climbs the ``self._table.parent_id`` chains for 100 levels or
        until it can't find any more parent(s)
    
        Returns true if it runs out of parents (no cycle), false if
        it can recurse 100 times without ending all chains
        """
        level = 100
        while len(ids):
            cr.execute('SELECT DISTINCT evaluator_id '\
                        'FROM '+self._table+' '\
                        'WHERE id IN %s '\
                        'AND evaluator_id IS NOT NULL',(tuple(ids),))
            ids = filter(None, map(lambda x:x[0], cr.fetchall()))
            if not level:
                return False
            level -= 1
        return True

    _constraints = [
        (_check_recursion, _('Error! You can not create recursive evaluators.'), ['evaluator_id'])
    ]     
           
hr_employee() 

#=============================================================================
#    HR EVALUATION PLAN
#=============================================================================
class hr_evaluation_plan(osv.osv):
    """
    Redefinition of the employee evaluation plan
    """
    
    _inherit = 'hr_evaluation.plan' 
    #Do not touch _name it must be same as _inherit
    #_name = 'hr_evaluation.plan' 
    _description = 'Evaluation plan' 
    _columns = {
                'model_evaluation_id': fields.many2one('df.hr.evaluation.model.evaluation', 'Evaluation model', required=True, ondelete='cascade'),
                'employee_ids':fields.many2many('hr.employee', 'df_hr_evaluation_employee_plans', 'plan_id', 'employee_id', 'Employees'),
                #TODO : import time required to get currect date
                'run_day': fields.date('Run day', required=True,),
                }
    
    _constraints = [
        (_check_unique, 'The evaluation plan name must be unique!', ['name'])
    ]    
    
    _sql_constraints = [
        ('hr_evaluation.plan_name_uniq', 'unique (name)', 'The evaluation plan name must be unique!')
    ]
    _defaults = {  
        'run_day': lambda * a: time.strftime('%Y-%m-%d'),
        }
    
    def check_evaluation_state(self, cr, uid, plan_id, employee_id,context=None): 
        """
            Validate that it have finished the previous evaluation
        """
        obj_evaluation = self.pool.get('hr_evaluation.evaluation')
        eva_ids = obj_evaluation.search(cr, uid, [('plan_id', '=', plan_id),
                                        ('employee_id', '=', employee_id),
                                        ('state', 'not in', ['cancel', 'done']), ])
        if eva_ids:
            return False
        return True
    
    def create_evaluation_function(self,cr,uid,ids, context=None):
        """
            Creation of the period and evaluations
        """
        obj_evaluation = self.pool.get('hr_evaluation.evaluation')
        for plan in self.browse(cr, uid,ids , context=context):            
            if plan.run_day: 
                #validar que se crean las evaluaciones en el dia de ejecucion o si se pasaron del dia
                if plan.run_day <= time.strftime("%Y-%m-%d"):
                    #CREAR EL PERIODO
                    period_name=""
                    #La fecha de inicio del PERIODO es la fecha de ejecucion del plan
                    period_start_date=parser.parse(plan.run_day)
                    
                    # calcular la fecha fin del PERIODO segun la duracion en meses -1 dia        
                    lapso = relativedelta(months= +int(plan.month_next),days=-1)  
                    period_end_date=parser.parse((period_start_date + lapso).strftime('%Y-%m-%d'))
                    #calcular la fecha de la proxima ejecucion del plan segun la duracion en meses
                    lapso = relativedelta(months= +int(plan.month_next),) 
                    plan_next_run=parser.parse((period_start_date + lapso).strftime('%Y-%m-%d'))
                    #crear al nombre del perido segun los meses que tenga
                    if plan.month_next==1:
                        period_name=period_start_date.strftime('%B').upper()+" /"+period_start_date.strftime('%Y')
                    else:
                        period_name=period_start_date.strftime('%B').upper()+ "-" +period_end_date.strftime('%B').upper() +"/"+ period_end_date.strftime('%Y')
                    #buscar cantidad de periodos de este plan para secuencia
                    periodo_obj=self.pool.get('hr_evaluation.plan.phase')
                    periodo_ids=periodo_obj.search(cr, uid, [('plan_id','=', plan.id)], context=context)
                    cant=len(periodo_ids)
                    #crear periodo
                    period_id=periodo_obj.create(cr, uid, {'name':period_name,
                                                 'plan_id': plan.id,
                                                 'model_evaluation_id':plan.model_evaluation_id.id,
                                                 'sequence':cant+1,
                                                 'start_date':period_start_date,
                                                 'end_date': period_end_date,
                                                 }, context=context)
                    #PERIODO CREADO!!!
                    
                    
                    # La fecha limite segun el PLAN es la fecha fin del PERIODO
                    deadline = period_end_date    
                    #por cada plan busca los inidicadores del modelo
                    indicator_ids = self.pool.get('df.hr.evaluation.model.evaluation.indicator').search(cr, uid, [('model_evaluation_id', '=', plan.model_evaluation_id.id), ('type_indicator', '=', 'calculated')])
                    for employee in plan.employee_ids:
                         if (self.check_evaluation_state(cr, uid,plan.id,employee.id)):
                             #crea la evaluacion
                             evaluation_id = obj_evaluation.create(cr, uid, {'employee_id': employee.id, 
                                                                             'plan_id': plan.id, 
                                                                             'date':deadline,
                                                                             'period_id':period_id}, context=context)
                             #por cada evaluacion crea los indicadores de la evaluacion segun el modelo
                             for indicator in indicator_ids:
                                 evaluated_indicator_id = self.pool.get('df.hr.evaluation.evaluated.indicator').create(cr, uid, {'indicator_id':indicator, 'evaluation_id':evaluation_id}, context=context)
                         else:
                             _logger.exception("Problema para crear la evaluacion de '%s'.", employee.full_name)
                         
                             
                    #ajusta plan el proximo dia de crear las evaluaciones
                    self.write(cr, uid, plan.id, {'run_day': plan_next_run.strftime('%Y-%m-%d')}, context=context)   
    
    def run_evaluation_by_plan(self, cr, uid, automatic=False, use_new_cursor=False, context=None):
        """
        Schedule task
        Creation of evaluations from plan
        """        
        self.create_evaluation_function(cr, uid, self.search(cr, uid, [], context=context))
        return True
    
    def run_this_plan(self, cr, uid, ids, context=None):
        self.create_evaluation_function(cr, uid, ids, context=None)
        return True
    
    def _check_fecha(self, cr, uid, ids, context=None): 
        for plan in self.read(cr, uid, ids, ['run_day']):         
            if plan['run_day'] and plan['run_day'] < time.strftime('%Y-%m-%d'):
                    return False
        return True
    
    _constraints = [ (_check_fecha, _('Error! The run day must be higer or equal than today.'), ['run_day'] ) ] 
    

hr_evaluation_plan()

#===============================================================================
# HR EVALUATION PERIODS (PLAN PHASES)
#===============================================================================
class hr_evaluation_plan_phase(osv.osv):
    _inherit = 'hr_evaluation.plan.phase' 
    """Periods in the evaluation"""
    
    _description = "Evaluations Periods"
    _columns = {
            #TODO : import time required to get currect date
            'start_date': fields.date('Start Date'),
            'end_date': fields.date('End Date'),
            'model_evaluation_id': fields.many2one('df.hr.evaluation.model.evaluation', 'Evaluation model', required=True, ondelete='cascade'),
           #Overwrite not needed fields
            'action': fields.selection([
                                        ('top-down','Top-Down Appraisal Requests'),
                ('bottom-up','Bottom-Up Appraisal Requests'),
                ('self','Self Appraisal Requests'),
                ('final','Final Interview')], 'Action', required=False),
            'survey_id': fields.many2one('survey','Appraisal Form',required=False),
            
            }

hr_evaluation_plan_phase()


#===============================================================================
# HR EVALUATION
#===============================================================================
class hr_evaluation(osv.osv):
    """
     Employee evaluation
    """
    _inherit = 'hr_evaluation.evaluation' 
    #Do not touch _name it must be same as _inherit
    #_name = 'hr_evaluation.evaluation'.
    
    def _function_total_evaluation_value(self, cr, uid, ids, name, args, context=None):
        """ Multi-Function
         Calculates total and rating per evaluation.
        :returns: dictionary of values total_evaluation type float and rating type many2one
        :rtype: dict"""
        
        res = {}
        for evaluation in self.browse(cr, uid, ids, context=context):
            res[evaluation.id] = {
                                    'total_evaluation': 0.0,
                                    'rating_id': False,
                                    }
            """calcular suma cada indicador evaluado """
            suma = sum([indicator.value for indicator in evaluation.evaluated_indicator_ids])
            res[evaluation.id]['total_evaluation'] = suma
            
            """Buscar los rangos del modelo """
            model = evaluation.plan_id.model_evaluation_id
            rating_obj = self.pool.get('df.hr.evaluation.model.rating')
            rating_ids = rating_obj.search(cr, uid, [('model_id', '=', model.id)])
                        
            """comparar el total de la evaluacion por cada rango del modelo """
            for rat in rating_obj.browse(cr, uid, rating_ids, context=context):
                left = str(rat.left)
                sign = str(rat.sign)
                rigth = str(rat.rigth)
                """utilizar la funcion eval() para comparar ej. 4<6 and 6<10"""
                eval_left = eval(left + sign + str(suma))
                eval_rigth = eval(str(suma) + sign + rigth)                
                """si esta entre los rangos definidos entonce se toma el id del rango  default=False"""
                if eval_left and eval_rigth:
                     res[evaluation.id]['rating_id'] = rat.id
               
        return res
    
    
    def  _evaluator_edit(self, cr, uid, ids, name, args, context=None):
        """
        Determines if the logged user is the evaluator of the employee in the evaluation
        :returns: dictionary. True or False per each evaluation ID
        :rtype: dict
        """
        res = {}
        for eval in self.browse(cr, uid, ids, context=context):
            evaluator_id = self.pool.get('hr.employee').browse(cr, uid, eval.employee_id.id, context=context).evaluator_id.id
            myuser_id = self.pool.get('hr.employee').browse(cr, uid, eval.employee_id.id, context=context).user_id.id
            if myuser_id == uid:
                res[eval.id] = False
            else:
                if evaluator_id:    
                    user_id = self.pool.get('hr.employee').browse(cr, uid, evaluator_id, context=context).user_id.id
                    if user_id == uid:
                        res[eval.id] = True
                    else:
                        res[eval.id] = False
                else:
                    res[eval.id] = False    
        return res
    
    def _user_edit(self, cr, uid, ids, name, args, context=None):
        """
        Determines if logged user is the employee of the evaluation
        :returns: dictionary. True or False per each evaluation ID
        :rtype: dict
        """
        res = {}
        for eval in self.browse(cr, uid, ids, context=context):
            res[eval.id] = uid == self.pool.get('hr.employee').browse(cr, uid, eval.employee_id.id, context=context).user_id.id
        return res

    _columns = {
            'employee_id': fields.many2one('hr.employee', "Employee", required=True, ondelete="cascade"),
            'evaluator_edit': fields.function(_evaluator_edit, method=True, type='boolean', string='Can edit'),
            'model': fields.related('plan_id', 'model_evaluation_id', 'name', type='char', string='Model', readonly=True, store=True),
            'evaluated_indicator_ids':fields.one2many('df.hr.evaluation.evaluated.indicator', 'evaluation_id', 'Evaluated indicators'),
            'total_evaluation':fields.function(_function_total_evaluation_value, string='Total evaluation', multi='total_evaluation',
                                               type="float", readonly=True, store=True),
            'rating_id': fields.function(_function_total_evaluation_value, method=True, type='many2one',
                                      obj="df.hr.evaluation.model.rating", string='Job Performance', multi='total_evaluation', store=True),
          
            'state': fields.selection([('draft', 'New'),
                                       ('progress', 'Evaluator opinion'),
                                       ('done', 'Done'),
                                       ('cancel', 'Cancelled'),
                                       ], 'State', required=True, readonly=True),
            'evaluator_id': fields.related('employee_id', 'evaluator_id', type='many2one', relation='hr.employee', string='Evaluator', store=True),
            'evaluator_user_id': fields.related('evaluator_id', 'user_id', type='many2one', relation='res.users', string='Evaluator Login', store=True),
            
            'start_date': fields.date('Creation Date', readonly=True, select=True),
            'period_id':fields.many2one('hr_evaluation.plan.phase', 'Phase', required=False),
            
            #related fields
            'departament_id': fields.related('employee_id','department_id', type='many2one', relation='hr.department', string='Department'), 
             
          #  'user_edit': fields.function(_user_edit, method=True, type='boolean', string='User edit'),
            }
    _defaults = {  
                 'progress':lambda * a: 1 * 25,
                 'rating_id':False,
                 'start_date': time.strftime('%Y-%m-%d')
                }
    
    def onchange_employee(self, cr, uid, ids, employee_id, context=None):
        """
        Filter on the onchange event the available plans for the selected employee
        :returns: dictionary with the filter as a domain for the plan_id field
        :rtype: dict
        """
        if employee_id:
            employee = self.pool.get("hr.employee").browse(cr, uid, employee_id, context)
            employee_plans = []
            """listar los planes disponibles para el empleado seleccionado relacion *2*"""
            for plan in employee.plan_ids:
                employee_plans.append(plan.id)
            """si no tiene plan asociado lanzar warning"""
            if not employee_plans:
                return {'domain':{'plan_id':"[('id','in'," + str(employee_plans) + ")]"},
                        'warning':{'title':_('No plan!'), 'message':_("Sin plan!\nDebe incluir este empleado en al menos un plan!")}
                        }
        
        return {'domain':{'plan_id':"[('id','in'," + str(employee_plans) + ")]"}}
    
    def onchange_plan(self, cr, uid, ids, plan_id, context=None):    
        """
        Fix deadline by periodicity plan on change plan event
        """
        records = self.pool.get('df.hr.evaluation.evaluated.indicator').search(cr, uid, [('evaluation_id', '=', False)])
        self.pool.get('df.hr.evaluation.evaluated.indicator').unlink(cr, uid, records, context=context)
        
        eval_ind = []
        if plan_id:
            plan = self.pool.get('hr_evaluation.plan').browse(cr, uid, plan_id, context)
            # fecha limite segun el plan
            run_day = parser.parse(plan.run_day)
            lapso = relativedelta(days= +1) 
            deadline = (run_day - lapso).strftime('%Y-%m-%d')  
            
            #Ultimo periodo del plan
            last_period=(plan.phase_ids[len(plan.phase_ids)-1].id) if plan.phase_ids else False
            return {'value':{"period_id":last_period,
                             'date':deadline}   }
        return {'value':{} }
    
    def load_evaluation_indicator(self, cr, uid, ids, context=None):
        """
        Create the evaluated indicators of the evaluation
        :rtype: boolean
        """
        records = self.pool.get('df.hr.evaluation.evaluated.indicator').search(cr, uid, [('evaluation_id', '=', False)])
        self.pool.get('df.hr.evaluation.evaluated.indicator').unlink(cr, uid, records, context=context)
        
        eval_ind = []
        for evaluation in self.browse(cr, uid, ids, context):
            plan = evaluation.plan_id
            eval_model_id = plan.model_evaluation_id.id
            indicator_ids = self.pool.get('df.hr.evaluation.model.evaluation.indicator').search(cr, uid, [('model_evaluation_id', '=', eval_model_id), ('type_indicator', '=', 'calculated')])
            for indicator in indicator_ids:
                evaluated_indicator_id = self.pool.get('df.hr.evaluation.evaluated.indicator').create(cr, uid, {'evaluation_id':evaluation.id,'indicator_id':indicator}, context=context)
                eval_ind.append(evaluated_indicator_id)
        
        return True

    def button_plan_in_progress(self, cr, uid, ids, context=None): 
        """
            Validating that the evaluation will be fulled by the employee evaluator
            :rtype: boolean
        """
        if ids[0]:    
            boss_id = self.browse(cr, uid, ids[0], context=context).evaluator_id.user_id
            if boss_id == False or boss_id == None:
                raise osv.except_osv(_('Error!'), _("You should define the evaluator for this employee."))
            if uid != boss_id.id:
                 raise osv.except_osv(_('Error!'), _("The evaluator opinion should be performed by the evaluator it self."))
            
        self.write(cr, uid, ids, {'progress': 1 * 75}, context=context)
        self.write(cr, uid, ids, {'state':'progress'}, context=context)
        return True
 
    def button_done(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'progress': 1 * 100}, context=context)
        self.write(cr, uid, ids, {'state':'done', 'date_close': time.strftime('%Y-%m-%d')}, context=context)
        return True
    
    def _check_evaluation_state(self, cr, uid, ids, context=None): 
        """Validate that it have finished the previous evaluation
        """
        for eva in self.browse(cr, uid, ids):
            eva_ids = self.search(cr, uid, [('plan_id', '=', eva.plan_id.id),
                                        ('employee_id', '=', eva.employee_id.id),
                                        ('state', 'not in', ['cancel', 'done']),
                                        ('id', '!=', ids[0]),
                                        ])
            if eva_ids:
                return False
        return True
    
    def _check_evaluation_quantity_in_period(self, cr, uid, ids,context=None):
        """ Validate that it have finished the previous evaluation
        """
        for eva in self.browse(cr, uid, ids):
            """calculo de la fecha de inicio del periodo"""
            old_run_day = parser.parse(eva.plan_id.run_day)
            lapso = relativedelta(months= +int(eva.plan_id.month_next)) 
            period_start = (old_run_day - lapso).strftime('%Y-%m-%d')
            
            eva_ids = self.search(cr, uid, [('plan_id', '=', eva.plan_id.id),
                                        ('employee_id', '=', eva.employee_id.id),
                                        ('date', '>', period_start),
                                        ('id', '!=', ids[0]),
                                        ])
            if eva_ids:
                return False
        return True
            
    _constraints = [(_check_evaluation_state, 'You must complete a previous evaluation before starting a new one.', ['field_name']),
                    (_check_evaluation_quantity_in_period, 'This employee already has an evaluation at this time.', ['field_name']), ]
    
hr_evaluation()

#===============================================================================

class df_hr_evaluation_model_evaluation(osv.osv):
    
    """
    DEFINE THE EVALUATIONS MODELS
    """
    _name = "df.hr.evaluation.model.evaluation" 
    _description = "This class is to describe definition of the evaluation models"

    
    _columns = {
        'name': fields.char("Code", size=5, required=True),
        'description': fields.char("Description", size=200, required=True, help="Description of the Evaluation Model"),
        'maximum_value': fields.float("Maximum value", required=True, help="The maximun score that can be achived within the evaluation model"),
        'observations': fields.text("Observations"),
        'value_ids':fields.one2many('df.hr.evaluation.model.evaluation.indicator', 'model_evaluation_id', 'Values'),
        'state':fields.selection([
                                  ('draft', 'Draft'),
                                  ('done', 'Approved'),
                                  ], 'State', select=True, readonly=True),       
         'rating_ids':fields.one2many('df.hr.evaluation.model.rating', 'model_id', 'Ratings', required=False),
          }
        
    _defaults = {  
        'state': 'draft',
        }

    
    def case_done(self, cr, uid, ids, context=None):
        """ Checks (before the approval) if the evaluation model has at least one indicator 
        or the sum of the max values of the indicators is equal to the max value of the evaluation model. 
        If True, then change the state of the evaluation model to 'done', 
        else displays an error message """
            
        suma = 0.0
        for model in self.browse(cr, uid, ids, context=context):            
            for indicator in model.value_ids:
                if indicator.type_indicator == 'calculated':
                    suma = suma + indicator.maximum_value   
            if len(model.value_ids) > 0 and suma == model.maximum_value:
                self.write(cr, uid, ids, {'state': 'done', }, context=context)
                return True
            elif len(model.value_ids) == 0:
                raise osv.except_osv(_("Error!"), _("The evaluation model must have at least one indicator."))
            elif suma != model.maximum_value:
                raise osv.except_osv(_("Error!"), _("This evaluation model can not be approved yet because the maximum value and the sum of indicators must be the same."))

        return False

    
    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.name + '-' + obj.description or False))
        return res

    def case_distribution(self, cr, uid, ids, context=None):
        """
        uniform distribution for each  indicator value 
        """
        if ids:
            eval_indicator_obj = self.pool.get('df.hr.evaluation.model.evaluation.indicator')
            eval_indicator_ids = eval_indicator_obj.search(cr, uid, [('model_evaluation_id', '=', ids[0]), ('type_indicator', '=', 'calculated')], context=context)
            
            eva_model = self.browse(cr, uid, ids[0], context=context)
            if len(eval_indicator_ids):
                uniform_val = eva_model.maximum_value / len(eval_indicator_ids)
                
                for indicator in eval_indicator_ids:
                    eval_indicator_obj.write(cr, uid, indicator, {'maximum_value' : uniform_val}, context=context)
                
            return {
                    'value': {}
                    }   
        return {
                'value': {'value_ids':False}
                }
        
#    def _check_maximum_value(self, cr, uid, ids, context=None):
#        suma = 0.0
#        for model in self.browse(cr, uid, ids, context=context):            
#            for indicator in model.value_ids:
#                if indicator.type_indicator == 'calculated':
#                    suma = suma + indicator.maximum_value   
#            if len(model.value_ids) == 0 or suma == model.maximum_value:
#                 return True
#        return False

    _constraints = [
           # (_check_maximum_value, 'The evaluation model maximum value and the sum of indicators must be the same.', ['maximum_value']),
            (_check_unique, 'The Code must be unique !', ['name'])
    ]

    _sql_constraints = [
                         ('name_uniq', 'unique (name)', 'The Code must be unique !'),
                       ]
     
df_hr_evaluation_model_evaluation()
#===============================================================================
# Rating 
#===============================================================================
class df_hr_evaluation_model_rating(osv.osv):
    _name = 'df.hr.evaluation.model.rating'
    _description = 'Evaluation model rating'
    _order = 'rigth'
    _columns = {
            'model_id':fields.many2one('df.hr.evaluation.model.evaluation', 'Model', required=False),
            'name':fields.char('Name', size=64, required=True, readonly=False),
            'left': fields.float('Left', digits=(2, 2)),
            'sign': fields.selection([('>=', '>='), ('<=', '<=')], 'Sign', required=True),
            'rigth': fields.float('Rigth', digits=(2, 2)),
            
#            'evaluation_ids':fields.one2many('hr_evaluation.evaluation', 'rating_id', 'Evaluation', required=False),
            
            }


df_hr_evaluation_model_rating()

#===============================================================================

class df_hr_evaluation_model_evaluation_indicator(osv.osv):    
    """
    INDICATOR INSIDE THE EVALUATION MODEL
    """
    
    _name = "df.hr.evaluation.model.evaluation.indicator"   
    _description = "This class is to describe model evaluation indicator" 
    _order = 'full_code asc'
    
    def _function_value(self, cr, uid, ids, name, args, context=None):
        res = {}
        for indicator in self.browse(cr, uid, ids, context=context):
            if indicator.type_indicator == 'calculated':
                res[indicator.id] = indicator.maximum_value
            if indicator.type_indicator == 'resume':
                eval_indicator_obj = self.pool.get('df.hr.evaluation.model.evaluation.indicator')
                child_ids = eval_indicator_obj.search(cr, uid, [('parent_id', '=', indicator.id)], context=context)
                suma = sum([child.maximum_value for child in eval_indicator_obj.browse(cr, uid, child_ids, context=context)])
                              
                res[indicator.id] = suma
        return res

        
        
    def _full_code_function(self, cr, uid, ids, name, args, context=None):
        res = {}
        for indicator in self.browse(cr, uid, ids, context=context):
            if indicator.parent_id:
                res[indicator.id] = str(indicator.parent_id.full_code) + "-" + indicator.name
            else:
                res[indicator.id] = indicator.name
        return res
    
    _columns = {
        'model_evaluation_id': fields.many2one('df.hr.evaluation.model.evaluation', 'Evaluation model', ondelete="cascade"),
        'name': fields.char("Code", size=5, required=True),
        'full_code': fields.function(_full_code_function, method=True, type='char', string='Full code', store=True),
        'description': fields.char("Description", size=200, required=True),
        'parent_id': fields.many2one('df.hr.evaluation.model.evaluation.indicator', 'Parent indicator', help="If the inicator belongs to a parent resume indicator, then you can set it here"),
#        'child_ids':fields.one2many('df.hr.evaluation.model.evaluation.indicator','parent_id','Child indicator'),
        
        'maximum_value': fields.float("Maximum value", group_operator="avg", help="Maximum value that can be acchived for this indicator"),
        'critical_value': fields.float("Critical value", help="Value below which the score optained at the current indicator can be considered as too poor or too low."),
#        'function_value': fields.function(_function_value, method=True, type='float', string='function value'),      
        
        'type_indicator': fields.selection([('calculated', 'Calculated'), ('resume', 'Resume')], 'Type of indicator', required=True, help="Set to 'Resume' in case it is the parent of e group of indicators otherwise set to 'Calculated'."),
        'data_type': fields.selection([('continual', 'Continual'), ('discrete', 'Discrete'), ('ordinal', 'Ordinal'), ], 'Datatype', help="Type of values used for the indicator"),
        'observations_indicator': fields.text("Observations indicator",),

        'domain_id': fields.many2one('df.hr.evaluation.ordinal.domain', 'Domain',),
        'ordinal_ids':fields.one2many('df.hr.evaluation.ordinal.value.indicator', 'indicator_id', 'Values'),
        }   
     
    _defaults = {
                 'model_evaluation_id' : lambda self, cr, uid, context : context['model_evaluation_id'] if context and 'model_evaluation_id' in context else None,
                 'type_indicator':'calculated'
                 } 
        
    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.full_code + '-' + obj.description or False))
        return res
    
    def _check_maximum_value(self, cr, uid, ids, context=None):
        reads = self.browse(cr, uid, ids, None)
        for record in reads:
            if (record.maximum_value < 0) or (record.maximum_value > record.model_evaluation_id.maximum_value) :
                return False
        return True

    
    _constraints = [
                      (_check_maximum_value, 'The maximum value of the sum of indicators can not be greater than the maximum value of the evaluation model or negative ', ['maximum_value']),
                      ]      
     
df_hr_evaluation_model_evaluation_indicator() 

#===============================================================================

class df_hr_evaluation_evaluated_indicator(osv.osv):
    """
    EVALUATED INDICATOR IN THE EVALUATION 
    """
    _name = "df.hr.evaluation.evaluated.indicator"
    _description = "This class is to show the indicators evaluated" 
    
       
    def onchange_value(self, cr, uid, ids, value_combo, context=None):
        if value_combo:
            res = {}
            ordinal = self.pool.get('df.hr.evaluation.ordinal.value.indicator').browse(cr, uid, value_combo, context)
            name = str(ordinal.domain_value_id.name)
            res['value_char'] = name
            res['value'] = ordinal.value
            return {'value':res}
        
        return {'value':{'value_float':False}}
            
    def onchange_value_float(self, cr, uid, ids, value_float, context=None):
        if value_float and value_float <= self.browse(cr, uid, ids[0], context).max_value:
            res = {}
            res['value_char'] = str(value_float)
            res['value'] = value_float
            return {'value':res}  
        return {'value':    {'value_float':False},
                'warning':  {'title':'Error!',
                             'message':_('Error!\n El valor es mayor que el requerido.')
                           }#'message':_('Error!\n The value is higer than required.')
                }
        

    def  _value_percent_function(self, cr, uid, ids, name, args, context=None):
         res = {}
         for indicator in self.browse(cr, uid, ids, context=context):
             if indicator.max_value:
                 res[indicator.id] = indicator.value * 100 / indicator.max_value
             else:
                 res[indicator.id] = 0
         return res 
             

    _columns = {
                'evaluation_id':fields.many2one('hr_evaluation.evaluation', 'Evaluation', ondelete="cascade"),
                'indicator_id':fields.many2one('df.hr.evaluation.model.evaluation.indicator', "Indicator"),
                'data_type':fields.related('indicator_id', 'data_type', type="char", readonly=True, store=False),
                'indicator_observation': fields.text("Indicator observations"),
                                            #valor maximo permitido en el indicador
                'max_value': fields.related('indicator_id', 'maximum_value', type='float', relation='df.hr.evaluation.model.evaluation.indicator', string='Max Value', readonly=True, store=True),
                'value_float':fields.float("Float Value"), # valor float del indicador para introducir el dato           
                'value_combo':fields.many2one('df.hr.evaluation.ordinal.value.indicator', 'Ordinal Value '), # valor ordinal del indicador para introducir el dato  
                'value_char': fields.char('Char Value', size=50), # valor del indicador para mostrar en el treee
                'value': fields.float('Value'), # valor del indicador para calcular
                'value_percent': fields.function(_value_percent_function, method=True, type='float', string='Percent', store=True),
                }
    _defaults = {

                }

df_hr_evaluation_evaluated_indicator()

#===============================================================================
#         END re-coding
#===============================================================================


class df_hr_evaluation_ordinal_domain(osv.osv):
    _name = "df.hr.evaluation.ordinal.domain"
    _description = "This class is to describe ordinal domains"
    _columns = {
        'name': fields.char("Code", size=4, required=True),
        'description': fields.char("Description", size=500, required=True),
        'value_ids':fields.one2many('df.hr.evaluation.domain.value', 'domain_id', 'Values'),
        
    }
    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.name + '-' + obj.description or False))
        return res

    _constraints = [
        (_check_unique, 'The Code must be unique !', ['name'])
    ]
    
    _sql_constraints = [
                         ('name_uniq', 'unique (name)', 'The Code must be unique !'),
                       ]
     
df_hr_evaluation_ordinal_domain()

class df_hr_evaluation_domain_value(osv.osv):
    _name = "df.hr.evaluation.domain.value" 
    _description = "This class is to show ordinal values domains"
    _columns = {
        'name': fields.char("Description", size=100, required=True),
        'domain_id': fields.many2one('df.hr.evaluation.ordinal.domain', 'Domain', ondelete='cascade', required=True)        
    }     
df_hr_evaluation_domain_value()
 

class df_hr_evaluation_ordinal_value_indicator(osv.osv):
    _name = "df.hr.evaluation.ordinal.value.indicator"   
    _rec_name = "domain_name"   
    _description = "This class is to show ordinal domain indicator" 
    _columns = {
        'value': fields.float("Value",),
        'domain_value_id': fields.many2one('df.hr.evaluation.domain.value', 'Ordinal value',),
        'domain_id': fields.related('domain_value_id', 'domain_id', type='many2one', relation="df.hr.evaluation.ordinal.domain", string="Domain", readonly=True),
        'domain_name': fields.related('domain_value_id', 'name', type='char', readonly=True, store=False),
        'indicator_id': fields.many2one('df.hr.evaluation.model.evaluation.indicator', 'Indicator', ondelete='cascade'),
    }   
    
df_hr_evaluation_ordinal_value_indicator()   

#===============================================================================
# 
# 
#===============================================================================


 



  
