'''
Created on 23/09/2012

:author: maide
'''
from osv import osv
from osv import fields
from time import localtime, strftime
import time
from openerp.tools.translate import _

class df_issue_change_plan_task(osv.osv):
    """ Class that manage the issue change plan task. 
    """
    _name = 'df.issue.change.plan.task'
    _description = 'Issue Change Plan Task'
    
    def _check_create_date(self, cr, uid, ids, context=None):
        """Function for check if the create date < finish date of the task
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if the create date > finish date
        :rtype: boolean
        """
        context= context or {};
        for task in self.read(cr, uid, ids, ['start_date','finish_date'], 
                               context=context):
            if  task['start_date'] and task['finish_date']:
                if time.strptime(task['finish_date'],'%Y-%m-%d %H:%M:%S')  <= \
                   time.strptime(task['start_date'],
                                 '%Y-%m-%d %H:%M:%S'):
                    return False
        return True
    
    _columns = {
         'name': fields.char('Task Name', size=128, requiered = True),
         'description': fields.text('Description', requiered = True),
         'start_date': fields.datetime('Start Date', requiered = True),
         'finish_date': fields.datetime('Finish Date', requiered = True),
         'plan_id': fields.many2one('df.issue.change.plan', 'Plan', ondelete='cascade'),
         
    }
    
    _constraints = [(_check_create_date, _('The start date of the task can not be greater or equal than the end date'), ['start_date']),
#                    (_check_create_date, 'The start date cannot be bigger to end date.', ['end_date'])
                    ]

    _defaults = {
        'start_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime()),
        'finish_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime())
    }


df_issue_change_plan_task()


class df_issue_change_plan(osv.osv):
    """ Class that manage the issue change plan. 
    """
    _name = 'df.issue.change.plan'
    _description = 'Issue Change Plan'
    
    
    def show_taks_gantt(self, cr, uid, ids, context = None):
        """Function to show tasks in gantt diagram
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: view
        """
        return {
              'name': 'Task Gantt',
              'view_type': 'gantt',
              "view_mode": 'gantt',
              'res_model': 'df.issue.change.plan.task',
              'type': 'ir.actions.act_window',
              'target': 'new'
              }
    
    def close_changes(self, cr, uid, ids, *args):
        """Function for close the changes asociated to plan
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true
        :rtype: boolean
        """
        change_plan = self.browse(cr, uid, ids[0])

        for change_plan_issue in change_plan.change_ids:
#            change_plan = self.pool.get('df.issue.change.plan.issue').browse(cr, uid, change_plan1.change_ids)
            change_plan_issue.issue_change_plan_id.case_close(cr, uid, change_plan_issue.issue_change_plan_id.id)
        return True
     
    def _check_changes_ids(self, cr, uid, ids, context=None):
        """ Function to check if the plan have any change
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if exist change false if not.
        :rtype: boolean
        """
        context= context or {};
        for changes in self.read(cr, uid, ids, ['change_ids'], 
                                  context=context):
            if  changes['change_ids']:      
                return True
        return False   
    
    def _check_duplicated_in_plan(self, cr, uid, ids, context=None):
        """ Function to check if exists a plan with the same change
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if changes are duplicated in plan.
        :rtype: boolean
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
        object_plan = self.browse(cr,uid,ids)[0] #plan
        arr =[]
        for obj_plan_item_id in object_plan.change_ids: 
            obj_plan_item=self.pool.get('df.issue.change.plan.issue').browse(cr,uid,obj_plan_item_id['id']) #item_plan
            arr.append(obj_plan_item.issue_change_plan_id['id'])
        
        for elem in arr:
            if arr.count(elem)>1:
                return False
        return True    
    
    def _check_task_ids(self, cr, uid, ids, context=None):
        """ Function to check if exists a plan with the same tasks
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if exist tasks false if not.
        :rtype: boolean
        """
        context= context or {};
        for changes in self.read(cr, uid, ids, ['task_ids'], 
                                  context=context):
            if  changes['task_ids']:
                return True
        return False 
    

    _columns = {
        'name': fields.char('Issue Change Plan Name', size=128,required = True),       
        'change_ids':fields.one2many('df.issue.change.plan.issue', 
                                     'issue_plan_id'),       
        'task_ids': fields.one2many('df.issue.change.plan.task', 'plan_id','Plan tasks'),

    }
    
    _constraints = [(_check_changes_ids, _('The plan must have at least one incident associated.'), ['change_ids']),
                    (_check_task_ids, _('The plan must have at least one associated task.'), ['task_ids']),
                    (_check_duplicated_in_plan, _('There are duplicated issues on plan !!'), ['change_ids']),
                    ]

#    _sql_constraints = [('error_uniq', 'unique (change_ids.id,id)',_('Duplicated Change Issue'))]

df_issue_change_plan()

class df_issue_change_plan_issue(osv.osv):
    """ Class that manage the issue change plan issue. 
    """
    _name = 'df.issue.change.plan.issue'
    _description = 'Issue Change Plan Issue'
    
    
#    def _check_change_in_plan(self, cr, uid, ids, context=None):
#        
#        return True
    
    def _function_issue_change_plan(self, cr, uid, ids,
                                             field_name, arg, context = None):
        """ Function to get the changes approved in meeting
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: List of changes id.
        :rtype: dict
        """
#        evaluations = self.pool.get('df.issue.evaluate.change').search(cr, 
#                        uid, [ ('clasification', '=', 'urgent')], context = context)
#        issue_changes = [eval.issue_change_id.id for eval in self.pool.get('df.issue.evaluate.change').browse(cr, uid, evaluations, context)]
       
        approved = self.pool.get('df.issue.change.meeting.approved').search(cr, 
                         uid, [ ('meeting_aproved', '=', True)], context = context)
        
#        changes_meeting=[meeting.issue_change_id.id for meeting in self.pool.get('df.issue.change.meeting.approved').browse(cr, uid, approved, context)]
        issue_changes=[meeting.issue_change_id.id for meeting in self.pool.get('df.issue.change.meeting.approved').browse(cr, uid, approved, context)]
        
#        if changes_meeting != []: 
#            issue_changes.append(changes_meeting)

        if ids:
            return dict((var_id, str(issue_changes)) for var_id in ids)
        return str(issue_changes)
   
    
    
    
    _columns = {
         'issue_change_plan_ids': fields.function(_function_issue_change_plan,
                                     method = True,
                                   type = 'char'),       
         'issue_change_plan_id':fields.many2one('df.issue.change', 
                                                'Issue Change', required= True),
         'issue_plan_id':fields.many2one('df.issue.change.plan', 
                                                'Issue Change', ondelete='cascade'),
             
         
    }
    
#    def _check_duplicated_in_plan(self, cr, uid, ids, context=None):
#        obj_hijo=self.pool.get('df.issue.change.plan.issue').browse(cr,uid,ids)[0]
#        
#        plan_id = self.pool.get('df.issue.change.plan').search(cr,uid,[('id','=',obj_hijo.issue_plan_id.id)])
#        parent_plan=self.pool.get('df.issue.change.plan').browse(cr,uid,plan_id)[0]
#        for object in parent_plan.change_ids:
#              obj1=self
#            return False
#        return True

   
    
    _defaults = {
           'issue_change_plan_ids': lambda self, cr, uid, 
                context: self._function_issue_change_plan(cr, 
                                           uid, None, None, None, context),
    }
#    _constraints = [(_check_change_in_plan, _('The plan must have at least one incident associated.'), ['issue_change_plan_id']),]
                    
                    
                    

df_issue_change_plan_issue()
