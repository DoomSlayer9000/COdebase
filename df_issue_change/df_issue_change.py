# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
from openerp.tools.translate import _
import time


AVAILABLE_STATES = [
    ('urgent', 'Urgent'),
    ('not urgent', 'Not Urgent'),
]

class df_issue_evaluate_change(osv.osv):
    """         
    Inherits from df.change.base.request.evaluate
    Defines the evaluation for a change request
    """
    _name = 'df.issue.evaluate.change'
    _description = 'df.issue.evaluate.change'
    _inherits = {'df.change.base.request.evaluate' : 'issue_change_base_evaluate_id'}
    
    def _function_change_support_evaluated(self, cr, uid, ids, field_name, arg,
                                    context=None):
        """
        Function to find the change requests evaluated
        :param self: the self object of class Python
        :param cr: cursor to database
        :param integer uid: id of current user
        :param array ids: list of ids for which name should be read
        :param array field_name: list of function fields.
        :param arg: other arguments
        :param dict context: context arguments, like lang, time zone         
        :return: returns a dict with the ids of the evaluated change requests founded
        :rtype: dict
        """
        evaluate_change_ids = self.pool.get('df.issue.evaluate.change').search(
                                                cr, uid, [], context=context)
        changes = [evaluate.issue_change_id.id for evaluate in
                      self.pool.get('df.issue.evaluate.change').browse(cr, uid,
                                             evaluate_change_ids, context)]

        if ids:
            return dict((var_id, str(changes)) for var_id in ids)
        return str(changes)
    
    def issue_change_priority_calc(self, cr, uid, ids, aux):
        """
        Function to calculate the priority of an issue change
        :param self: the self object of class Python
        :param cr: cursor to database
        :param integer uid: id of current user
        :param array ids: list of ids for which name should be read
        :param dict aux: dict with the change ids associated to the current issue change      
        :return: returns a priority classification (urgent, not urgent) 
        :rtype: string
        """
        suma = 0
        index = 0
        prom = 0 
        clasif = 'not urgent'
        clasification = {'urgent':4, 'significant':3, 'standard':2, 'minor':1} 
        
        if aux == {}:   
            change_issue = self.pool.get('df.issue.change').browse(cr, uid, ids)        
            for change in change_issue.change_ids:
                if change.state == 'accepted':
                    suma = suma + clasification[change.clasification]
                    index = index + 1
        else:
            cont = 0
            while index < len(aux):
                change_issue = self.pool.get('df.issue.change.change').browse(cr,
                                            uid, [aux[index][1]])[0]  
                
                if change_issue.state == 'accepted' and aux[index][2]:
                        suma = suma + clasification[aux[index][2]['clasification']]
                        cont = cont + 1
                index = index + 1
            index = cont    
        if index != 0:
                prom = suma / index
               
                if prom > 3:
                    clasif = 'urgent'
                else:
                    clasif = 'not urgent'            
        return clasif

    def _function_issue_change_with_changes_accept(self, cr, uid, ids,
                                             field_name, arg, context=None):
        """
        Function to find the change requests with changes accepted
        :param self: the self object of class Python
        :param cr: cursor to database
        :param integer uid: id of current user
        :param array ids: list of ids for which name should be read
        :param field_name: list of function fields.
        :param arg: other arguments
        :param dict context: context arguments, like lang, time zone         
        :return: returns a dict with the ids of the change requests founded (change requests with at least one change accepted)
        :rtype: dict
        """
        changes = self.pool.get('df.issue.change.change').search(cr,
                        uid, [ ('state', '=', 'accepted')], context=context)
        issue_changes = [change.issue_change_id.id for change in self.pool.get('df.issue.change.change').browse(cr, uid, changes, context)]

        if ids:
            return dict((var_id, str(issue_changes)) for var_id in ids)
        return str(issue_changes)

    def create(self, cr, uid, vals, context={}):        
        """ 
        Overrides the function to create the issue change evaluation object       
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in        
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the create function of the superclass with the vals of the current model.             
        """
        issue_change_id = vals['issue_change_id']
        self.pool.get('df.issue.change').write(cr, uid, [issue_change_id],
                                            {'state': 'evaluated'}, context)
        aux = {}
        vals['clasification'] = self.issue_change_priority_calc(cr, uid,
                                                          issue_change_id, aux)
        return super(df_issue_evaluate_change, self).create(cr, uid, vals,
                                                             context)
    def unlink(self, cr, uid, ids, context=None):        
        """ 
        Overrides the function to remove the issue change evaluation object    
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs        
        :param dict context: context arguments, like lang, time zone
        :return: Returns a call to the unlink function of the superclass
        :raise exception: if the evaluation has a related changes plan
        :raise exception: if the evaluation has an issue change in state closed
        """
        for element in ids :
            change_eval = self.pool.get('df.issue.evaluate.change').browse(cr,
                                                 uid, element)
            ls = self.pool.get('df.issue.change.plan').search(cr, uid,
                             [('change_ids.id', '=', change_eval.issue_change_id.id)])
            l = len(ls)
            if l != 0:
                raise osv.except_osv(_('Error ! '), _('Can not delete evaluation, because it has a related Change Plan '))                        
            elif change_eval.issue_change_id.state == 'closed':
                raise osv.except_osv(_('Error ! '), _('Can not delete evaluation, because it has an Issue Change in state Closed'))              
    
            else:
                data = {'state': 'registered'}
                self.pool.get('df.issue.change').write(cr, uid,
                                        [change_eval.issue_change_id.id], data, context)
        return super(df_issue_evaluate_change, self).unlink(cr, uid, ids)
            
    _columns = {                
            'name': fields.text('Evaluation', size=128,
                                     help="Evaluation of the change."),
            'change_ids': fields.function(_function_change_support_evaluated,
                                          method=True,
                                   type='char'),
            'issue_change_ids': fields.function(_function_issue_change_with_changes_accept,
                                     method=True,
                                   type='char'),
            'issue_change_id':fields.many2one('df.issue.change', 'Issue Change'
                                    , required=True, domain=[('state', '=', 'registered')]),
            'clasification': fields.selection(AVAILABLE_STATES,
                                'Issue Change Clasification', size=10, readonly=True, store=True),
    }

    _defaults = {

            'change_ids': lambda self, cr, uid,
                context: self._function_change_support_evaluated(cr,
                                            uid, None, None, None, context),
            'issue_change_ids': lambda self, cr, uid,
                context: self._function_issue_change_with_changes_accept(cr,
                                            uid, None, None, None, context),


    }

