# -*- coding: utf-8 -*-
'''
Created on 23/09/2012

:author: lian
'''

from osv import osv
from osv import fields
import time
from openerp.tools.translate import _

class df_issue_change_meeting(osv.osv):
    """ Class that manage the issue change meetings. 
    """
    _name = 'df.issue.change.meeting'
    _description = 'Change Meeting'

    def _msg_change_ids_check(self, cr, uid, ids, context=None):
        """Function that Cancel the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :raise exception:  It occurs when the meeting don't have an associated a change issue
        """
        raise osv.except_osv('Error :', _('The meeting must have at least an associated a change issue.'))
            
    def _check_changes_ids(self, cr, uid, ids, context=None):
        """ Function to check if the meeting have any change
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if exist change false if not.
        :rtype: boolean
        """
        context= context or {};
        meeting = []
        for meeting in self.read(cr, uid, ids, ['issue_change_ids'], 
                                  context=context):
            if  meeting['issue_change_ids']:
                return True
        return False
    
    def _msg_participants_check(self, cr, uid, ids, context=None):
        """ Function to check if the meeting have any change
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :raise exception:  It occurs when the meeting don't have an associated participants
        """
        raise osv.except_osv('Error :', _('The meeting must have at least an associated participants.'))
            
    def _check_participants(self, cr, uid, ids, context=None):
        """ Function to check if the meeting have any participants
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if exist participants false if not.
        :rtype: boolean
        """
        context= context or {};
        for meeting in self.read(cr, uid, ids, ['participants'], 
                                  context=context):
            if  meeting['participants']:
                return True
        return False
    
    def _check_duplicated_in_meeting(self, cr, uid, ids, context=None):
        """ Function to check if the meeting is duplicated
        :param self: The self object of class Python
        :param cr: A database cursor
        :param uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: Return true if the meeting is not duplicated.
        :rtype: boolean
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
        object_meeting = self.browse(cr,uid,ids)[0] #plan
        arr =[]
        for obj_meeting_item_id in object_meeting.issue_change_ids: 
            obj_change_item=self.pool.get('df.issue.change.meeting.approved').browse(cr,uid,obj_meeting_item_id['id']) #item_plan
            arr.append(obj_change_item.issue_change_id['id'])
        
        for elem in arr:
            if arr.count(elem)>1:
                return False
        return True
    
    
    _columns = {
      'date': fields.datetime('Date', required = True),
      'issue_change_ids':fields.one2many('df.issue.change.meeting.approved', 'issue_change_approve_id'),
      'participants':fields.many2many('hr.employee', 
                                        'df_issue_rel_human_resources_meeting',
                                     'id_human_resources', 'id_meeting', 'Participants', required = True),
      'agreements': fields.text('Agreements', required = True),
    }
    
        
    _defaults = {
      'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:00')
    }
    _constraints = [(_check_changes_ids, _msg_change_ids_check, ['issue_change_ids']),
                    (_check_participants, _msg_participants_check, ['participants']),
                    (_check_duplicated_in_meeting, _('There are duplicated change issues on meeting !!'), ['issue_change_ids'])]

df_issue_change_meeting()

class df_issue_change_meeting_approved(osv.osv):
    _name = 'df.issue.change.meeting.approved'
    _description = 'Change Meeting Approved'

    def _function_issue_change_not_urgent(self, cr, uid, ids,
                                             field_name, arg, context = None): 
        """ Function to get the evaluate change
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: List of changes id.
        :rtype: dict
        """    
        
        evaluations = self.pool.get('df.issue.evaluate.change').search(cr, 
                        uid, [ ('clasification', 'in', ['not urgent','urgent'])],
                         context = context)
                
        issue_changes = [eval.issue_change_id.id for eval in self.pool.get('df.issue.evaluate.change').browse(cr, uid, evaluations, context)]

        if ids:
            return dict((var_id, str(issue_changes)) for var_id in ids)
        return str(issue_changes)
    
    
    def _function_issue_change_approved(self, cr, uid, ids,
                                             field_name, arg, context = None):
        """ Function to get the approved change
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: List of changes id.
        :rtype: dict
        """
               
        approved = self.pool.get('df.issue.change.meeting.approved').search(cr, 
                         uid, [ ('meeting_aproved', '=', True)], context = context)
        
        issue_changes=[meeting.issue_change_id.id for meeting in self.pool.get('df.issue.change.meeting.approved').browse(cr, uid, approved, context)]
        
        if ids:
            return dict((var_id, str(issue_changes)) for var_id in ids)
        return str(issue_changes)
    
    
    def create(self, cr, uid, vals, context = {}):
        if vals['issue_change_id']:
            issue_change_id = vals['issue_change_id']
            if vals['meeting_aproved'] != True:
            
                self.pool.get('df.issue.change').write(cr, uid, [issue_change_id],
                                            {'state': 'rejected'}, context)
            else:
                self.pool.get('df.issue.change').write(cr, uid, 
                                                    [issue_change_id],
                                                {'state': 'evaluated'}, context)    

            return super(df_issue_change_meeting_approved, self).create(cr, uid, vals,
                                                             context)
    def write(self, cr, uid, ids, vals, context={}):
        record = self.browse(cr, uid, ids)[0]
        if 'meeting_aproved' in  vals and vals['meeting_aproved'] != True:
            
            self.pool.get('df.issue.change').write(cr, uid, 
                                                   [record.issue_change_id.id],
                                                {'state': 'rejected'}, context)
        else:
            self.pool.get('df.issue.change').write(cr, uid, 
                                                   [record.issue_change_id.id],
                                                {'state': 'evaluated'}, context)                                                   
        return super(df_issue_change_meeting_approved, self).write(cr, uid, 
                                                            ids, vals, context)
        
    
    _columns = {
      'meeting_aproved': fields.boolean('Approved', required=True),
      'issue_change_ids': fields.function(_function_issue_change_not_urgent,
                                     method = True,
                                   type = 'char'),
      'issue_change_approved_ids': fields.function(_function_issue_change_approved,
                                     method = True,
                                   type = 'char'),          
      'issue_change_id':fields.many2one('df.issue.change', 'Issue Change', 
                                        required=True),
      'issue_change_approve_id': fields.many2one('df.issue.change.meeting', '',
                                                 ondelete='cascade'),
      
      
      
    }

    _defaults = {
      'meeting_aproved' : lambda *a: False,
      'issue_change_ids': lambda self, cr, uid, 
                context: self._function_issue_change_not_urgent(cr, 
                                            uid, None, None, None, context),
      'issue_change_approved_ids': lambda self, cr, uid, 
                context: self._function_issue_change_approved(cr, 
                                            uid, None, None, None, context),
    }

df_issue_change_meeting_approved()
