# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
import time
from tools.translate import _
from openid.yadis.xrires import _appendArgs

REQUEST_PLAN_STATES = [
    ('in_process', 'In Process'),
    ('closed', 'Closed')
]

REQUEST_STATES = [
    ('in_process', 'In Process'),
    ('approved', 'Approved'),    
    ('postponed', 'Postponed'),
    ('rejected', 'Rejected'),
    ('implemented', 'Implemented'),
    ('closed', 'Closed')
]

#REQUEST_PRIORITIES = [
#    ('low_normal', 'Low (normal)'),
#    ('medium_urgent', 'Medium (urgent)'),    
#    ('high_critical', 'High (critical)')
#]
#
#REQUEST_TYPES = [
#    ('change_for_error', 'Change for Error'),
#    ('change_for_improvement', 'Change for Improvement')
#]

class df_project_change_request(osv.osv):
    _name = 'df.project.change.request'
    _inherits = {'df.change.base.request' : 'df_project_change_request_id'}
    
    _columns = {
#        'identifier': fields.char('Identifier', required=True, size=100),
#        'summary': fields.text('Summary', required=True),
#        'request_type': fields.selection(REQUEST_TYPES, 'Type of Request', required=True, select=True),
#        'priority': fields.selection(REQUEST_PRIORITIES, 'Priority', required=True, select=True),
#        'author': fields.many2one('res.users', 'Author', required=True),
#        'state': fields.selection(REQUEST_STATES, 'State', required=True, select=True),
#        'estimated_time': fields.integer('Estimated Time (hours)', required=False),
#        'proposed_amendment': fields.text('Proposed Amendment', required=False),
#        'problem_origin': fields.text('Problem Origin', required=False),
#        'approved_amendment': fields.text('Approved Amendment', required=False),
#        'decision_justification': fields.text('Decision Justification', required=False),
#        'impact': fields.text('Impact', required=False),
        'df_project_change_request_id': fields.many2one('df.change.base.request', 'Change Id', required=False),
        'project_id': fields.many2one('project.project', 'Project', required=True, select=True),
        'register_user_id': fields.many2one('res.users', 'Registered by', required=True),
        'change_ids':fields.one2many('df.project.change.request.item',
                                                     'change_base_request_id'),
    }
    
    def case_close(self, cr, uid, ids, *args):
        change_request = self.browse(cr, uid, ids[0])

        for change in change_request.change_ids:
            change.case_close(cr, uid, change.id)   
            
        self.write(cr, uid, ids, {'state': 'closed'})
            
    
        
    _sql_constraints = [
#        ('identifier_unique', 'unique (identifier)', 'The identifier of the request must be unique!'),
#        ('summary_action_unique', 'unique (summary)', 'The summary of the request must be unique!'),
#        ('estimated_time_positive', 'check (estimated_time >= 0)', 'The estimated time must be a positive value!')
    ]
    
    _defaults = {
#        'creation_date': lambda *a:  time.strftime('%Y-%m-%d %H:%M:%S'),
#        'request_type': 'change_for_error',
#        'priority': 'low_normal',
#        'author' : lambda self, cr, uid, ids, context=None: uid,
#        'state': 'in_process'    
        'register_user_id' : lambda self, cr, uid, ids, context = None: uid  
    }
    
df_project_change_request()


