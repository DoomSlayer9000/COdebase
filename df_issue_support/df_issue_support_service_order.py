'''
Created on 03/07/2012

@author: kalandraka
'''

from osv import osv
from osv import fields
from openerp import pooler
import time
from tools.translate import _
'''
 Open ERP Model    
'''
class df_issue_support_service_order(osv.osv):
    """         
    Inherits from df.issue.service.order.base.
    Defines the service order for the df_issue_support module
    """
    _name = 'df.issue.support.service.order'
    _description = 'Service Order'
    _inherits = {'df.issue.service.order.base': "issue_service_order_id"}
    _rec_name = "order_no"
    
    def save_Object(self, cr, uid, ids, vals, context={}):
        """ 
        Function to save the service order object
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone
        :rtype: dict
        :return: Returns a dict that contains a type value equals to 'ir.actions.act_window_close'
        """
        super(df_issue_support_service_order, self).write(cr, uid, ids, vals,
                                                          context)
        return {'type': 'ir.actions.act_window_close'}
           
    def create(self, cr, uid, vals, context={}):                
        """ 
        Overrides the function to create the service order object    
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in        
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the create function of the superclass with the vals of the current model.     
        :raise exception: if the service order can not be solved
        :raise exception: if there is already an open service order for the selected issue
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context=context)
        context['lang'] = user.context_lang 
                
        issue_ = self.pool.get('df.issue.support').browse(cr, uid,
                                            vals['issue_support_id'], context=context)
        # Update solution on issue
        if 'so_result' in vals and vals['so_result']:
                self.pool.get('df.issue.support').write(cr, uid,
                                                     [vals['issue_support_id']],
                            {'solution': vals['so_result']}, context)
        
        # Issue times calculation section 
        if not issue_.response_date and vals['contact_date']:          
            response_time = self.pool.get('df.issue.support').onchange_response_time_calc(cr, uid,
                                     [vals['issue_support_id']] , vals['contact_date'],
                                     issue_.date)['value']['response_time'] 
            self.pool.get('df.issue.support').write(cr, uid,
                    [vals['issue_support_id']], {'response_date': vals['contact_date'],
                                    'response_time': response_time}, context)       
             
        # END issue times calculation section
        
        
        
        if vals['so_result'] == "solved":   
            errors = []
            if  not issue_.response_date and not 'contact_date' in vals \
                 or 'contact_date' in vals and vals['contact_date'] == False:
                errors.append(_("- Must enter a value to the contact date field."))
                
            if not 'date_end' in vals:
                errors.append(_("- Must enter a value to the end date field."))
                
            if vals['name'] != "Respuesta dada por la Base de Conocimiento":
                if 'issue_activity_ids' in vals and not vals['issue_activity_ids']:
                    errors.append(_("""- Must enter a value to activity field."""))
                else:
                    index = 0
                    resp_list = []
                    while index < len(vals['issue_activity_ids']):
                        if vals['issue_activity_ids'][index][2]['done']  and  vals['issue_activity_ids'][index][2]['solved']:
                            resp_list.append(str(vals['issue_activity_ids'][index][2]['name']))
        
                        index = index + 1
                
                    resp = ".".join(resp_list)
 
                                                      
            if len(errors): 
                raise osv.except_osv(_("Can not be solved service order"),
                                      "\n".join(errors))
                
                       
            if not issue_.solution_date and vals['date_end'] and \
              'so_result' in vals and vals['so_result'] == 'solved':
                self.pool.get('df.issue.support').write(cr, uid,
                                                         [vals['issue_support_id']],
                                        {'solution_date': vals['date_end']},
                                                                     context)
                solution_time = self.pool.get('df.issue.support').onchange_solution_time_calc(cr,
                                uid, [vals['issue_support_id']], vals['date_end'],
                                         issue_.date)['value']['solution_time']
                close_time = self.pool.get('df.issue.support').onchange_closed_time_calc(cr,
                                uid, [vals['issue_support_id']] , vals['date_end'],
                                              issue_.date)['value']['close_time']
                self.pool.get('df.issue.support').write(cr, uid,
                         [vals['issue_support_id']], {'solution_time': solution_time,
                             'close_time': close_time, 'state':'done'}, context) 
                       
            vals['state'] = "done";
            
            if vals['name'] != "Respuesta dada por la Base de Conocimiento":
               
                valsresp = {'name': resp, 'issue_support_ids': [issue_.id],
                                'date': time.strftime('%Y-%m-%d %H:%M:00') }
                new_resp = self.pool.get('df.issue.support.response').create(cr,
                                                         uid, valsresp)
    
                list_resp = [resp.id for resp in issue_.response_ids] or []
                list_resp.append(new_resp)
                self.pool.get('df.issue.support').write(cr, uid,
                                    [issue_.id], {'state': 'done',
                             'response_ids': [(6, 0, list_resp)]}, context)
                
        # SERVICE ORDER IN "OPENED" STATE VERIFICATION FOR THE CURRENT ISSUE 
        if self.pool.get('df.issue.support.service.order').search(cr, uid,
                                                [('issue_support_id', '=', issue_.id), ('state', '=', 'open')]):
            
                    raise osv.except_osv(_('Service Order Error'),
                                          _('There is already an open service order for the selected issue'))                 
        
        # -- sequence creation
        date = time.strftime('%Y-%m-%d').split('-')
        sequence_name = 'df_issue_service_order-' + str(date[0])
        suffix = '-' + str(date[0])
        sequence_type_ids = self.pool.get('ir.sequence.type').search(cr, uid,
                                                [('code', '=', sequence_name)])
        if not sequence_type_ids:
            self.pool.get('ir.sequence.type').create(cr, uid,
                                {'name':sequence_name , 'code':sequence_name})
        
        sequence_ids = self.pool.get('ir.sequence').search(cr, uid,
                [('code', '=', sequence_name), ('name', '=', sequence_name) ])
        if not sequence_ids:
            self.pool.get('ir.sequence').create(cr, uid,
                {'name':sequence_name, 'code':sequence_name, 'suffix' :suffix})

        number = self.pool.get('ir.sequence').get(cr, uid, sequence_name)
        vals['order_no'] = number   
        # -- sequence creation    
        
        return super(df_issue_support_service_order, self).create(cr, uid,
                                                                 vals, context)    
    
    def issue_on_change(self, cr, uid, ids, issue_id, context=None):
        """ 
        Function to update the service order when it's associated issue changes
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs      
        :param integer issue_id: id of the changed issue       
        :param dict context: context arguments, like lang, time zone        
        :return: Returns a dict with the values of the service order fields updated 
        :rtype: dict
        """
        issue_base = self.pool.get('df.issue.support').browse(cr, uid,
                                issue_id, context=context)
        if(issue_base.response_date):           
            return {'value': {'issue_support_id': issue_id},
                    'value': {'contact_date': issue_base.response_date}}
            
        return {'value': {'issue_base_id': issue_id}} 
    
    def write(self, cr, uid, ids, vals, context={}):        
        """ 
        Overrides the function to write the service order object    
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs    
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the write function of the superclass with the vals of the current model
        :raise exception: if the service order can not be solved
        :raise exception: if there is already an open service order for the selected issue
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context=context)
        context['lang'] = user.context_lang   
        
        record = self.browse(cr, uid, ids)[0] # getting service order 
                
        issue_ = self.pool.get('df.issue.support').browse(cr, uid,
                                     [record.issue_support_id.id], context=context)[0]
                                     
        # Update solution on issue
        if 'so_result' in vals and vals['so_result']:
                self.pool.get('df.issue.support').write(cr, uid,
                                                     [issue_.id],
                            {'solution': vals['so_result']}, context)
                                             
        # Issue times calculation section 
        if not issue_.response_date and 'contact_date' in vals and \
                                                        vals['contact_date']:            
            response_time = self.pool.get('df.issue.support').onchange_response_time_calc(cr, uid,
                                     [issue_.id] , vals['contact_date'],
                                     issue_.date)['value']['response_time'] 
            self.pool.get('df.issue.support').write(cr, uid,
                    [issue_.id], {'response_date': vals['contact_date'],
                                    'response_time': response_time}, context) 
           
        if 'so_result' in vals and vals['so_result'] == "solved" and not issue_.solution_date and 'date_end' in vals and \
                                                             vals['date_end']:
                
                self.pool.get('df.issue.support').write(cr, uid, [issue_.id],
                                        {'solution_date': vals['date_end']}, context)
               
                solution_time = self.pool.get('df.issue.support').onchange_solution_time_calc(cr,
                         uid, [issue_.id] , vals['date_end'],
                                    issue_.date)['value']['solution_time']
                                    
                close_time = self.pool.get('df.issue.support').onchange_closed_time_calc(cr,
                                    uid, [issue_.id] , vals['date_end'],
                                        issue_.date)['value']['close_time']
                
                self.pool.get('df.issue.support').write(cr, uid,
                                 [issue_.id], {'solution_time': solution_time,
                                 'close_time': close_time, 'state':'done'},
                                                         context)    
                             
             
        # END issue times calculation section
        
        if 'so_result' in vals and vals['so_result'] == "solved":   
            errors = []
            if not issue_.solution_date and not 'date_end' in vals:
                errors.append(_("""- Must enter a value to the end \
                date field."""))
                
            if  not issue_.response_date and not 'contact_date' in vals:
                errors.append(_("""- Must enter a value to the contact \
                 date field."""))
                
            if 'name' in vals and  vals['name'] != 'Respuesta dada por la Base de Conocimiento' or \
                    record.name <> 'Respuesta dada por la Base de Conocimiento':
                if not record.issue_activity_ids and not 'issue_activity_ids' in vals:
                    errors.append(_("""- The service order doesn't have any \
                    activities included."""))
                else:
                    index = 0
                    resp_list = []
                                         
                    while index < len(record.issue_activity_ids):
                        if record.issue_activity_ids[index]['solved']:
                            resp_list.append(str(record.issue_activity_ids[index]['name']))
        
                        index = index + 1
                        
                    index = 0    
                    if 'issue_activity_ids' in vals:
                        while index < len(vals['issue_activity_ids']):
                            if vals['issue_activity_ids'][index][2]['solved']:
                                resp_list.append(str(vals['issue_activity_ids'][index][2]['name']))
        
                            index = index + 1
                    
                    if resp_list == []:
                            errors.append(_("""- The service order doesn't have any \
                            activities solved.""")) 
                
                    resp = ".".join(resp_list)
 
                                                      
            if len(errors): 
                raise osv.except_osv(_("Can not be solved service order"),
                                      "\n".join(errors))
                                      
            vals['state'] = "done";
            
            if issue_.level > 1:
               
                valsresp = {'name': resp, 'issue_ids': [issue_.id],
                                'date': time.strftime('%Y-%m-%d %H:%M:00') }
                new_resp = self.pool.get('df.issue.support.response').create(cr,
                                                         uid, valsresp)
    
                list_resp = [resp.id for resp in issue_.response_ids] or []
                list_resp.append(new_resp)
                self.pool.get('df.issue.support').write(cr, uid,
                                    [issue_.id], {'state': 'done',
                             'response_ids': [(6, 0, list_resp)]}, context)
            
        # SERVICE ORDER IN "OPENED" STATE VERIFICATION FOR THE CURRENT ISSUE 
        if self.pool.get('df.issue.support.service.order').search(cr, uid,
                                                [('issue_support_id', '=', issue_.id), ('state', '=', 'open'), ('id', '<>', record.id)]):
                        raise osv.except_osv(_('Service Order Error'),
                                          _('There is already an open service order for the selected issue'))        
                
        if not record.order_no or record.order_no == None:
            date = time.strftime('%Y-%m-%d').split('-')
            code = 'df_issue_service_order-' + str(date[0])
            sequence_name = code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name', '=', sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid, seq_id,
                                                                     'id=%s')
            vals['order_no'] = seq_number
            
        return super(df_issue_support_service_order, self).write(cr, uid, ids,
                                                                 vals, context)
        
    def case_cancel(self, cr, uid, ids, *args):
        """ 
        Function executed when a service order is cancelled
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs            
        :return: Returns a call to the case_cancel function of the superclass with the id of the current order as parameter
        """
        so = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue.service.order.base').case_cancel(cr, uid, [so.issue_service_order_id.id], *args)
    
    def case_close(self, cr, uid, ids, *args):
        """ 
        Function executed when a service order is closed
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs            
        :return: Returns a call to the case_close function of the superclass with the id of the current order as parameter
        """
        so = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue.service.order.base').case_close(cr, uid, [so.issue_service_order_id.id], *args)
    
    def case_open(self, cr, uid, ids, *args):
        """ 
        Function executed when a service order is opened
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs            
        :return: Returns a call to the case_open function of the superclass with the id of the current order as parameter
        """
        so = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue.service.order.base').case_open(cr, uid, [so.issue_service_order_id.id], *args)
    
    def service_order_print_blank(self, cr, uid, ids, vals, context={}):
        """ 
        Function that calls a report to print a blank service order
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param array vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone
        :return: Returns a dict that contains values associated to the desired report 
        :rtype: dict
        """
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.issue.support.service.order.print.blank',
        }   
        
    def unlink(self, cr, uid, ids, context=None):        
        """ 
        Overrides the function to remove the service order object  
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs        
        :param dict context: context arguments, like lang, time zone
        :return: Returns a call to the unlink function of the superclass
        :raise exception: if the service order is solved
        :raise exception: if there are service verifications associated to the service order
        """
        for element in ids :
            so = self.pool.get('df.issue.support.service.order').search(cr, uid, [('id', '=', element), ('so_result', '=', 'solved')])
            if so  : 
                raise osv.except_osv(_(""" Error ! """), _('Can not delete a solved service order '))
            sv = self.pool.get('df.issue.service.verification').search(cr, uid, [('service_order_id', '=', element)])
            if sv  : 
                raise osv.except_osv(_('Error ! '), _('You cannot delete ,there are associated Service Verifications'))
        return super(df_issue_support_service_order, self).unlink(cr, uid, ids)        

     
    
    _columns = {
            'issue_service_order_id': fields.many2one('df.issue.service.order.base', 'Service Order',
                                         ondelete='cascade'),
            'issue_support_id': fields.many2one('df.issue.support', 'Issue',
                             required=True),
            'category_id':fields.one2many('df.issue.service.order.category',
                                           'Service Order Category'),
           }   
    _defaults = {           
            
    } 
    
df_issue_support_service_order()
