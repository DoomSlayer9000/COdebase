'''
Created on 23/09/2012

@author: maide
'''
from osv import osv
from osv import fields

class df_issue_change_plan_task(osv.osv):
    """
    Class for activity data
    """
    _name = 'df.issue.change.plan.task'
    _description = 'Issue Change Plan Task'
    
    _columns = {
         'name': fields.char('Task Name', size=128, required=True),
         'description': fields.text('Description', required=True),
         'start_date': fields.datetime('Start Date', required=True),
         'finish_date': fields.datetime('Finish Date', required=True),
         'plan_id': fields.many2one('df.issue.change.plan', 'Plan', ondelete='set null', select="1"),
         
    }


df_issue_change_plan_task()


class df_issue_change_plan(osv.osv):
    """
    Class data version plans
    """
    _name = 'df.issue.change.plan'
    _description = 'Issue Change Plan'
    
    
    def show_taks_gantt(self, cr, uid, ids, context = None):
        """ Function to call a view showing the Gantt chart
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: optional context arguments, like lang, time zone
        """

                
        return {
              'name': 'Task Gantt',
              'view_type': 'gantt',
              "view_mode": 'gantt',
              'res_model': 'df.issue.change.plan.task',
              'type': 'ir.actions.act_window',
              'target': 'new'
              }
    
    _columns = {
        'name': fields.char('Issue Change Plan Name', size=128,required = True),       
        'change_ids':fields.many2many('df.issue.change', 
                                      'df_issue_rel_issue_change_plan', 'id_issue_change_change', 
                                      'id_issue_change_plan', domain = [('state', '=','evaluated')]),
        'task_ids': fields.one2many('df.issue.change.plan.task', 'plan_id', "Plan tasks"),

    }


df_issue_change_plan()
        