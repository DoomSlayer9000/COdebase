'''
Created on 23/09/2012

@author: maide
'''
from osv import osv
from osv import fields
from tools.translate import _

class df_change_base_request_plan_task(osv.osv):
    """ Class that manage the issue change plan task. 
    """
    _name = 'df.change.base.request.plan.task'
    _description = 'Base Change Request Plan Task'
    
    def check_date_consistency(self, cr, uid, ids, context = None):
        """Function for check if the create date < finish date of the task
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: optional context arguments, like lang, time zone
        @return: boolean
        """
        start_date = self.read(cr, uid, ids[0], ['start_date'])
        finish_date = self.read(cr, uid, ids[0], ['finish_date'])
        if finish_date['finish_date'] and  start_date['start_date'] > finish_date['finish_date']:
            return False
        return True
    
    _columns = {
         'name': fields.char('Task Name', size=128, required = True),
         'description': fields.text('Description', required = True),
         'start_date': fields.datetime('Start Date', required = True),
         'finish_date': fields.datetime('Finish Date', required = True),
         'plan_id': fields.many2one('df.change.base.request.plan', 'Plan', ondelete='cascade', select="1"),
         
    }
    
    _constraints = [
        
        (check_date_consistency, _('Start date cannot be greater than finish date'),['start_date','finish_date']),
       
    ] 
    


df_change_base_request_plan_task()


class df_change_base_request_plan(osv.osv):
    """ Class that manage the issue change plan. 
    """
    _name = 'df.change.base.request.plan'
    _description = 'Base Change Request Plan'
    
    
    def show_tasks_gantt(self, cr, uid, ids, context = None):
        """Function to show tasks in gantt diagram
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: optional context arguments, like lang, time zone
        @return: view
        """
        
        return {
              'name': 'Task Gantt',
              'view_type': 'gantt',
              "view_mode": 'gantt',
              'res_model': 'df.change.base.request.plan.task',
              'type': 'ir.actions.act_window',
              'target': 'new'
              }
    
    _columns = {
        'name': fields.char('Base Change Plan Name', size=128),       
        'change_ids':fields.many2many('df.change.base.request', 
                                      'df_change_base_rel_change_base_plan', 'id_change_base', 
                                      'id_change_base_plan', domain = [('state', '=','evaluated')]),
        'task_ids': fields.one2many('df.change.base.request.plan.task', 'plan_id', "Plan tasks"),

    }


df_change_base_request_plan()
        