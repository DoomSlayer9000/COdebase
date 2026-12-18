# -*- coding: utf-8 -*-
from df_issue_base import df_issue_constant
from osv import fields, osv
from tools.translate import _
import time
#from openerp.addons.account_coda.account_coda import _sql_constraints

AVAILABLE_STATES = [
    ('registered', 'Registered'),
    ('accepted', 'Accepted'),
    ('rejected', 'Rejected'),
    ('closed', 'Closed'),

]

CLASIFICATION = [
    ('urgent', 'Urgent'),
    ('significant', 'Significant'),
    ('standard', 'Standard'),
    ('minor', 'Minor')

]

AVAILABLE_STATES_ISSUE_CHANGE = [
    ('registered', 'Registered'),
    ('evaluated', 'Evaluated'),
    ('rejected', 'Rejected'),
    ('closed', 'Closed')
]

class df_change_base_request_evaluate(osv.osv):
    """         
    Defines the evaluation for a base change request
    """
    _name = 'df.change.base.request.evaluate'
    _description = 'df.change.base.request.evaluate'     
           
    def priority_calc(self, cr, uid, ids, impact, urgency):  
        """
        Function to calculate the priority of an issue change
        @param self: the self object of class Python
        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @return: Returns a dict that contains value for 'priority'.
        """
                           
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
        """
        This function get a list with the change evaluated
        @param self: the self object of class Python
        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param context: optional context arguments, like lang, time zone
        @return: Returns a list with then change evaluated
        """
        evaluate_change_ids = self.pool.get('df.change.base.request.evaluate').search(cr, uid, [], context=context)
        changes = [evaluate.change_base_id.id for evaluate in
                      self.pool.get('df.change.base.request.evaluate').browse(
                                    cr, uid, evaluate_change_ids, context)]

        if ids:
            return dict((var_id, str(changes)) for var_id in ids)
        return str(changes)
    
    def _function_change_base_request_with_changes_accept(self, cr, uid, ids,
                                            field_name, arg, context=None):
        """
        This function to get change request with at least one change accepted
        @param self: the self object of class Python
        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param context: optional context arguments, like lang, time zone
        @return: Returns a list with the change request that has at least one change accepted
        """
        
        changes = self.pool.get('df.change.base.request.item').search(cr,
                        uid, [ ('state', '=', 'accepted')], context=context)
        issue_changes = [change.change_base_request_id.id for change in self.pool.get('df.change.base.request.item').browse(cr, uid, changes, context)]

        if ids:
            return dict((var_id, str(issue_changes)) for var_id in ids)
        return str(issue_changes)
    
    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink for validate.
         @raise Error: It happens when you are deleting a change request and has a plan change associated
         @raise Error: It happens when you are deleting a eavuation and has a request change change associated
        """
        for element in ids :
            change_eval = self.pool.get('df.change.base.request.evaluate').browse(cr,
                                                 uid,element)
            ls =self.pool.get('df.change.base.request.plan').search(cr, uid, 
                             [('change_ids.id', '=',change_eval.change_base_id.id)])
            l=len(ls)
            if l != 0:
                raise osv.except_osv(_('Error ! '),_("""Can not delete evaluation, because it have a Change Plan"""))                        
            elif change_eval.change_base_id.state == 'closed':
                raise osv.except_osv(_('Error ! '),_("""Can not delete evaluation, because it have an Issue Change Closed"""))              
               
            else:
                data = {'state': 'registered'}
                self.pool.get('df.change.base.request').write(cr, uid, 
                                        [change_eval.change_base_id.id], data,context)
        return super(df_change_base_request_evaluate, self).unlink(cr,uid, ids)
    
    _columns = {
            'name': fields.text('Evaluation', size=128,
                                     help="Evaluation of the change."),
            'urgency': fields.float('Urgency'),
            'impact': fields.selection(df_issue_constant.IMPACTS, 'Impact',
                                        size=6),
            'priority': fields.char("Priority", size=128,
                                         readonly=True),
            'change_ids': fields.function(_function_change_evaluated,
                                 method=True, type='char', required=True),
            'change_base_ids': fields.function(_function_change_base_request_with_changes_accept,
                                     method=True,
                                   type='char'),
            'change_base_id':fields.many2one('df.change.base.request', 'Change Request'
                                    , domain=[('state', '=', 'registered')])          
    }
    
    _defaults = {
                 
            'impact': lambda *args: 'low',
            'change_ids': lambda self, cr, uid,
                context: self._function_change_evaluated(cr,
                                            uid, None, None, None, context),
            'change_base_ids': lambda self, cr, uid,
             context: self._function_change_base_request_with_changes_accept(cr,
                                             uid, None, None, None, context),
            'impact': 'low',
            'urgency': 1,
        
    }
    
df_change_base_request_evaluate()

class df_change_base_request_item(osv.osv):
    """         
    Defines the change items that conforms a change request
    """
    _name = 'df.change.base.request.item'
    _description = 'change item requested '
    
    def case_accept(self, cr, uid, ids, *args):
        """ Function executed when a change is accepted
        @param self: the self object of class Python
        @param cr: a database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of IDs                 
        @return: Returns a dictionary with state of change in accepted   
        """
        self.write(cr, uid, ids, {'state': 'accepted', 'acceptance_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        return True
    
    def case_reject(self, cr, uid, ids, *args):
        """ Function executed when a change is rejected
        @param self: the self object of class Python
        @param cr: a database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of IDs                 
        @return: Returns a dictionary with state of change in rejected  
        """
        self.write(cr, uid, ids, {'state': 'rejected'})
        return True
    
    def case_close(self, cr, uid, ids, *args):
        """ Function executed when a change is closed
        @param self: the self object of class Python
        @param cr: a database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of IDs                 
        @return: Returns a dictionary with state of change in closed  
        """
        self.write(cr, uid, ids, {'state': 'closed', 'closed_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        return True
    
    
     
    _columns = {
            'name': fields.text('Description', size=128, required=True),
            'type': fields.selection(df_issue_constant.TYPES, 'Type', size=15,
                                                             required=True),
            
            'clasification': fields.selection(CLASIFICATION, 'Clasification',
                                                    size=15, required=True),
            'causes': fields.text('Causes', size=128,
                                 help="Causes of the change.", required=True),
            'state': fields.selection(AVAILABLE_STATES, 'State', size=16,
                                                                 readonly=True,
            help='The state is set to \'Registred\', when a change is created.\
                    \nIf there are acepted  \'Acepted\'.\
                    \nIn case of rejection  \'Rejected\'.\
                    \nIf the change is solved is \'Closed\'.'),
            'estimated_time': fields.float('Estimated time', required=True,
                            help=_('Estimated time in hours to make the change')),
            'acceptance_date': fields.datetime('Acceptance Date'),
            'creation_date': fields.datetime('Create Date'),
            'closed_date': fields.datetime('Closed Date'),
            'change_base_request_id':fields.many2one('df.change.base.request',
                                    'Base Change Request', ondelete='cascade'),
            'id_change_base_request_plan':fields.many2one('df.change.base.request.plan',
                                                'Base Change Request Plan'),
            
    }       
    _defaults = {
                 
            'state': lambda *a: 'registered',
            'creation_date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
            
        
    }
    
df_change_base_request_item()

class df_change_base_request(osv.osv):
    """         
    Defines the change request
    """
    _name = 'df.change.base.request'
    _description = 'df_change_base_request'
    
    def case_close(self, cr, uid, ids, *args):
        """ Function executed when a change request is closed
        @param self: the self object of class Python
        @param cr: a database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of IDs                    
        """
        change_request = self.browse(cr, uid, ids[0])

        for change in change_request.change_ids:
            change.case_close(cr, uid, change.id)   
            
        self.write(cr, uid, ids, {'state': 'closed'})
        
    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink for validate.
         @raise Error: It happens when you are deleting a change request and has a evaluation associated
        """
        for element in ids :
            re = self.pool.get('df.change.base.request.evaluate').search(cr, uid,[('change_base_id', '=', element)])
            if re  : 
                raise osv.except_osv(_(""" Error ! """), "Can not delete change request, because it had one evaluation associated")
               
        return super(df_change_base_request, self).unlink(cr,uid, ids)
  
    _columns = {
            'name': fields.char('Subject', size=128, required=True),
            'description': fields.text('Description', size=128, required=True),
            'creation_date': fields.datetime('Create Date', required=True),
            'change_ids':fields.one2many('df.change.base.request.item',
                                                     'change_base_request_id', ondelete='cascade'),
            'partner_id': fields.many2one('res.partner', 'Client',
                                                            required=True),
            'state': fields.selection(AVAILABLE_STATES_ISSUE_CHANGE, 'State',
                                                                    size=16,
                                                                 readonly=True,
            help='The state is set to \'Registred\', when a case is created.\
                    \nIf there are evaluated  \'Evaluated\'.\
                    \nIf the change is solved is \'Closed\'.'),
            
    }
    
    _sql_constraints = [
        ('subject_uniq', 'unique (name,partner_id)', _('Duplicated Change Subject for this client!'))
    ]
    
    _defaults = {
                 
            'state': lambda *a: 'registered'     
    }
    
df_change_base_request()
