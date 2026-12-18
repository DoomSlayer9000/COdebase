# -*- coding: utf-8 -*-
from osv import fields,osv
import time
from datetime import datetime, date

from crm import crm
from tools.translate import _

class df_project_nonconformity(osv.osv):

    """ Inherits partner and adds Tasks information in the partner form """
    _name = "df.project.nonconformity"
    _columns = {
        'resume': fields.text('Resume', required=True),
        'nonconformity_type':fields.many2one('df.project.nonconformity.type', 'Type', required=True, select=True),
        'impact_id':fields.selection([('low','Low'), ('middle','Middle'),('high','High')],'Impact',select=True),
        'description': fields.text('Description'),        
        'date': fields.date('Create Date', select=True, required=True),
        'identified_by': fields.many2one('res.users', 'Identified by'),
        'state': fields.selection([('inprocess','In Process'), ('approved','Approved'),('postponed','Postponed'),('rejected','Rejected'),('implemented','Implemented'),('closed','Closed')],'State',required=True, select=True),
        'cause': fields.text('Cause', size=1000),
        'project_id': fields.many2one('project.project', 'Project', required=True, select=True),
    }
    
    _defaults = {
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'impact_id': 'low',
        'state': 'inprocess',
    }
    
    _sql_constraints = [
        ('nonconformity_unique', 'unique (resume,description,project_id)', 'The non conformity must be unique in the project!')
    ]

df_project_nonconformity()

class project(osv.osv):
    _inherit = "project.project"
    _columns = {
        'nonconformity_ids': fields.one2many('df.project.nonconformity', 'project_id', "Project NonConformity"),
    }
