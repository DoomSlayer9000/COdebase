'''
Created on 17/01/2013

@author: lian
'''

from osv import osv
from osv import fields
from time import localtime, strftime
import time
from tools.translate import _

class df_issue_change_restoration_task(osv.osv):
    """
    Class that stores the activities that make up the plan.
    """
    _name = 'df.issue.change.restoration.task'
    _description = 'Issue Change Restoration Task'
    
       
    def _check_create_date(self, cr, uid, ids, context=None):
        """ Function to checks that the start date of the task can not be greater than the end date
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns false when the start date is greater than end date.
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
         'name': fields.char('Name', size = 128),
         'description': fields.text('Description'),
         'start_date': fields.datetime('Start Date'),
         'finish_date': fields.datetime('Finish Date'),
         'plan_id': fields.many2one('df.issue.change.restoration.plan', 'Plan', ondelete = 'set null', select = "1"),

    }
    _constraints = [(_check_create_date, 'The start date of the task can not be greater or equal than the end date', ['start_date']),
#                    (_check_create_date, 'The start date cannot be bigger to end date.', ['end_date'])
                    ]

    _defaults = {
        'start_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime()),
        'finish_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime())
    }

df_issue_change_restoration_task()


class df_issue_change_restoration_plan(osv.osv):
    """
    Class that stores the restoration plan. 
    This plan applies if you see errors in a deployed version.
    """
    _name = 'df.issue.change.restoration.plan'
    _description = 'Issue Change Restoration Plan'
    
    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink for validate if
         To validate whether the restoration plan is associated with a version
         :param self: The self object of class Python
         :param cr: A database cursor
         :param integer uid: ID of the user currently logged in
         :param ids: List of ID
         :param dict context: optional context arguments, like lang, time zone
         :raise Error: It occurs when the restoration plan is associated with a version
        """
        for element in ids :
            so = self.pool.get('df.issue.change.version').search(cr, uid, [('restoration_plan_id','=',element)])
            if so  : 
                raise osv.except_osv(_('Error ! '), _('You cannot delete the restoration plan ,there are associated Versions'))
               
        return super(df_issue_change_restoration_plan, self).unlink(cr, uid, ids)

    _columns = {
        'name': fields.char('Description', size = 128),
        'task_ids': fields.one2many('df.issue.change.restoration.task', 'plan_id', 'Tasks'),

    }
    
    _sql_constraints = [
        ('name_uniq', 'unique (name)',_('Duplicated Plan Name!')),
    ]

df_issue_change_restoration_plan()
