# -*- coding: utf-8 -*-
from osv import fields, osv
import time
from datetime import datetime, timedelta
from tools.translate import _
from df_hr_base.df_hr_utils import _check_unique

class df_hr_trained_evaluation_domain(osv.osv):
    """Domain training evaluation, for example Excellent."""

    _name = "df.hr.trained.evaluation.domain"
    _description = "Domain training evaluation"
    _columns = {
        'name': fields.char("Name", size=50, required=True)
    }

    _constraints = [
        (_check_unique, 'The name must be unique!', ['name'])
    ]

    _sql_constraints = [
                         ('name_uniq', 'unique (name)', 'The name must be unique!'),
                       ]
df_hr_trained_evaluation_domain()

class df_hr_classifier_training_stage(osv.osv):
    """Stages belonging to job training plan, for example General preparation."""

    _name = "df.hr.classifier.training.stage"
    _description = "Training stage"
    _columns = {
           'code': fields.char('Code', size=32,invisible=True),
           'is_domain': fields.boolean('Is Domain',invisible=True),
           'name': fields.char('Stage', size=128, required=True,translate=True),
           }

    def _check_code(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('code',))


    _constraints = [
        (_check_unique, 'The name must be unique!', ['name']),
        (_check_code, 'The code must be unique!', ['code'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)','Stage must be unique!'),
        ('code_uniq', 'unique(code)', 'The code must be unique!')
    ]

    def unlink(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['is_domain'], context=context)
        for record in reads:
            code = record['is_domain']
            if code:
                raise osv.except_osv(_('Error'),_('You can not delete this stage because belongs to the domain\'s application!'))
        return super(df_hr_classifier_training_stage, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, vals,context=None):
        reads = self.read(cr, uid, ids, ['is_domain'], context=context)
        for record in reads:
            code = record['is_domain']
            if code:
                raise osv.except_osv(_('Error'), _('You can not modify this stage because belongs to the domain\'s application!'))
        return super(df_hr_classifier_training_stage, self).write(cr, uid, ids, vals,context=context)
df_hr_classifier_training_stage()

class df_hr_trained_task(osv.osv):
    """Tasks to be performed by trained on every stage of the training plan"""

    _name = "df.hr.trained.task"
    _description = "Trained task"

    _columns = {
            'stage_task_id':fields.many2one('df.hr.trained.stage.objective.task','Trained stage task',ondelete="cascade"),
            'name':fields.text('Task', required=True),
            'start_date':fields.date('Start date', required=True),
            'end_date':fields.date('End date', required=True)
               }
df_hr_trained_task()

class df_hr_trained_objective(osv.osv):
    """Objectives to accomplish by trained on every stage of the training plan"""

    _name = "df.hr.trained.objective"
    _description = "Trained objective"
    _columns = {
                'name':fields.text('Objective', required=True),
               }
df_hr_trained_objective()

class df_hr_evaluated_trained_objective(osv.osv):
    """Evaluation of objectives to accomplish"""

    _name = "df.hr.evaluated.trained.objective"
    _description = "Evaluated objective"
    _rec_name="objective_id"

    _columns = {
            'objective_id':fields.many2one('df.hr.trained.objective','Objective',ondelete="cascade"),
            'stage_id':fields.many2one('df.hr.classifier.training.stage','Stage'),
            'stage':fields.related('stage_id','name',type='char',string='Stage',readonly=True,store=False),
            'objective':fields.related('objective_id','name',type='text',string='Objective',readonly=True,store=False),
            'result':fields.text('Results'),
            'evaluation_domain_id':fields.many2one('df.hr.trained.evaluation.domain','Evaluation'),
            'trained_evaluation_id':fields.many2one('df.hr.trained.evaluation','Trained evaluations',ondelete="cascade")
               }

    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.objective_id.name or False))
        return res

df_hr_evaluated_trained_objective()

class df_hr_trained_stage_objective_task(osv.osv):
    """Here defined tasks and objectives to accomplish by the trained at each stage"""

    _name = "df.hr.trained.stage.objective.task"
    _description = "Trained stage objective and task"
    _rec_name="training_plan_id"

    _columns = {
            'training_plan_id':fields.many2one('df.hr.job.training.plan','Job training plan',ondelete="cascade"),
            'stage_id':fields.many2one('df.hr.classifier.training.stage', 'Stage', required=True, ondelete="cascade"),
            'objective_ids':fields.many2many('df.hr.trained.objective','df_hr_stage_objective','trained_stage_id','objective_id', 'Objectives', required=True),
            'task_ids':fields.one2many('df.hr.trained.task','stage_task_id', 'Tasks')
                }

df_hr_trained_stage_objective_task()