project()
class df_project_issue(crm.crm_case, osv.osv):
    _name = "df.project.issue"
    _inherits = {'project.issue' : 'df_project_issue_id'}   
    _inherit = ['mail.thread']
    #_rec_name = 'member_id'
    
    def _get_issue_task(self, cr, uid, ids, context=None):
        issues = []
        issue_pool = self.pool.get('project.issue')
        for task in self.pool.get('project.task').browse(cr, uid, ids, context=context):
            issues += issue_pool.search(cr, uid, [('task_id','=',task.id)])
        return issues
    
    def _get_issue_work(self, cr, uid, ids, context=None):
        issues = []
        issue_pool = self.pool.get('project.issue')
        for work in self.pool.get('project.task.work').browse(cr, uid, ids, context=context):
            if work.task_id:
                issues += issue_pool.search(cr, uid, [('task_id','=',work.task_id.id)])
        return issues  
    
    def _hours_get(self, cr, uid, ids, field_names, args, context=None):
        task_pool = self.pool.get('project.task')
        res = {}
        for issue in self.browse(cr, uid, ids, context=context):
            progress = 0.0
            if issue.task_id:
                progress = task_pool._hours_get(cr, uid, [issue.task_id.id], field_names, args, context=context)[issue.task_id.id]['progress']
            res[issue.id] = {'progress' : progress}
        return res   
    
    _columns = {
        'df_project_issue_id': fields.many2one('project.issue', 'Issue', required=False),
        'resume': fields.text('Resume', required=True),
#        'nonconformity_type':fields.many2one('df.project.nonconformity.type', 'Type', required=True, select=True),
        'impact_id':fields.selection([('low','Low'), ('middle','Middle'),('high','High')],'Impact',select=True),
#        'identified_by': fields.many2one('res.users', 'Identified by'),
#        'state': fields.selection([('inprocess','In Process'), ('approved','Approved'),('postponed','Postponed'),('rejected','Rejected'),('implemented','Implemented'),('closed','Closed')],'State',required=True, select=True),
        'cause': fields.text('Cause', size=1000),
        'member_id': fields.many2one('df.project.member', 'Asigned to',  help="User you want to project asigned to this issue", domain="[('project_id','=',project_id)]", required=True, select=1),
        'action_id': fields.many2one('df.project.actions', 'Relation Action', domain="[('project_id','=',project_id)]"),
        'state': fields.selection([('draft', 'New'), ('open', 'In Process'), ('approved','Approved'),('postponed','Postponed'),('rejected','Rejected'),('cancel', 'Cancelled'), ('done', 'Done'),('pending', 'Pending'), ], 'State', size=16, readonly=True,
                                  help='The state is set to \'Draft\', when a case is created.\
                                  \nIf the case is in progress the state is set to \'Open\'.\
                                  \nWhen the case is over, the state is set to \'Done\'.\
                                  \nIf the case needs to be reviewed then the state is set to \'Pending\'.'),
        'progress': fields.function(_hours_get, string='Progress (%)', multi='hours', group_operator="avg", help="Computed as: Time Spent / Total Time.",
            store = {
                'project.issue': (lambda self, cr, uid, ids, c={}: ids, ['action_id'], 10),
                'project.task': (_get_issue_task, ['progress'], 10),
                'project.task.work': (_get_issue_work, ['hours'], 10),
#                'df.project.action': (_get_issue_action, ['progress'], 10),
            }),

    }
    _defaults = {
        'project_id': lambda self, cr, uid, ctx: ctx.get('project_id', False)        
    }
    def on_change_project(self, cr, uid, ids, project_id, context=None):
        return {}
    
    
    def onchange_acction_id(self, cr, uid, ids, acction_id, context=None):
        result = {}
        if not acction_id:
            return {'value':{}}
        acction = self.pool.get('df.project.actions').browse(cr, uid, acction_id, context=context)
        return {'value':{'user_id': acction.generated_by_id.id,}}
    
    def _get_issue_action(self, cr, uid, ids, context=None):
        issues = []
        issue_pool = self.pool.get('project.issue')
        for action in self.pool.get('df.project.action').browse(cr, uid, ids, context=context):
            issues += issue_pool.search(cr, uid, [('action_id','=',action.id)])
        return issues
    
    def case_approved(self, cr, uid, ids, *args):
        res = self._case_approved(cr, uid, ids, *args)
        for (id, name) in self.name_get(cr, uid, ids):
            message = _("Issue '%s' has been approved.") % name
            self.log(cr, uid, id, message)
        return res
    
    def _case_approved(self, cr, uid, ids, *args):
        cases = self.browse(cr, uid, ids)
        cases[0].state 
        #self.write(cr, uid, ids, {'state': 'approved'})
        super(df_project_issue, self).write(cr, uid, ids, {'state': 'approved'})
        super(df_project_issue, self)._action(cr, uid, cases, 'approved')
        return True
    
    def case_postponed(self, cr, uid, ids, *args):
        res = self._case_postponed(cr, uid, ids, *args)
        for (id, name) in self.name_get(cr, uid, ids):
            message = _("Issue '%s' has been postponed.") % name
            self.log(cr, uid, id, message)
        return res
    
    def _case_postponed(self, cr, uid, ids, *args):
        cases = self.browse(cr, uid, ids)
        cases[0].state 
        #self.write(cr, uid, ids, {'state': 'postponed'})
        super(df_project_issue, self).write(cr, uid, ids, {'state': 'postponed'})
        super(df_project_issue, self)._action(cr, uid, cases, 'postponed')
        return True
    
    def case_rejected(self, cr, uid, ids, *args):
        res = self._case_rejected(cr, uid, ids, *args)
        for (id, name) in self.name_get(cr, uid, ids):
            message = _("Issue '%s' has been rejected.") % name
            self.log(cr, uid, id, message)
        return res
    
    def _case_rejected(self, cr, uid, ids, *args):
        cases = self.browse(cr, uid, ids)
        cases[0].state 
        #self.write(cr, uid, ids, {'state': 'rejected'})
        super(df_project_issue, self).write(cr, uid, ids, {'state': 'rejected'})
        super(df_project_issue, self)._action(cr, uid, cases, 'rejected')
        return True
    
    def next_type(self, cr, uid, ids, *args):
        for task in self.browse(cr, uid, ids):
            typeid = task.type_id.id
            types = map(lambda x:x.id, task.project_id.type_ids or [])
            if types:
                if not typeid:
                    self.write(cr, uid, task.id, {'type_id': types[0]})
                elif typeid and typeid in types and types.index(typeid) != len(types)-1 :
                    index = types.index(typeid)
                    self.write(cr, uid, task.id, {'type_id': types[index+1]})
        return True

    def prev_type(self, cr, uid, ids, *args):
        for task in self.browse(cr, uid, ids):
            typeid = task.type_id.id
            types = map(lambda x:x.id, task.project_id and task.project_id.type_ids or [])
            if types:
                if typeid and typeid in types:
                    index = types.index(typeid)
                    self.write(cr, uid, task.id, {'type_id': index and types[index-1] or False})
        return True
    
df_project_issue()