df_issue_evaluate_change()

class df_issue_change_change(osv.osv):
    """         
    Inherits from df.change.base.request.item
    Defines the change items that conforms a change request
    """
    _name = 'df.issue.change.change'
    _description = 'change'
#    _inherit = 'df.change.base.request.item'
    _inherits = {'df.change.base.request.item' : 'issue_change_request_item_id'}
    
    def case_close(self, cr, uid, ids, *args):
        """ 
        Function executed when a change is closed, call the model write method to update some fields(state and closed date)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                    
        """
        change = self.browse(cr, uid, ids[0])
        for val in self.browse(cr, uid, ids):
            if val.state == 'accepted':  
                if val.problem:
                    change.problem.case_close(cr, uid, [change.problem.id])

                self.write(cr, uid, [val.id], {'state': 'closed',
                        'closed_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        
    def case_close_button(self, cr, uid, ids, *args):
        """ 
        Function executed when a change is closed, call the model write method to update some fields(state and closed date)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                    
        """
        change = self.browse(cr, uid, ids[0])
        self.write(cr, uid, ids, {'state': 'closed',
                        'closed_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        
    def case_accept(self, cr, uid, ids, *args):
        """ 
        Function executed when a change is accepted
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                 
        :return: Returns a call to the case_accept function of the superclass with the id of the current change as parameter   
        """
        change = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.change.base.request.item').case_accept(cr,
                                                    uid, [change.id], *args)
    
    def case_reject(self, cr, uid, ids, *args):
        """ 
        Function executed when a change is rejected
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                 
        :return: Returns a call to the case_reject function of the superclass with the id of the current change as parameter   
        """
        change = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.change.base.request.item').case_reject(cr,
                                                     uid, [change.id], *args)
        
   
    _columns = {
#            'name': fields.text('Description', size=128,required = True),
            'problem': fields.many2one('df.issue.problem', 'Problem',
                                domain="[('state','in',['active','error'])]",
                                    help='Problem associated with change'),
            
            'issue_change_id':fields.many2one('df.issue.change',
                                               'Issue Change', required=True, ondelete='cascade'),
            'id_issue_change_plan':fields.many2one('df.issue.change.plan',
                                                        'Issue Change Plan'),

    }

   

df_issue_change_change()

class df_issue_change(osv.osv):
    """         
    Inherits from df.change.base.request
    Defines the change request
    """
    
    _name = 'df.issue.change'
    _description = 'df_issue_change'
    _inherits = {'df.change.base.request' : 'issue_change_base_id'}

    def _auto_init(self, cr, context=None):
        super(df_issue_change, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_change_uniq'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "issue_change_uniq" ON df_issue_change (upper(ref))')

    def case_evaluate(self, cr, uid, ids, *args):
        """ 
        Function executed when a change request is evaluated, call the model write method to update some fields(state)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                    
        """
        self_change = self.pool.get('df.issue.change').browse(cr, uid, ids[0])

        for change in self_change.change_ids:
            change.case_accept(cr, uid, [change.id])

        self.write(cr, uid, ids, {'state': 'evaluated'})

    def case_close_button(self, cr, uid, ids, *args):
        """ 
        Function executed when a change request is closed, call the model write method to update some fields(state)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                    
        """
        change_request = self.browse(cr, uid, ids[0])

        for change in change_request.change_ids:
            change.case_close_button(cr, uid, change.id)   
            
        self.write(cr, uid, ids, {'state': 'closed'})        

    def case_close(self, cr, uid, ids, *args):
        """ 
        Function executed when a change request is closed, call the model write method to update some fields(state)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs                    
        """
        change_request = self.browse(cr, uid, ids[0])
        
        for change in change_request.change_ids:
            change.case_close(cr, uid, change.id)
    
        self.write(cr, uid, ids, {'state': 'closed'})
        
    def create(self, cr, uid, vals, context = {}):
        """ 
        Overrides the function to create the issue change object    
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in        
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the create function of the superclass with the vals of the current model.            
        """                        
        date = time.strftime('%Y-%m-%d').split('-')
        code = 'df_issue_change-' + str(date[0])
        sequence_name = code
        prefix = 'CAM-'
        suffix = '-' + str(date[0])
        sequence_type_ids = self.pool.get('ir.sequence.type').search(cr, uid,
                                                     [('code', '=', code)])
        if not sequence_type_ids:
            self.pool.get('ir.sequence.type').create(cr, uid,
                                         {'name':sequence_name , 'code':code})
        
        sequence_ids = self.pool.get('ir.sequence').search(cr, uid,
                         [('code', '=', code), ('name', '=', sequence_name) ])
        if not sequence_ids:
            self.pool.get('ir.sequence').create(cr, uid,
                         {'name':sequence_name, 'code':code, 'suffix' :suffix, 'prefix' :prefix})

        number = self.pool.get('ir.sequence').get(cr, uid, code)
        vals['ref'] = number
           
        return super(df_issue_change, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context={}):        
        """ 
        Overrides the function to write the issue change object      
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs    
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the write function of the superclass with the vals of the current model
        """
        record = self.browse(cr, uid, ids)[0]
        if record.state == 'evaluated':
            evaluation_id = self.pool.get('df.issue.evaluate.change').search(cr, uid,
                                    [('issue_change_id', '=', record.id)])[0]
            aux = {}
            if  'change_ids' in vals:
                aux = vals['change_ids']    
                priority = self.pool.get('df.issue.evaluate.change').issue_change_priority_calc(cr, uid, record.id, aux)
                self.pool.get('df.issue.evaluate.change').write(cr, uid,
                    [evaluation_id], {'clasification': priority}, context)
        
        if not record.ref or record.ref == None:
            date = time.strftime('%Y-%m-%d').split('-')
            code = 'df_issue_change-' + str(date[0])
            sequence_name = code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name', '=', sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid,
                                                              seq_id, 'id=%s')
            vals['ref'] = seq_number
             
        return super(df_issue_change, self).write(cr, uid, ids, vals,
                                                            context) 
    def unlink(self, cr, uid, ids, context=None):        
        """ 
        Overrides the function to remove the issue change object     
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs        
        :param dict context: context arguments, like lang, time zone
        :return: Returns a call to the unlink function of the superclass
        """
        self.pool.get('df.change.base.request').unlink(cr, uid, ids)
                        
    def _msg_change_ids_check(self, cr, uid, ids, context=None):
        """ 
        Function to check if a selected incident has changes associated
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :raise exception: if the selected incident does not have associated changes
        """
        raise osv.except_osv('Error :', _('The incident must have at least an associated change.'))
            
    def _check_changes_ids(self, cr, uid, ids, context=None):
        """ 
        Function to check if the current change request has change items associated
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :return: boolean, True if the change request has change items or False if not
        """
        context = context or {};
        for changes in self.read(cr, uid, ids, ['change_ids'],
                                  context=context):
            if  changes['change_ids']:
                return True
        return False
    
#    def unlink(self, cr, uid, ids, context=None):
#        for element in ids :
#            so = self.pool.get('df.issue.change.change').search(cr, uid, [('issue_change_id', '=', element)])
#            if so  : 
#                raise osv.except_osv(_('Error ! '), _('You cannot delete the change issue ,there are associated Changes'))
#               
#        return super(df_issue_change, self).unlink(cr, uid, ids)
    
    
    _columns = {               
            'ref': fields.char('Reference', size=128, readonly = True,
                            store = True),
            'change_ids':fields.one2many('df.issue.change.change',
                                         'issue_change_id', required=True , ondelete='cascade'),
    }
    
    _constraints = [(_check_changes_ids, _msg_change_ids_check, ['change_ids']), ]
    _defaults = {

            'state': lambda *a: 'registered',
            
    }

df_issue_change()
