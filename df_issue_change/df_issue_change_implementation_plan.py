'''
Created on 17/01/2013

@author: lian
'''

from osv import osv
from osv import fields
from time import localtime, strftime
import time
from tools.translate import _

class df_issue_change_implementation_task(osv.osv):
    
    '''
    An issue change Implementation Task.
    '''
    
    _name = 'df.issue.change.implementation.task'
    _description = 'Issue Change Implementation Task'
    
    def _check_create_date(self, cr, uid, ids, context=None):
        
        """ Constraint function to determine if a date range its correct
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param context: optional context arguments, like lang, time zone:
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
         'name': fields.char('Name', size = 128,required = True),
         'description': fields.text('Description',required = True),
         'start_date': fields.datetime('Start Date',required = True),
         'finish_date': fields.datetime('Finish Date',required = True),
         'plan_id': fields.many2one('df.issue.change.implementation.plan', 'Plan', ondelete = 'set null', select = "1"),

    }
    
    
    _constraints = [(_check_create_date, 'The start date of the task can not be greater or equal than the end date', ['start_date']),
#                    (_check_create_date, 'The start date cannot be bigger to end date.', ['end_date'])
                    ]

    _defaults = {
        'start_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime()),
        'finish_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime())
    }

df_issue_change_implementation_task()


class df_issue_change_implementation_plan(osv.osv):
    
    '''
    An issue change Implementation Plan class.
    '''
    
    _name = 'df.issue.change.implementation.plan'
    _description = 'Issue Change Implementation Plan'

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink for validate if
         the issue have associated versions.
        """
        
        for element in ids :
            so = self.pool.get('df.issue.change.version').search(cr, uid, [('implementation_plan_id','=',element)])
            if so  : 
                raise osv.except_osv(_('Error ! '), _('You cannot delete the implementation plan,there are associated Versions'))
               
        return super(df_issue_change_implementation_plan, self).unlink(cr, uid, ids)
    
    
    _columns = {
        'name': fields.char('Description', size = 128,required = True),
        'task_ids': fields.one2many('df.issue.change.implementation.task', 'plan_id', 'Tasks'),
    }
    
    _sql_constraints = [
        ('name_uniq', 'unique (name)',_('Duplicated Plan Name!')),
    ]

df_issue_change_implementation_plan()