class df_project_change_request_evaluate(osv.osv):
    _name = 'df.project.change.request.evaluate'
    _inherits = {'df.change.base.request.evaluate' : 'df_project_change_request_evaluate_id'}
    
    def create(self, cr, uid, vals, context={}):
        change_base = self.pool.get('df.project.change.request').browse(cr, uid, vals['change_base_id'], context)
        canCreate = False
        for change in change_base.change_ids:
            if change.state == 'accepted':
                canCreate = True
                break
            
        if canCreate:        
            if self._name == 'df.project.change.request.evaluate':
                change_base_id = vals['change_base_id'] 
                self.pool.get('df.project.change.request').write(cr, uid, [change_base_id],
                                                   {'state': 'evaluated'}, context) 
    
            return super(df_project_change_request_evaluate, self).create(cr, uid,
                                                                    vals, context)
        else:
            raise osv.except_osv(_('Warning!'), _('Please, to evaluate a change request, first you must accept at least one change of the change request.'))
            return False
            
            

    def priority_calc(self, cr, uid, ids, impact, urgency):  
                           
        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
                   
        interval_size = 1
        
        AVAILABLE_PRIORITIES = {
            'lowest': _('Lowest'),
            'low': _('Low'),
            'medium': _('Medium'),
            'high': _('High'),
            'highest': _('Highest')
        }
        result = AVAILABLE_PRIORITIES[impact]
        if impact and urgency :
            if impact == 'low':
                
                result = None      
                if urgency >= 1 and urgency <= interval_size:            
                    result = AVAILABLE_PRIORITIES['medium']
                elif urgency >= interval_size + 1 and urgency <= interval_size * 2:
                    result = AVAILABLE_PRIORITIES['low']
                else:
                    result = AVAILABLE_PRIORITIES['lowest']                    
                           
            elif impact == 'medium':
                result = None
        
                if urgency >= 1 and urgency <= interval_size:
                    result = AVAILABLE_PRIORITIES['high']
                        
                elif urgency >= interval_size + 1 and urgency <= interval_size * 2:
                    result = AVAILABLE_PRIORITIES['medium']
                else:
                    result = AVAILABLE_PRIORITIES['low']                    
               
            else:
                result = None

                if urgency >= 1 and urgency <= interval_size:
                        result = AVAILABLE_PRIORITIES['highest']
                elif urgency >= interval_size + 1 and urgency <= interval_size * 2:
                        result = AVAILABLE_PRIORITIES['high']
                else :
                        result = AVAILABLE_PRIORITIES['medium']            
        
        self.pool.get('df.change.base.request.evaluate').write(cr, uid, ids,
                                               {'priority': result})
        return {'value': {'priority': result}}

    def _function_change_evaluated(self, cr, uid, ids, field_name, arg,
                                    context=None):
        
        
        evaluate_change_ids = self.pool.get('df.project.change.request.evaluate').search(cr, uid, [], context=context)
        changes = [evaluate.change_base_id.id for evaluate in
                      self.pool.get('df.project.change.request.evaluate').browse(
                                    cr, uid, evaluate_change_ids, context)]

        if ids:
            return dict((var_id, str(changes)) for var_id in ids)
        return str(changes)
    
    
    def _function_change_base_request_with_changes_accept(self, cr, uid, ids,
                                            field_name, arg, context=None):
        
        changes = self.pool.get('df.project.change.request.item').search(cr,
                        uid, [ ('state', '=', 'accepted')], context=context)
        issue_changes = [change.change_base_request_id.id for change in self.pool.get('df.project.change.request.item').browse(cr, uid, changes, context)]

        if ids:
            return dict((var_id, str(issue_changes)) for var_id in ids)
        return str(issue_changes)
    
    
    _columns = {
                'df_project_change_request_evaluate_id': fields.many2one('df.change.base.request.evaluate', 'Request Evaluate Id', required=False),
                'change_ids': fields.function(_function_change_evaluated, 
                                 method = True,type = 'char',required = True),
                'change_base_ids': fields.function(_function_change_base_request_with_changes_accept,
                                     method = True, type = 'char'),
                'change_base_id':fields.many2one('df.project.change.request', 'Base Change', domain = [('state', '=','registered')], required = True),
#                'state': fields.selection(REQUEST_STATES, 'State', size=16, readonly=True)
    }
    
    _defaults = {
            'change_ids': lambda self, cr, uid, 
                context: self._function_change_evaluated(cr,
                                            uid, None, None, None, context),
            'change_base_ids': lambda self, cr, uid,
             context: self._function_change_base_request_with_changes_accept(cr,
                                             uid, None, None, None, context)
    }    
    
