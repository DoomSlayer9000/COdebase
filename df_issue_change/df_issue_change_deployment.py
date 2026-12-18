# -*- coding: utf-8 -*-
'''
Created on 17/01/2013

@author: lian
'''

from osv import osv
from osv import fields
from time import localtime, strftime
import time
from tools.translate import _

DEPLOYMENT_STATE = [
    ('open', 'Initiated'),
    ('reverted', 'Reverted'),
    ('closed', 'Closed'),
]

class df_issue_change_deployment(osv.osv):
    
    '''
    An issue change Deployment class.
    '''
    _name = 'df.issue.change.deployment'
    _description = 'Change Deployment'

    def case_close(self, cr, uid, ids, *args):
        
        """ Action to execute when the close button is pressed on UI
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param *args:
        """    
        
        deployment = self.browse(cr, uid, ids[0])

        if deployment.version_id != None:
            deployment.version_id.case_close(cr, uid, ids)

        self.write(cr, uid, ids, {'state': 'closed'})
        return True

    def case_revert(self, cr, uid, ids, *args):
        
        """ Action to execute when the revert button is pressed on UI
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param *args:
        """ 
        
        deployment = self.browse(cr, uid, ids[0])
        
        if deployment.version_id != None:
            deployment.version_id.case_revert(cr, uid, ids)       
        
        self.write(cr, uid, ids, {'state': 'reverted'})
        return True
    
    def _check_create_date(self, cr, uid, ids, context=None):
        
        """ Constraint function to determine if a date range its correct
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param context: optional context arguments, like lang, time zone
        """ 
        
        context= context or {};
        for version in self.read(cr, uid, ids, ['start_date','end_date'], 
                               context=context):
            if  version['start_date'] and version['end_date']:
                if time.strptime(version['end_date'],'%Y-%m-%d %H:%M:%S')  <= \
                   time.strptime(version['start_date'],
                                 '%Y-%m-%d %H:%M:%S'):
                    return False
        return True

    _columns = {
        'description': fields.text('Description', required = True),
        'start_date': fields.datetime('Start Date'),
        'end_date': fields.datetime('End Date'),
        'state': fields.selection(DEPLOYMENT_STATE, 'State', required = True),
        'version_id': fields.many2one('df.issue.change.version', 'Change Version', required = True, ondelete='cascade'),
    }
    
    _constraints = [(_check_create_date, _('The deployment start date cannot be bigger or equal than the end date.'), ['start_date']),
#                    (_check_create_date, 'The start date cannot be bigger to end date.', ['end_date'])
                    ]
    
    _sql_constraints = [
        ('description_uniq', 'unique (description)',_('Duplicated Deployment Description!')),
    ]

    _defaults = {
        'state': 'open',
        'start_date': lambda *a: strftime('%Y-%m-%d %H:%M:00', localtime()),
        'end_date': lambda *a: strftime('%Y-%m-%d %H:%M:00', localtime())
    }

df_issue_change_deployment()