class df_hr_job_training_plan(osv.osv):
    """Job training individual plan. Describe the main elements of trained and organized
    tasks and objectives to accomplish at each stage of training."""

    _name = "df.hr.job.training.plan"
    _description = "Job training individual plan"
    _rec_name='employee_id'

    def _employees_function(self, cr, uid, ids, field, arg, context=None):
        res=[]
        res = [train.employee_id.id for train in self.browse(cr, uid, self.search(cr,uid,[]))]
        emp=self.pool.get('hr.employee')
        emps=emp.browse(cr,uid,emp.search(cr,uid,[]))
        for e in emps:
            if e.user_id and e.user_id.id == uid:
                res.append(e.id)
                continue
            if e.contract_id:
                if e.contract_id.type_id:
                    if e.contract_id.type_id.code != '2':
                        res.append(e.id)
                        continue
                    else:
                        if e.coach_id and e.coach_id.user_id:
                            if e.coach_id.user_id.id==uid:
                                continue
                        if e.contract_id.department_id and e.contract_id.department_id.manager_id and e.contract_id.department_id.manager_id.user_id:
                            if e.contract_id.department_id.manager_id.user_id.id==uid:
                                continue
            res.append(e.id)
        if not ids:
            return str(res)
        else:
            res.remove(self.read(cr,uid,ids[0],['employee_id'])['employee_id'][0])
            return dict((var_id, str(res)) for var_id in ids)

    def _responsible_function(self, cr, uid, ids, field, arg, context=None):
        res=[]
        emp=self.pool.get('hr.employee')
        emps=emp.browse(cr,uid,emp.search(cr,uid,[]))
        for e in emps:
            if e.contract_id:
                if e.contract_id.type_id:
                    if e.contract_id.type_id.code != '2':
                        res.append(e.id)
        if not ids:
            return str(res)
        else:
            return dict((var_id, str(res)) for var_id in ids)


    def onchange_employee(self,cr, uid, ids, employee, context=None):
        coach=self.pool.get('hr.employee').read(cr,uid,employee,['coach_id'])
        obj_contract = self.pool.get('hr.contract')
        contract_ids = obj_contract.search(cr, uid, [('employee_id', '=',employee), ('reference_contract', '=', True), ('state', '=', 'approved')])
        read={'specialty_id':False,'approved_by':False,'department_id':False}
        if contract_ids:
            reads = self.pool.get('hr.contract').read(cr,uid,contract_ids,['department_id'])
            read['department_id'] = reads[0]['department_id'][0]
            dep_chief = self.pool.get('hr.department').read(cr,uid,reads[0]['department_id'][0],['manager_id'])
            read['approved_by'] = dep_chief['manager_id']
        obj = self.pool.get('df.hr.employee.profession')
        profession_ids = obj.search(cr, uid, [('employee_id', '=', employee), ('base_title', '=', True)], context=context)
        if profession_ids:
            read['specialty_id']=obj.read(cr,uid,profession_ids[0],['academic_title_id'])['academic_title_id']

        return {'value':{'tutor_id':coach['coach_id'],
                         'approved_by':read['approved_by'],
                         'specialty_id':read['specialty_id'],
                         'department_id':read['department_id']}}

    def onchange_date(self,cr, uid, ids,start_date,context=None):
        if start_date:
            start_date=datetime.strptime(start_date, "%Y-%m-%d")
            year=start_date.year
            month=start_date.month+6
            day=start_date.day
            if month>12:
                month-=12
                year+=1
            if day>28:
                if month in [4,6,9,11] and day==31:
                    start_date = datetime(year,month,30)
                elif month==2:
                    start_date = datetime(year,3,1)-timedelta(days=1)
                else: start_date = datetime(year,month,day)
            else: start_date = datetime(year,month,day)
            start_date-=timedelta(days=1)

            return {'value':{'end_date':str(start_date.date())}}

    def _validate_stage_objectives(self, cr, uid,ids,context=None):
        records = self.read(cr, uid, ids,['stage_objective_task_ids',], None)
        codes=['1','2','3','4']
        for record in records:
            if record['stage_objective_task_ids']:
                for stage in record['stage_objective_task_ids']:
                    stage_id=self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,stage,['stage_id'])['stage_id'][0]
                    code=self.pool.get('df.hr.classifier.training.stage').read(cr,uid,stage_id,['code'])['code']
                    cont=0
                    if code and code in codes:
                        objective_ids=self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,stage,['objective_ids'])['objective_ids']
                        if objective_ids:
                            codes.remove(code)
                if codes.__len__()>0:
                    return False
            else:
                return False
        return True

    def _validate_stage_objectives_tasks(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['stage_objective_task_ids'])
        for record in records:
            if record['stage_objective_task_ids']:
                stage_ids=[]
                for stage in record['stage_objective_task_ids']:
                    if stage_ids.count(self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,stage,['stage_id'])['stage_id'][0])>0:
                        return False
                    stage_ids.append(self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,stage,['stage_id'])['stage_id'][0])
        return True

    def _validate_date_range(self, cr, uid,ids,context=None):
        records = self.read(cr, uid, ids,['start_date','end_date',], None)
        for record in records:
            end_date=datetime.strptime(record['end_date'], "%Y-%m-%d")
            start_date=datetime.strptime(record['start_date'], "%Y-%m-%d")
            year=start_date.year
            month=start_date.month+6
            day=start_date.day
            if month>12:
                month-=12
                year+=1
            if day>28:
                if month in [4,6,9,11] and day==31:
                    start_date = datetime(year,month,30)
                elif month==2:
                    start_date = datetime(year,3,1)-timedelta(days=1)
                else: start_date = datetime(year,month,day)
            else: start_date = datetime(year,month,day)
            start_date-=timedelta(days=1)
            if end_date < start_date:
                return False
        return True

    def _validate_date_tasks(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['stage_objective_task_ids','start_date','end_date'])
        for record in records:
            if record['stage_objective_task_ids']:
                for stage in record['stage_objective_task_ids']:
                    task_ids=self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,stage,['task_ids'])['task_ids']
                    for task in task_ids:
                        dates = self.pool.get('df.hr.trained.task').read(cr,uid,task,['start_date','end_date'])
                        if dates['start_date']<record['start_date'] or dates['end_date']>record['end_date']:
                            return False
        return True

    _columns = {
            'employee_id': fields.many2one('hr.employee', 'Employee', required=True, ondelete="cascade"),
            'department_id': fields.many2one('hr.department', 'Work area'),
            'tutor_id': fields.many2one('hr.employee', 'Tutor'),
            'responsible_id': fields.many2one('hr.employee','Responsible'),
            'start_date':fields.date('Start date', required=True),
            'end_date':fields.date('End date', required=True),
            'specialty_id': fields.many2one('df.hr.classifier.academic.title', 'Specialty'),
            'position_id':fields.many2one('df.hr.position', 'Job for preparing', required=True),
            'stage_objective_task_ids':fields.one2many('df.hr.trained.stage.objective.task','training_plan_id', 'Stage objectives and tasks'),
            'employee_function':fields.function(_employees_function,method='True',type='char'),
            'responsible_function':fields.function(_responsible_function,method='True',type='char'),
            'approved_by': fields.many2one('hr.employee','Approved by', help="The manager of the department to which is assigned the trained is responsible to approve the plan."),
            'states': fields.selection([('created','Created'),('modified','Modified'),('approved','Approved')],string='State'),
            'flag_button': fields.boolean('Flat Button Approved')
            }

    _defaults ={
                'employee_function': lambda self, cr, uid, context:self._employees_function(cr, uid, None, None, None, context),
                'responsible_function': lambda self, cr, uid, context:self._responsible_function(cr, uid, None, None, None, context),
                'states':'created',
                'flag_button':True,
                'start_date': lambda *a: time.strftime("%Y-%m-%d")
               }

    _constraints = [(_validate_date_range, 'The duration of the plan should not be less than six months.', []),
                    (_validate_stage_objectives,'You must assign objectives for the stages:Presentation and initial orientation,General preparation,Specific preparation and Final evaluation.', []),
                    (_validate_stage_objectives_tasks, 'In stage objectives and tasks can only be an entry for each stage.', []),
                    (_validate_date_tasks, 'In stage tasks the date rank should be in the duration rank of the plan.', []),
                   ]

    def create(self, cr, uid, vals,context=None):
        vals['states'] = 'created'
        vals['flag_button'] = False
        return super(df_hr_job_training_plan, self).create(cr, uid ,vals, context=context)

    def write(self, cr, uid, ids, vals,context=None):
        if 'button' not in vals:
            employee=self.read(cr,uid,ids[0],['employee_id'])
            if 'employee_id' in vals and employee['employee_id'][0] != vals['employee_id']:
                raise osv.except_osv(_('Error'),_('You can not change the employee for this plan.'))
            state = self.read(cr,uid,ids,['states'])[0]['states']
            if state == 'approved':
                vals['states'] = 'modified'
        else:
             vals.pop('button')
        if 'tutor_id' in vals:
            vals.pop('tutor_id')
        if 'approved_by'in vals:
            vals.pop('approved_by')
        if 'specialty_id' in vals:
            vals.pop('specialty_id')
        return super(df_hr_job_training_plan, self).write(cr, uid, ids,vals, context=context)

    def unlink(self, cr, uid, ids,context=None):
        if ids:
            group_ids = self.pool.get('res.users').read(cr,uid,uid,['groups_id'])['groups_id']
            group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
            if not group_tutor or not group_tutor[0] in group_ids:
                raise osv.except_osv(_('Error'),_('You don\'t have permission to remove this plan.'))

        for id in ids:
            employee_id=self.read(cr,uid,id,['employee_id'])['employee_id'][0]
            list=self.pool.get('df.hr.trained.evaluation').search(cr,uid,[('employee_id','=',employee_id)])
            self.pool.get('df.hr.trained.evaluation').unlink(cr,uid,list, context=context)
        return super(df_hr_job_training_plan, self).unlink(cr, uid ,ids, context=context)

    def approve_plan(self, cr, uid, ids, *args):
        '''
           This function approve the job training plan after validating security rules.
        '''
        user_id=False
        if self.read(cr,uid,ids,['approved_by'])[0]['approved_by']:
            id = self.read(cr,uid,ids,['approved_by'])[0]['approved_by'][0]
            employee=self.pool.get('hr.employee').browse(cr,uid,id)
            if employee.resource_id:
                if employee.resource_id.user_id:
                    user_id = employee.resource_id.user_id.id
        else:
            raise osv.except_osv(_('Error'),_('You must assign a manager to the department to which belongs the trained.'))
        if user_id != uid:
            raise osv.except_osv(_('Error'),_('You don\'t have permission to approve this plan.'))
        else:
            return self.write(cr, uid, ids, {'states' : 'approved','button':True})

    def modify_plan(self, cr, uid, ids, *args):
        '''
           This function changes the state to modified on the job training plan after validating security rules.
        '''
        user_id=False
        if self.read(cr,uid,ids,['approved_by'])[0]['approved_by']:
            id = self.read(cr,uid,ids,['approved_by'])[0]['approved_by'][0]
            employee=self.pool.get('hr.employee').browse(cr,uid,id)
            if employee.resource_id:
                if employee.resource_id.user_id:
                    user_id = employee.resource_id.user_id.id
        else:
            raise osv.except_osv(_('Error'),_('You must assign a manager to the department to which belongs the trained.'))
        if user_id != uid:
            raise osv.except_osv(_('Error'),_('You don\'t have permission to change the state of this plan to modified.'))
        else:
            return self.write(cr, uid, ids, {'states' : 'modified','button':True})

    def plan_print(self, cr, uid, ids, context=None):
        '''
           This function prints the job training plan report.
        '''
        if context is None:
            context = {}
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'job.training.plan',
            'datas': {
                'model':'df.hr.job.training.plan',
                'id': ids and ids[0] or False,
                'ids': ids and ids or []
            },
            'report_rml': 'addons/df_hr_job_training/report/df_hr_job_training_plan.rml',
            'context' : context,
            'nodestroy':True,
        }

    def fields_view_get(self, cr, uid,view_id=None, view_type='tree', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type == 'tree' or view_type == 'form':
            group_ids = self.pool.get('res.users').read(cr,uid,uid,['groups_id'])['groups_id']
            group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
            if group_tutor and group_tutor[0] in group_ids:
                context['show_button'] = True
        return super(df_hr_job_training_plan, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
df_hr_job_training_plan()

class df_hr_trained_evaluation(osv.osv):
    _name = "df.hr.trained.evaluation"
    _description = "Trained evaluation"
    _rec_name = 'employee_id'

    def _employees_function(self, cr, uid, ids, field, arg, context=None):
        res=[]
        emp=self.pool.get('hr.employee')
        emps=emp.browse(cr,uid,emp.search(cr,uid,[]))
        for e in emps:
            if e.user_id and e.user_id.id == uid:
                res.append(e.id)
                continue
            if not self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',e.id),('states','=','approved')]):
                res.append(e.id)
                continue
            if e.contract_id:
                if e.contract_id.type_id:
                    if e.contract_id.type_id.code != '2':
                        res.append(e.id)
                    else:
                        if e.coach_id and e.coach_id.user_id:
                            if e.coach_id.user_id.id==uid:
                                continue
                        if e.contract_id.department_id and e.contract_id.department_id.manager_id and e.contract_id.department_id.manager_id.user_id:
                            if e.contract_id.department_id.manager_id.user_id.id==uid:
                                continue
            res.append(e.id)
        if ids:
            return dict((var_id, str(res)) for var_id in ids)
        return str(res)

    def _stages_function(self, cr, uid, ids, field, arg, context=None):
        res=[]
        if ids:
            employee=self.read(cr,uid,ids[0],['employee_id'])['employee_id'][0]
            if employee:
                    plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee),('states','=','approved')])
                    if plan:
                            stage_objectives=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['stage_objective_task_ids'])
                            if stage_objectives['stage_objective_task_ids']:
                                    for obj in stage_objectives['stage_objective_task_ids']:
                                        if res.count(self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,obj,['stage_id'])['stage_id'][0])==0:
                                            res.append(self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,obj,['stage_id'])['stage_id'][0])
            return dict((var_id, str(res)) for var_id in ids)
        return str(res)

    def _trained_function(self, cr, uid, ids, field, arg, context=None):
        if ids:
            evaluations=self.browse(cr,uid,ids)
            for evaluation in evaluations:
                employee_id=self.pool.get('hr.employee').browse(cr,uid,evaluation.employee_id.id)
                if employee_id.user_id and employee_id.user_id.id==uid:
                    return dict((var_id, True) for var_id in ids)
            return dict((var_id, False) for var_id in ids)
        return False

    def employee_plan_stages(self,cr,uid,employee):
        stages=[]
        if employee:
            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee),('states','=','approved')])
            if plan:
                stage_objectives=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['stage_objective_task_ids'])
                if stage_objectives['stage_objective_task_ids']:
                        for obj in stage_objectives['stage_objective_task_ids']:
                            if stages.count(self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,obj,['stage_id'])['stage_id'][0])==0:
                                stages.append(self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,obj,['stage_id'])['stage_id'][0])
        return stages

    def onchange_employee(self,cr, uid, ids,employee,context=None):
        reads={}
        read={'approved_by':False,'specialty_id':False,'job_id':False,'position_id':False,'department_id':False}
        stages=[]
        if employee:
            stages = self.employee_plan_stages(cr,uid,employee)
            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee),('states','=','approved')])

            obj_contract = self.pool.get('hr.contract')
            contract_ids = obj_contract.search(cr, uid, [('employee_id', '=',employee), ('reference_contract', '=', True), ('state', '=', 'approved')])
            if contract_ids:
                reads = self.pool.get('hr.contract').read(cr,uid,contract_ids,['department_id'])
            obj = self.pool.get('df.hr.employee.profession')
            profession_ids = obj.search(cr, uid, [('employee_id', '=', employee), ('base_title', '=', True)], context=context)
            if profession_ids:
                read['specialty_id']=obj.read(cr,uid,profession_ids[0],['academic_title_id'])['academic_title_id']

            dep_chief = self.pool.get('hr.department').read(cr,uid,reads[0]['department_id'][0],['manager_id'])
            read['approved_by'] = dep_chief['manager_id']

            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee),('states','=','approved')])
            read['position_id']=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['position_id'])['position_id'][0]
            read['department_id']=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['department_id'])['department_id'][0]

        return {'value':{'objective_ids':[],'position_id':read['position_id'],
                         'specialty_id':read['specialty_id'],'evaluation_stage_id':False,
                         'end_stage':False,'department_id':read['department_id'],'approved_by':read['approved_by'],
                         'stage_ids':[],'stage_function':str(stages),'since_date': '','until_date': ''}}

    def onchange_stages(self,cr, uid, ids,employee,stage,objective, context=None):
        eval_obj=[]
        if employee and stage[0][2]:
            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee),('states','=','approved')])
            if plan:
                stage_objectives=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['stage_objective_task_ids'])
                if stage_objectives['stage_objective_task_ids']:
                    stages=self.pool.get('df.hr.trained.stage.objective.task').search(cr,uid,[('id','in',stage_objectives['stage_objective_task_ids']),('stage_id','in',stage[0][2])])
                    if stages:
                        for stage in stages:
                            stage_id = self.pool.get('df.hr.trained.stage.objective.task').browse(cr,uid,stage)
                            objectives=self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,stage,['objective_ids'])
                            for obj in objectives['objective_ids']:
                                flag=True
                                for o in objective:
                                    obj_id=self.pool.get('df.hr.evaluated.trained.objective').browse(cr,uid,o[1])
                                    if obj_id.stage_id.id == stage_id.stage_id.id:
                                        flag=False
                                        if obj == obj_id.objective_id.id:
                                            eval_obj.append(o[1])
                                            break
                                if flag:
                                    eval_id=self.pool.get('df.hr.evaluated.trained.objective').create(cr, uid, {
                                                        'objective_id':obj,
                                                        'stage_id':stage_id.stage_id.id},context)
                                    eval_obj.append(int(eval_id))
        for obj in objective:
            if obj[1] not in eval_obj:
                self.pool.get('df.hr.evaluated.trained.objective').unlink(cr, uid, obj[1],context)
        return {'value':{'objective_ids':eval_obj}}

    def onchange_objective(self,cr, uid, ids, objectives, context=None):
        res=[]
        for objective in objectives:
            if objective[2]!=False:
                self.pool.get('df.hr.evaluated.trained.objective').write(cr, uid,[objective[1]], objective[2], context)
            if objective[0]!=2:
                res.append(objective[1])
            else: self.pool.get('df.hr.evaluated.trained.objective').unlink(cr, uid, objective[1],context)
        return {'value':{'objective_ids':res}}

    def onchange_stage(self,cr, uid, ids, stage_id, stage_ids, ended_stage_id, employee_id, since_date,context=None):
        if stage_id and employee_id:
            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee_id),('states','=','approved')])
            if plan:
                stage = self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,stage_id)
                if stage.code=="4":
                    res=[]
                    start_date=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['start_date'])['start_date']
                    end_date=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['end_date'])['end_date']
                    stage_objectives=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['stage_objective_task_ids'])
                    if stage_objectives['stage_objective_task_ids']:
                            for obj in stage_objectives['stage_objective_task_ids']:
                                stage_plan = self.pool.get('df.hr.trained.stage.objective.task').read(cr,uid,obj,['stage_id'])['stage_id'][0]
                                if res.count(stage_plan)==0:
                                    res.append(stage_plan)
                    return {'value':{'stage_ids':res,'since_date':start_date,'until_date':end_date,'evaluation_stage_code':stage.code},
                            'domain':{'stage_ids':"[('id','in',eval(stage_function))]",'ended_stage_id':"[('id','in',eval(stage_function))]"}
                            }
                else:
                    list=[]
                    if stage_ids and stage_ids[0] and stage_ids[0][2]:
                        list=stage_ids[0][2]
                        for read in list:
                            if self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,read).code=='4':
                                list.remove(read)
                                break
                    stages = self.employee_plan_stages(cr,uid,employee_id)
                    for read in stages:
                        if self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,read).code=='4':
                            stages.remove(read)
                            break
                    if ended_stage_id and self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,ended_stage_id).code=='4':
                        ended_stage_id = False
                    to_return =  self.onchange_date(cr, uid, ids, since_date, employee_id, stage_id, context)
                    return {'value':{'stage_ids':list,'ended_stage_id':ended_stage_id,'evaluation_stage_code':stage.code,'until_date':to_return['value']['until_date']},
                            'domain':{'stage_ids':"[('id','in',"+str(stages)+")]",'ended_stage_id':"[('id','in',"+str(stages)+")]"}
                           }
        return False

    def onchange_end_stage(self,cr, uid, ids, end_stage, context=None):
        if not end_stage:
            return {'value':{'stage_result':'','ended_stage_id':False}}
        return False

    def onchange_date(self,cr, uid, ids, since_date, employee_id, stage_id, context=None):
        if employee_id and since_date:
            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',employee_id),('states','=','approved')])
            if plan:
                end_date = datetime.strptime(self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['end_date'])['end_date'], "%Y-%m-%d")
                if stage_id:
                    stage = self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,stage_id)
                    if stage.code=="4":
                        return {'value':{'until_date':str(end_date.date())}}
                start_date=datetime.strptime(since_date, "%Y-%m-%d")
                year=start_date.year
                month=start_date.month+3
                day=start_date.day
                if month>12:
                    month-=12
                    year+=1
                if day>28:
                    if month in [4,6,9,11] and day==31:
                        start_date = datetime(year,month,30)
                    elif month==2:
                        start_date = datetime(year,3,1)-timedelta(days=1)
                    else: start_date = datetime(year,month,day)
                else: start_date = datetime(year,month,day)
                start_date-=timedelta(days=1)
                if start_date>end_date:
                    start_date=end_date
                return {'value':{'until_date':str(start_date.date())}}
        return {'value':{'since_date':'','until_date':''}}

    def _validate_date_range(self, cr, uid,ids,context=None):
        records = self.read(cr, uid, ids,['since_date','until_date','employee_id'], None)
        for record in records:
            plan=self.pool.get('df.hr.job.training.plan').search(cr,uid,[('employee_id','=',record['employee_id'][0]),('states','=','approved')])
            if plan:
                start_date=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['start_date'])['start_date']
                end_date=self.pool.get('df.hr.job.training.plan').read(cr,uid,plan[0],['end_date'])['end_date']
                if record['since_date']<start_date or record['since_date']>end_date:
                    return False
        return True

    def _validate_dates(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['since_date','until_date','employee_id','evaluation_stage_id'])
        for record in records:
            stage = self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,record['evaluation_stage_id'][0])
            if not stage.code=='4':
                eval=self.browse(cr,uid,self.search(cr,uid,[('id','!=',ids[0]),('employee_id','=',record['employee_id'][0])]))
                for e in eval:
                    if not e.evaluation_stage_id.code=='4':
                        if (e.since_date>=record['since_date'] and e.since_date<=record['until_date']) or (e.until_date>=record['since_date'] and e.until_date<=record['until_date']):
                            return False
        return True

    def _validate_evaluation_date(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['until_date','evaluation_date'])
        for record in records:
            if record['until_date'] > record['evaluation_date']:
                return False
        return True

    def _validate_final_stage(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['evaluation_stage_id','employee_id','stage_ids'])
        for record in records:
            stage = self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,record['evaluation_stage_id'][0])
            stages = self.pool.get('df.hr.classifier.training.stage').search(cr,uid,[('id','in',record['stage_ids']),('code','=','4')])
            if stage.code=='4' or stages:
                if self.search(cr,uid,[('id','!=',ids[0]),('employee_id','=',record['employee_id'][0]),('evaluation_stage_id.code','=','4')]):
                    return False
        return True

    def _validate_evaluation_stage(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['evaluation_stage_id','stage_ids'])
        for record in records:
            stages = self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,record['stage_ids'])
            for stage in stages:
                if stage.id == record['evaluation_stage_id'][0]:
                    return True
        return False

    def _validate_end_stage(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['ended_stage_id','stage_ids','end_stage'])
        for record in records:
            if record['end_stage']:
                stages = self.pool.get('df.hr.classifier.training.stage').browse(cr,uid,record['stage_ids'])
                for stage in stages:
                    if stage.id == record['ended_stage_id'][0]:
                        return True
                return False
        return True

    def _validate_stages(self,cr,uid,ids,context=None):
        records=self.read(cr,uid,ids,['stage_ids'])
        for record in records:
            if not record['stage_ids']:
                return False
        return True

    def _get_stages(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            res[id] = ""
            stage_ids=self.read(cr,uid,id,['stage_ids'])['stage_ids']
            stages=[]
            for stage in stage_ids:
                stages.append(self.pool.get('df.hr.classifier.training.stage').read(cr,uid,stage,['name'])['name'])
            stages=", ".join(stages)
            res[id]=stages
        return res

    _columns = {
            'employee_id': fields.many2one('hr.employee', 'Employee', required=True, ondelete="cascade"),
            'employee_function':fields.function(_employees_function,method='True',type='char'),
            'department_id': fields.many2one('hr.department','Work area'),
            'specialty_id': fields.many2one('df.hr.classifier.academic.title','Specialty'),
            'position_id':fields.many2one('df.hr.position', 'Job for preparing'),
            'since_date':fields.date('Since', required=True),
            'until_date':fields.date('Until', required=True),
            'evaluation_stage_id':fields.many2one('df.hr.classifier.training.stage','Stage of evaluation'),
            'evaluation_stage_code': fields.related('evaluation_stage_id','code',type='char',string="Code",store=False),
            'stage_function': fields.function(_stages_function,method='True',type='char'),
            'stage_ids':fields.many2many('df.hr.classifier.training.stage','df_hr_job_training_evaluation_stage','evaluation_id','stage_id', string="Stages in the period"),
            'stage_names': fields.function(_get_stages,type='char',string="Stages in the period"),
            'end_stage':fields.boolean('Yes'),
            'ended_stage_id':fields.many2one('df.hr.classifier.training.stage','Ended stage'),
            'evaluation_date':fields.date('Evaluation date'),
            'objective_ids':fields.one2many('df.hr.evaluated.trained.objective','trained_evaluation_id','Evaluated objectives'),
            'objective_id': fields.related('objective_ids','objective_id',type='many2one',relation='df.hr.trained.objective',string="Objective",store=False),
            'attitude':fields.text('Attitude to work and responsibility tasks'),
            'discipline':fields.text('Results in labor discipline'),
            'relation':fields.text('Relations with the working collective'),
            'stage_result':fields.text('Stage results'),
            'approved_by': fields.many2one('hr.employee','Approved by', help="The manager of the department to which is assigned the trained is responsible to approve the evaluation."),
            'states': fields.selection([('created','Created'),('modified','Modified'),('approved','Approved')],string='State'),
            'flag_button': fields.boolean('Flat Button Approved'),
            'evaluation_domain_id':fields.many2one('df.hr.trained.evaluation.domain','Evaluation'),
            'trained_opinion':fields.text('Trained opinion'),
            'trained_function':fields.function(_trained_function,method='True',type='boolean',store=False)
             }

    _defaults ={
                'evaluation_date' : lambda *a : time.strftime("%Y-%m-%d"),
                'employee_function': lambda self, cr, uid, context:self._employees_function(cr, uid, None, None, None, context),
                'stage_function': lambda self, cr, uid, context:self._stages_function(cr, uid, None, None, None, context),
                'states':'created',
                'flag_button':True,
               }

    _constraints = [(_validate_date_range, 'The evaluation period must be in the range of duration of the job training plan.', []),
                    (_validate_dates, 'There are evaluations of that evaluation period.', []),
                    (_validate_evaluation_date, 'The evaluation date must be greater than or equal to the end of the evaluation period.', []),
                    (_validate_final_stage, 'This employee already has a final evaluation.', []),
                    (_validate_evaluation_stage, 'The stages in the period must contain the evaluation stage.', []),
                    (_validate_end_stage, 'The stages in the period must contain the ended stage.', []),
                    (_validate_stages, 'No stages added.', []),
                   ]

    def search(self,cr, uid, args, offset=0, limit=None, order=None, context=None, count=False):
        if context == None:
            context = {}
        objective=False
        evaluation=False
        for arg in args:
            if arg[0]=='objective_ids.objective_id':
                objective = arg
            elif arg[0]=='objective_ids.evaluation_domain_id':
                evaluation = arg
        if objective and evaluation:
            list=[]
            evaluated_ids = self.pool.get('df.hr.evaluated.trained.objective').search(cr,uid,[('objective_id','=',objective[2])])
            if evaluated_ids:
                for evaluated_id in evaluated_ids:
                    obj = self.pool.get('df.hr.evaluated.trained.objective').browse(cr,uid,evaluated_id)
                    if obj.evaluation_domain_id.id==evaluation[2]:
                        list.append(obj.trained_evaluation_id.id)
            args.remove(objective)
            args.remove(evaluation)
            args.append(['id','in',list])
        return super(df_hr_trained_evaluation, self).search(cr, uid, args, offset=offset, limit=limit, order=order, context=context, count=count)

    def create(self, cr, uid, vals,context=None):
        vals['states'] = 'created'
        vals['flag_button'] = False
        return super(df_hr_trained_evaluation, self).create(cr, uid ,vals, context=context)

    def write(self, cr, uid, ids, vals,context=None):
        if 'button' in vals:
            vals.pop('button')
        if 'objective_ids' in vals:
            objective_ids=self.read(cr,uid,ids[0],['objective_ids'])['objective_ids']
            if objective_ids:
                for obj in objective_ids:
                    flag=True
                    for val in vals['objective_ids']:
                        if val[1]==obj:
                            flag=False
                            break
                    if flag:
                        self.pool.get('df.hr.evaluated.trained.objective').unlink(cr,uid,obj,context)
        if 'approved_by' in vals:
            vals.pop('approved_by')
        if 'specialty_id' in vals:
            vals.pop('specialty_id')
        return super(df_hr_trained_evaluation, self).write(cr, uid, ids,vals, context=context)

    def unlink(self, cr, uid, ids,context=None):
        if ids:
            group_ids = self.pool.get('res.users').read(cr,uid,uid,['groups_id'])['groups_id']
            group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
            if not group_tutor or not group_tutor[0] in group_ids:
                raise osv.except_osv(_('Error'),_('You don\'t have permission to remove this evaluation.'))
        return super(df_hr_trained_evaluation, self).unlink(cr, uid ,ids, context=context)

    def approve_evaluation(self, cr, uid, ids, *args):
        '''
           This function approve the trained evaluation after validating security rules.
        '''
        user_id=False
        if self.read(cr,uid,ids,['approved_by'])[0]['approved_by']:
            id = self.read(cr,uid,ids,['approved_by'])[0]['approved_by'][0]
            employee=self.pool.get('hr.employee').browse(cr,uid,id)
            if employee.resource_id:
                if employee.resource_id.user_id:
                    user_id = employee.resource_id.user_id.id
        else:
            raise osv.except_osv(_('Error'),_('You must assign a manager to the department to which belongs the trained.'))
        if user_id != uid:
            raise osv.except_osv(_('Error'),_('You don\'t have permission to approve this evaluation.'))
        else:
            return self.write(cr, uid, ids, {'states' : 'approved','button':True})

    def modify_evaluation(self, cr, uid, ids, *args):
        '''
           This function changes the state to modified on the trained evaluation after validating security rules.
        '''
        user_id=False
        if self.read(cr,uid,ids,['approved_by'])[0]['approved_by']:
            id = self.read(cr,uid,ids,['approved_by'])[0]['approved_by'][0]
            employee=self.pool.get('hr.employee').browse(cr,uid,id)
            if employee.resource_id:
                if employee.resource_id.user_id:
                    user_id = employee.resource_id.user_id.id
        else:
            raise osv.except_osv(_('Error'),_('You must assign a manager to the department to which belongs the trained.'))
        if user_id != uid:
            raise osv.except_osv(_('Error'),_('You don\'t have permission to change the state of this evaluation to modified.'))
        else:
            return self.write(cr, uid, ids, {'states' : 'modified','button':True})

    def evaluation_print(self, cr, uid, ids, context=None):
        '''
           This function prints the trained evaluation report.
        '''
        if context is None:
            context = {}
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'trained.evaluation',
            'datas': {
                'model':'df.hr.trained.evaluation',
                'id': ids and ids[0] or False,
                'ids': ids and ids or []
            },
            'report_rml': 'addons/df_hr_job_training/report/df_hr_trained_evaluation.rml',
            'context' : context,
            'nodestroy':True,
        }

    def fields_view_get(self, cr, uid,view_id=None, view_type='tree', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type == 'tree' or view_type == 'form':
            group_ids = self.pool.get('res.users').read(cr,uid,uid,['groups_id'])['groups_id']
            group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
            if group_tutor and group_tutor[0] in group_ids:
                context['show_button'] = True
        result = super(df_hr_trained_evaluation, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        if view_type == 'search':
            val = result['arch'].decode('utf-8')
            if self.pool.get('df.hr.trained.evaluation.domain').search(cr,uid,[]):
                index = val.rfind('<!--put here-->')
                if index>=0:
                    new_filters=""
                    for domain in self.pool.get('df.hr.trained.evaluation.domain').browse(cr,uid,self.pool.get('df.hr.trained.evaluation.domain').search(cr,uid,[])):
                        new_filters += "<filter string=\""+domain.name+"\" icon=\"STOCK_SELECT_FONT\"  domain=\"[('evaluation_domain_id.id','=','"+str(domain.id)+"')]\"/>"
                    val = val[:index]+new_filters+val[index:]
            else:
                index = val.rfind('<!--cut from here-->')
                end = val.rfind('<!--to here-->')
                if index>=0 and end >=0:
                    val = val[:index]+val[end:]
            result['arch'] = val.encode('utf-8')
        return result
df_hr_trained_evaluation()

class hr_employee(osv.osv):
    _inherit = "hr.employee"

    def create(self, cr, uid, vals,context=None):
        if 'coach_id' in vals and vals['coach_id']:
            user_id = self.read(cr,uid,vals['coach_id'],['user_id'])['user_id']
            if user_id:
                group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
                self.pool.get('res.users').write(cr,uid,user_id[0],{'in_group_'+str(group_tutor[0]):True},context)
        return super(hr_employee, self).create(cr, uid ,vals, context=context)

    def write(self, cr, uid, ids, vals,context=None):
        if 'coach_id' in vals:
            if vals['coach_id']:
                user_id = self.read(cr,uid,vals['coach_id'],['user_id'])['user_id']
                if user_id:
                    group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
                    self.pool.get('res.users').write(cr,uid,user_id[0],{'in_group_'+str(group_tutor[0]):True},context)
                for employee in self.browse(cr,uid,ids):
                    if employee.coach_id and employee.coach_id.id != vals['coach_id']:
                        if not self.search(cr,uid,[('coach_id','=',employee.coach_id.id),('id','!=',employee.id)]):
                            user_id = self.read(cr,uid,employee.coach_id.id,['user_id'])['user_id']
                            if user_id:
                                group_ids = self.pool.get('res.users').read(cr,uid,user_id[0],['groups_id'])['groups_id']
                                group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
                                if group_tutor[0] in group_ids:
                                    self.pool.get('res.users').write(cr,uid,user_id[0],{'in_group_'+str(group_tutor[0]):False},context)
            else:
                for employee in self.browse(cr,uid,ids):
                    if employee.coach_id:
                        if not self.search(cr,uid,[('coach_id','=',employee.coach_id.id),('id','!=',employee.id)]):
                            user_id = self.read(cr,uid,employee.coach_id.id,['user_id'])['user_id']
                            if user_id:
                                group_ids = self.pool.get('res.users').read(cr,uid,user_id[0],['groups_id'])['groups_id']
                                group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
                                if group_tutor[0] in group_ids:
                                    self.pool.get('res.users').write(cr,uid,user_id[0],{'in_group_'+str(group_tutor[0]):False},context)
        return super(hr_employee, self).write(cr, uid, ids,vals, context=context)

    def unlink(self, cr, uid, ids,context=None):
        for employee in self.browse(cr,uid,ids):
            if employee.coach_id:
                if not self.search(cr,uid,[('coach_id','=',employee.coach_id.id),('id','!=',employee.id)]):
                    user_id = self.read(cr,uid,employee.coach_id.id,['user_id'])['user_id']
                    if user_id:
                        group_ids = self.pool.get('res.users').read(cr,uid,user_id[0],['groups_id'])['groups_id']
                        group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
                        if group_tutor[0] in group_ids:
                            self.pool.get('res.users').write(cr,uid,user_id[0],{'in_group_'+str(group_tutor[0]):False},context)
        return super(hr_employee, self).unlink(cr, uid ,ids, context=context)
hr_employee()

class hr_contract(osv.osv):
    _inherit = "hr.contract"

    def write(self, cr, uid, ids, vals,context=None):
        for id in ids:
            if 'state' in vals:
                if vals['state'] == 'cancel' and self.browse(cr,uid,id).type_id.code and self.browse(cr,uid,id).type_id.code=='2':
                    employee = self.browse(cr,uid,id).employee_id
                    if employee.coach_id:
                        self.pool.get('hr.employee').write(cr,uid,[employee.id],{'coach_id':None},context)
        return super(hr_contract, self).write(cr, uid, ids,vals, context=context)

hr_contract()

class hr_department(osv.osv):
    _inherit = "hr.department"

    def unlink(self,cr,uid,ids,context=None):
        for id in ids:
            if self.pool.get('df.hr.job.training.plan').search(cr,uid,[('department_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The department %s can't be deleted because is used by other job training plans. Try deleting the job training plans first.") % str(self.browse(cr,uid,id).name))
            if self.pool.get('df.hr.trained.evaluation').search(cr,uid,[('department_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The department %s can't be deleted because is used by other trained evaluations. Try deleting the trained evaluations first.") % str(self.browse(cr,uid,id).name))
        return super(hr_department,self).unlink(cr, uid, ids, context = context)

hr_department()


class df_hr_position(osv.osv):
    _inherit = "df.hr.position"

    def unlink(self,cr,uid,ids,context=None):
        for id in ids:
            if self.pool.get('df.hr.job.training.plan').search(cr,uid,[('position_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The position %s can't be deleted because is used by other job training plans. Try deleting the job training plans first.") % str(self.browse(cr,uid,id).name))
            if self.pool.get('df.hr.trained.evaluation').search(cr,uid,[('position_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The position %s can't be deleted because is used by other trained evaluations. Try deleting the trained evaluations first.") % str(self.browse(cr,uid,id).name))
        return super(df_hr_position,self).unlink(cr, uid, ids, context = context)

df_hr_position()