df_project_change_request_evaluate()
#
#
class df_project_change_request_item(osv.osv):
    _name = 'df.project.change.request.item'
    #_inherit = 'df.change.base.request.item'
    _inherits = {'df.change.base.request.item' : 'df_project_change_request_item_id'}
    
    
    def case_accept(self, cr, uid, ids, *args):
        self.write(cr, uid, ids, {'state': 'accepted', 'acceptance_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        
        change_base_project_id = self.pool.get('df.project.change.request.item').browse(cr, uid, ids, context= None)[0].change_base_request_id.id
        project_change_request = self.pool.get('df.project.change.request').browse(cr, uid, change_base_project_id, context= None)
        if project_change_request.state == 'closed':
            self.pool.get('df.project.change.request').write(cr, uid, change_base_project_id, {'state': 'registered'}, context= None)
        return True

    
    
    def case_reject(self, cr, uid, ids, args, context={}):
        self.write(cr, uid, ids, {'state': 'rejected'})
        
        change_base_project_id = self.pool.get('df.project.change.request.item').browse(cr, uid, ids, context)[0].change_base_request_id.id
        project_change_request = self.pool.get('df.project.change.request').browse(cr, uid, change_base_project_id, context)
        toClose = True
        for change in project_change_request.change_ids:
            if (change.state != 'rejected') and (change.state != 'closed'):
                toClose = False
                break
            
        if toClose:
            self.pool.get('df.project.change.request').write(cr, uid, change_base_project_id, {'state': 'closed'}, context)
            
        return True
    
    
    def case_close(self, cr, uid, ids, args, context={}):
        self.write(cr, uid, ids, {'state': 'closed', 'closed_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        
        change_base_project_id = self.pool.get('df.project.change.request.item').browse(cr, uid, ids, context)[0].change_base_request_id.id
        project_change_request = self.pool.get('df.project.change.request').browse(cr, uid, change_base_project_id, context)
        toClose = True
        for change in project_change_request.change_ids:
            if (change.state != 'rejected') and (change.state != 'closed'):
                toClose = False
                break
            
        if toClose:
            self.pool.get('df.project.change.request').write(cr, uid, change_base_project_id, {'state': 'closed'}, context)
        
        return True
     
    _columns = {
            'df_project_change_request_item_id': fields.many2one('df.change.base.request.item', 'Request Item Id', required=False),
            'change_base_request_id':fields.many2one('df.project.change.request', 'Base Change Request')    
    }
    
df_project_change_request_item()


class df_project_change_request_plan(osv.osv):
    _name = 'df.project.change.request.plan'
    _inherits = {'df.change.base.request.plan' : 'df_project_change_request_plan_id'}
     
     
    def show_tasks_gantt(self, cr, uid, ids, context = None):
        return {
              'name': 'Task Gantt',
              'view_type': 'gantt',
              "view_mode": 'gantt',
              'res_model': 'df.project.change.request.plan.task',
              'type': 'ir.actions.act_window',
              'target': 'new'
              } 
        
        
    def _get_progress_all_tasks(self, cr, uid, ids, names, arg, context=None):
        res = {}
        taskCount = 0
        progress = 0.0
        print context
        print 'ssssss'
        change_request_plan = self.pool.get('df.project.change.request.plan').browse(cr, uid, ids, context)[0]
        for task in change_request_plan.task_ids:
            taskCount = taskCount + 1
            progress = progress + task.progress
        if taskCount == 0 and change_request_plan.state in ('in_process'):            
            res[change_request_plan.id] = {'progress_rate': 0.0}
        else:
            if taskCount == 0 and change_request_plan.state in ('closed') :
                res[change_request_plan.id] = {'progress_rate': 100.0}
            else:
                res[change_request_plan.id] = {'progress_rate': progress / taskCount}
        
        return res
   
    
    def close_plan(self, cr, uid, ids, context=None):
        change_request_plan = self.pool.get('df.project.change.request.plan').browse(cr, uid, ids, context)[0]
        if change_request_plan.task_ids:
            if change_request_plan.progress_rate >= 99.99:
                for task in change_request_plan.task_ids:
                    self.pool.get('project.task').write(cr, uid, task.id, {'state': 'done'})
                self.write(cr, uid, ids, {'state': 'closed'})
            else:
                raise osv.except_osv(_('Warning!'), _('The plan cannot be closed. To do that, first you have to finish all tasks.'))
        else:
            self.write(cr, uid, ids, {'state': 'closed'})
            self._get_progress_all_tasks(cr, uid, ids, 'None',None,context)   

                            
        for change_request in change_request_plan.change_ids:
            for change in change_request.change_ids:
                self.pool.get('df.project.change.request.item').write(cr, uid, change.id, {'state': 'closed'})
            self.pool.get('df.project.change.request').write(cr, uid, change_request.id, {'state': 'closed'})
        
        
        return True

     
     
    _columns = {
            'df_project_change_request_plan_id': fields.many2one('df.change.base.request.plan', 'Request Item Id', required=False),
            'change_ids':fields.many2many('df.project.change.request', 
                                      'df_change_base_rel_change_base_plan', 'id_change_base', 
                                      'id_change_base_plan', domain = [('state', 'in', ['evaluated', 'closed'])], required=True),
            'name': fields.char('Base Change Plan Name', size=128, required=True),
            'project_id': fields.many2one('project.project', 'Project', required=True, select=True),
            'task_ids': fields.one2many('project.task', 'request_plan', "Plan tasks"),
            'state': fields.selection(REQUEST_PLAN_STATES, 'State', required=True, select=True),
            'progress_rate': fields.function(_get_progress_all_tasks, multi="progress", string='Progress', type='float', group_operator="avg", help="Percent of tasks closed according to the total of tasks todo."),

    }
    _defaults = {
        'state': 'in_process'    

    }

    
df_project_change_request_plan()


class df_project_change_request_plan_task(osv.osv):
    _name = 'df.project.change.request.plan.task'
    _inherits = {'df.change.base.request.plan.task' : 'df_project_change_request_plan_task_id'}
     
    _columns = {
            'df_project_change_request_plan_task_id': fields.many2one('project.task', 'Request Plan Task', required=False),
            'plan_id': fields.many2one('df.project.change.request.plan', 'Plan', ondelete='set null', select="1"),  
    }
    
df_project_change_request_plan_task()


