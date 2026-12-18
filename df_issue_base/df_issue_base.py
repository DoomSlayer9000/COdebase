# -*- coding: utf-8 -*-
'''
Created on 06/06/2012

:author: Desoft SSP
'''

from osv import osv
from osv import fields
import time
from datetime import datetime
from openerp.tools.translate import _
from openerp import pooler
from crm.crm import crm_case

SOLUTIONS = [
        ('solved', 'Solved'),
        ('partially', 'Partially Solved'),
        ('unsolved', 'Unsolved'),
        ]

class df_issue_base(osv.osv):
    """ Class that inherits from df.issue to add fields 
        to control the incident. 
    """
    DATE_FORMAT = '%Y-%m-%d %H:%M:00'

    _name = 'df.issue.base'
    _description = 'Issue Base'
    _inherits = {'df.issue': 'issue_base_id'}
    _rec_name = "ref"
    
    def _function_get_work_team_category(self, cr, uid, ids, field_name, arg,
                                          context = None):
        """ Function to get the work team category that was defined in configuration
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param field_name: field_name
        :param date: creation date of incident
        :return: Return a list of id of work team.
        :rtype: dict
        """
        obj=self.pool.get('df.issue.configuration')
        conf_ids=obj.search(cr,uid, [] , context=context)
        conf_obj=obj.browse(cr,uid,conf_ids, context={})[0]
        
        work_team_ids=[]        
        work_team_category=[conf_obj.work_team_category_id.id]
        work_team_ids.append(work_team_category)       
        
        if ids:
            return dict((var_id, str(work_team_ids)) for var_id in ids)
        return str(work_team_ids)
    
    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink for validate if
         the issue have associate services orders.
        """
        for element in ids :
            so = self.pool.get('df.issue.base.service.order').search(cr, uid, [('issue_base_id', '=', element)])
            if so  : 
                raise osv.except_osv(_('Error ! '), _('You cannot delete ,there are associated Service Orders'))
        self.pool.get('df.issue').unlink(cr, uid, ids)   
#        return super(df_issue_base, self).unlink(cr, uid, ids)


    def onchange_solution_time_calc(self, cr, uid, ids, solution_date, date):
        """ Function to update the view with the calculations of the time invested
           in the solution and close the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param date solution_date: solution date of incident
        :param date date: creation date of incident
        :return: Returns a dict that contains value for 'solution_time' and 'close_time' fields.
        :rtype: dict
        """
        
        return self.pool.get('df.issue').onchange_solution_time_calc(cr,
                                             uid, ids, solution_date, date)
        
    def onchange_response_time_calc(self, cr, uid, ids, response_date, date):
        
        """ Function to update the view with the calculations of the time 
           spent in responding to the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param date response_date: response date of incident
        :param date date: creation date of incident
        :return: Returns a dict that contains value for 'response_time' field.
        :rtype: dict
        """
        return self.pool.get('df.issue').onchange_response_time_calc(cr,
                                             uid, ids, response_date, date)   
        
    # FIXME Esto es para solucionar la NC 0004658 ,verificar sea la via correcta 
    def onchange_closed_time_calc(self, cr, uid, ids, date_closed, date):
        """ Function to update the view with the  calculating the time 
            taken to close the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param date date_closed: closed date of incident
        :param date date: creation date of incident
        :return: Returns a dict that contains value for 'close_time' field.
        :rtype: dict
        """
        
        return self.pool.get('df.issue').onchange_closed_time_calc(cr,
                                             uid, ids, date_closed, date)     
        
    def call_scalate_wizard(self, cr, uid, context):
        """Call a wizard for escalate case to parent level
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param context: optional context arguments, like lang, time zone
        """ 
       
        return {
          'name': _('Select Work Team to escalate'),
          'view_type': 'form',
          'view_mode': 'form',
          'res_model':'df.issue.base.case.escalate.wizard',
          'action':'df_action_issue_base_case_escalate_wizard',
          'type': 'ir.actions.act_window',
          'target':'new',
          'context':context,
          'domain':[('section_id.parent_id', '=', context['section_id'])]
        }

    def case_escalate(self, cr, uid, ids, context = {}, *args):
        """Escalates case to parent level
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :raise exception: It occurs when the issue are already at the top level and can't escalate
        """     
        
        for case in self.browse(cr, uid, ids):
                        
            if case.section_id:
                section_ids = self.pool.get('crm.case.section').search(cr, uid,
                                  [('parent_id', '=', case.section_id.id),
                                   ])
                #('category', '=', 'support')
                
                        
            if section_ids:
                context['section_id'] = case.section_id.id
                context['issue_id'] = case.id
                context['level'] = case.level
                return self.call_scalate_wizard(cr, uid, context)
               
            else:
                raise osv.except_osv(_(""), _("You can not escalate, \
you are already at the top level regarding \
your work-team category."))       
            
        return True
    
    def case_cancel(self, cr, uid, ids, *args):
        """Function that Cancel the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """  
        issue = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue').case_cancel(cr, uid, [issue.issue_base_id.id], *args)
    
    def case_pending(self, cr, uid, ids, *args):
        """Function that put pending the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
          
        issue = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue').case_pending(cr, uid, [issue.issue_base_id.id], *args)
    
    
    def case_reset(self, cr, uid, ids, *args):
        """Function that Reset the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        issue = self.browse(cr, uid, ids)[0]  
        order_id = self.pool.get('df.issue.base.service.order').search(cr, uid, 
                        [ ('so_result', '=', 'solved'), ('issue_base_id', 'in', ids)])
        context = {}

        for servi_order in self.pool.get('df.issue.base.service.order').browse(cr, uid,
                                                         order_id, context):
                                               
            self.pool.get('df.issue.base.service.order').write(cr, uid,
                                                               [servi_order.id],
                                {'so_result': 'unsolved', 'state': 'closed', 
                                'date_end': time.strftime('%Y-%m-%d %H:%M:00')},
                                                                context) 
        return self.pool.get('df.issue').case_reset(cr, uid, [issue.issue_base_id.id], *args)
    
    
    def _get_requester(self,cr,uid,context):                   
        employee_ids = self.pool.get('hr.employee').search(cr, uid, [('user_id.id','=',uid)])        
        return employee_ids[0] 
    
    def case_close(self, cr, uid, ids, *args):
        """Function that close the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :raise exception: It occurs when the issue don't have response date or solution date or response.
        """
        issue = self.browse(cr, uid, ids)[0]
        errors = []
        if not issue.response_date:
            errors.append(_("""- Must enter a value to the response date \
field."""))
        if not issue.solution_date:
            errors.append(_("""- Must enter a value to the solution \
date field."""))
        if not len(issue.response_ids):
            errors.append(_("""- Must enter a value to the response field."""))

        if len(errors): 
                raise osv.except_osv(_("You cannot close issue [%s].") % \
                                     issue.id, "\n".join(errors))
       
        self.write(cr, uid, [issue.id], {'state': 'done',
                         'date_closed': time.strftime('%Y-%m-%d %H:%M:%S'), })
        
        pool = pooler.get_pool(cr.dbname)
        
#        resource_ids = self.pool.get('resource.resource').search(cr, uid, 
#                        [ ('user_id', '=', uid)])
#        
#        resource_id = resource_ids[0]                     
#        
#        employee_ids = self.pool.get('hr.employee').search(cr, uid, 
#                        [ ('resource_id', '=', resource_id)])
#        employee_id = employee_ids[0]          

#        employee_id = self._get_requester(cr, uid, context={}) 

        employee_ids = self.pool.get('hr.employee').search(cr, uid, [('user_id.id','=',uid)])
        
        employee_id = employee_ids[0]       
                            
        values = {'responsible_employee_id': employee_id, 'so_result': 'solved', 
                      'contact_date': time.strftime('%Y-%m-%d %H:%M:00'),
                      'date_end': time.strftime('%Y-%m-%d %H:%M:00'),                      
                      'name': 'Respuesta dada por la Base de Conocimiento',
                      'issue_base_id': issue.id, 'state':'done',
                      'comments': 'Respuesta dada por la Base de Conocimiento'}
        pool.get('df.issue.base.service.order').create(cr, uid, values)

        order_id = self.pool.get('df.issue.base.service.order').search(cr, uid, 
                        [ ('issue_id', 'in', ids), ('state', 'in', ['draft',
                                                                   'open'])])  
        context = {}

        for servi_order in self.pool.get('df.issue.base.service.order').browse(cr, uid,
                                                         order_id, context):                                
            self.pool.get('df.issue.base.service.order').write(cr, uid,
                                [servi_order.id], {'state': 'closed'}, context) 

        issue = self.browse(cr, uid, ids)[0]
        
        close_time_var = self.pool.get('df.issue').onchange_closed_time_calc(cr, uid, [issue.id],
                        issue.date_closed, issue.date)['value']['close_time']
        
              
        data = {'state': 'done', 'solution':'solved',
                'close_time': close_time_var}
        
        self.write(cr, uid, [issue.id], data) 
            
        return True
    
    def create(self, cr, uid, vals, context = {}):
        """
        Create a new record for the model and do some validation.

        The values for the new record are initialized using the ``vals``.
        

        :param cr: database cursor
        :param user: current user id
        :type user: integer
        :param vals: field values for new record, e.g {'field_name': field_value, ...}
        :type vals: dictionary
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: id of new record created
        :raise AccessError: * if user has no create rights on the requested object
                            * if user tries to bypass access rules for create on the requested object
        :raise ValidateError: if user tries to enter invalid value for a field that is not in selection
        :raise UserError: if a loop would be created in a hierarchy of objects a result of the operation (such as setting an object as its own parent)

        
        """
        
        
        context['response_var'] = []
        context['solution_var'] = []
        context['create_var'] = []
        ids = []
         
                                                
        if 'response_date' in vals:
            context['response_var'] = vals['response_date']
        if 'solution_date' in vals:
            context['solution_var'] = vals['solution_date']
        if 'date' in vals:
            context['create_var'] = vals['date']   
        
        errors_valid = self.pool.get('df.issue')._check_date(cr, uid, ids, context)        
        if errors_valid:
            raise osv.except_osv(_('Error ! You can not save the incident'), "\n".join(errors_valid))
        
        date = time.strftime('%Y-%m-%d').split('-')
        code = 'df_issue_base-' + str(date[0])
        sequence_name = code
        prefix = 'INB-'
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
           
        return super(df_issue_base, self).create(cr, uid, vals, context)
    
    
    def write(self, cr, uid, ids, vals, context = {}):
        """ Override function write to 
            specifying the field secuence and do some validation.
            :param cr: database cursor
        :param user: current user id
        :type user: integer
        :param ids: object id or list of object ids to update according to **vals**
        :param vals: field values to update, e.g {'field_name': new_field_value, ...}
        :type vals: dictionary
        :param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: True
        :raise AccessError: * if user has no write rights on the requested object
                            * if user tries to bypass access rules for write on the requested object
        :raise ValidateError: if user tries to enter invalid value for a field that is not in selection
        :raise UserError: if a loop would be created in a hierarchy of objects a result of the operation (such as setting an object as its own parent)
        """
             
        record = self.browse(cr, uid, ids)[0]
        
        context['response_var'] = []
        context['solution_var'] = []
        context['create_var'] = []
                 
                                                
        if 'response_date' in vals:
            context['response_var'] = vals['response_date']
        else:
            if record.response_date:
                context['response_var'] =  record.response_date
        if 'solution_date' in vals:
            context['solution_var'] = vals['solution_date']
        else:
            if record.solution_date:
                context['solution_var'] = record.solution_date
        if 'date' in vals:
            context['create_var'] = vals['date']
        else:
            if record.date:
                context['create_var'] = record.date
        
        errors_valid = self.pool.get('df.issue')._check_date(cr, uid, ids, context)
                
        if errors_valid:
            raise osv.except_osv(_('Error ! You can not save the incident'), "\n".join(errors_valid))
        if not record.ref or record.ref == None:
            date = time.strftime('%Y-%m-%d').split('-')
            code = 'df_issue_base-' + str(date[0])
            sequence_name = code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name', '=', sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid,
                                                              seq_id, 'id=%s')
            vals['ref'] = seq_number
            return super(df_issue_base, self).write(cr, uid, ids, vals,
                                                     context)                     
        return super(df_issue_base, self).write(cr, uid, ids, vals, context) 
     
    def find_article_in_kb(self, cr, uid, ids, context = None):
        res = self.read(cr, uid, ids, ['description'], context=context)[0]['description'].split()
        #related= self.pool.get('df.issue.article').search(cr, uid,[('tags', 'in', res)])
        related= self.pool.get('df.issue.article').search(cr, uid,[('id', 'in', ['7', '13', '42', '666'])])
        
        
        return {
            'type': 'ir.actions.act_window',
            'name':  _('Find Article in KB'),
            'view_mode': 'tree',
            'res_model': 'df.issue.article',
            'domain': [('validated','=',True)],
            'target': 'new',
            'context': context,
            'flags': {'search_view': True, 'selectable': True},
            'view_ref': 'df_article_search_view'
        }  

    
    _columns = {
        
        'ref': fields.char('Reference', size = 128, readonly = True,
                            store = True),
        'reported_by': fields.char('Reported by', size = 128),
        'response_ids': fields.many2many('df.issue.response',
                                          'df_issue_response_rel',
                                           'response_id', 'issue_base_id',
                                            'Responses'),
        'work_team_category_id': fields.function(_function_get_work_team_category,
                                       method=True,  type='char'), 

    }

    _defaults = {
        'state': 'draft',
        'receives_id': lambda self, cr, uid, c: uid,
        'impact': 'low',
        'priority': '4',
       # 'channel_id': 2,
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'level': 1,
        'work_team_category_id': lambda self, cr, uid, 
                    context: self._function_get_work_team_category(cr, uid,
                                                 None, None, None, context),
    }

    _auto = True


df_issue_base()