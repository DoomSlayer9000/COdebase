# -*- coding: utf-8 -*-
'''
Created on 06/06/2012

@author: Desoft SSP
'''

from osv import osv
from osv import fields
import time
from datetime import datetime
from openerp.tools.translate import _
from crm.crm import crm_case
from openerp import pooler


SOLUTIONS = [
        ('solved', 'Solved'),
        ('partially', 'Partially Solved'),
        ('unsolved', 'Unsolved'),
        ]


class df_issue_support(osv.osv):
    """ Class that inherits from the  'df.issue' to add fields
        to control the incident.
    """ 
    DATE_FORMAT = '%Y-%m-%d %H:%M:00'

    _name = 'df.issue.support'
    _description = 'Issue Support'
    _inherits = {'df.issue': 'issue_support_id'}
    _rec_name = "ref"
    _order = 'id desc'

    
    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink for validate if
         the issue have associate services orders.
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :raise Error: It occurs when the issue have associate services orders
        """
        for element in ids :
            so = self.pool.get('df.issue.support.service.order').search(cr, uid, [('issue_support_id', '=', element)])
            if so  : 
                raise osv.except_osv(_('Error ! '), _('You cannot delete ,there are associated Service Orders'))
               
        return super(df_issue_support, self).unlink(cr, uid, ids)
    
    def _priority_low(self, cr, uid, ids, urgency, interval_size):
        """ Function to calculate the low priority
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :param float urgency: urgency of incident
        :param integer interval_size: size of interval
        :return: Returns the low priority
        :rtype: text
        """
        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context=context)
        context['lang'] = user.context_lang
        
        result =None

        if urgency >= 1 and urgency <= interval_size:
            result = _('High')
        elif urgency >= interval_size+1 and urgency <= interval_size*2:
            result = _('Medium')
        else:
            result = _('Low')
            
        return result

    def _priority_medium(self, cr, uid, ids, urgency, interval_size):
        """ Function to calculate the medium priority
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :param float urgency: urgency of incident
        :param integer interval_size: size of interval
        :return: Returns the medium priority
        :rtype: text
        """
        
        result = None
        
        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context=context)
        context['lang'] = user.context_lang
        
        if urgency >= 1 and urgency <= interval_size:
            result = _('High')
                
        elif urgency >= interval_size+1 and urgency <= interval_size*2:
            result = _('Medium')
        else:
            result = _('Low')
            
        return result

    def _priority_high(self, cr, uid, ids, urgency, interval_size):
        """ Function to calculate the high priority
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :param float urgency: urgency of incident
        :param integer interval_size: size of interval
        :return: Returns the high priority
        :rtype: text
        """

        result = None

        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context=context)
        context['lang'] = user.context_lang

        if urgency >= 1 and urgency <= interval_size:
                result = _('Highest')
        elif urgency >= interval_size+1 and urgency <= interval_size*2:
                result = _('High')
        else :
                result = _('Medium')
        return result
    
    def _get_max_response_time_line_product(self, cr, uid, ids):
        """ Function to get the maximum response time
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :return: Returns maximum response time
        :rtype: float
        """
        
        if ids != []:
        
            value = self.read(cr, uid, ids[0], ['product_id', 'partner_id'])
            obj=self.pool.get('df.issue.configuration')
            conf_ids=obj.search(cr,uid, [] , context={})
            conf_obj=obj.browse(cr,uid,conf_ids, context={})[0]
            contract_type_ids = []
            var=[attr.id for attr in conf_obj.contract_type_id]
            contract_type_ids.append(var)
            contract_ids=self.pool.get('df.contract').search(cr, uid,
                                     [('contract_type_id.id','in',contract_type_ids[0]),
                                ('partner_id', '=', value['partner_id'][0])])
        
        
            product_ids=self.pool.get('df.contract.detail_line').search(cr, uid,
                                     [('line_id','in',contract_ids),
                                ('line_product', '=', value['product_id'][0])])    
            
            if  product_ids:                                          
                line_product = self.pool.get('df.contract.detail_line').browse(cr, uid,
                                                       product_ids)[0]                                         
                return line_product.max_response_time 
        return 0

    def priority_calc(self, cr, uid, ids, impact, urgency): 
        """ Function to calculate the  priority
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :param float urgency: urgency of incident
        :param impact: impact of incident
        :return: Returns the  priority
        :rtype: char
        """                                       
        max_time = self._get_max_response_time_line_product(cr, uid, ids)
        if max_time != 0:
            interval_size = max_time // 3
        else:
            interval_size = 1  
        
        if impact and urgency :
            if impact == 'low':
                result = self._priority_low(cr, uid, ids, urgency, interval_size)
            elif impact == 'medium':
                result = self._priority_medium(cr, uid, ids, urgency, interval_size)
            else:
                result = self._priority_high(cr, uid, ids, urgency, interval_size)
        return {'value': {'priority_support': result}}
 
#    def write_contract(self, cr, uid, ids, partner_support_id, context = None):
#        res_contract = self.pool.get('df.issue.contract').search(cr, uid,
#                                    [('partner_id', '=', partner_support_id)],
#                                     context = context)
#        return {'value': {'contract_id': res_contract[0]}, 
#                'value': {'partner_id': partner_support_id}}
    
    def onchange_company(self, cr, uid, ids, company_id, context = None):
        """ Function to update the view when changing from company
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer company_id: company
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains the values for the fields.
        :rtype: dict
        """
        if ids:
            return True
        else :
            data = {}
            data = {'partner_support_id': '','position_id': '',
                'partner_address_id': '','contract_id': '','product_id': ''}
            return {'value': data}
        
    def write_contract(self, cr, uid, ids, partner_support_id, context = None):
        return {'value': {'partner_id': partner_support_id}}
    
    def onchange_write_product(self, cr, uid, ids, line_id, context = None):
        product_id=self.pool.get('df.contract.detail_line').browse(cr,uid,line_id, context={})
        return {'value': {'product_id': product_id.line_product.id}}
        

    def onchange_partner_id(self, cr, uid, ids, part, position_id = False):
        """This function returns value of partner address based on partner
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer part: id of partner
        :param position_id: position of contact        
        :return: Returns a dict that contains the values of partner address.
        :rtype: dict
        """
        data = {}

        if  part:
            addr = self.pool.get('res.partner').address_get(cr, uid, 
                                                        [part], ['contact'])
            data = {'partner_address_id': addr['contact']}
            data.update(self.onchange_partner_address_id(cr, uid, ids,
                                                 addr['contact'])['value'])
        return {'value': data}


    def onchange_partner_address_id(self, cr, uid, ids, add, 
                                    position_id = False):
        """This function returns value of position based on partner address
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer add: id of partner address
        :param position_id: position of contact
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains the values of position.
        :rtype: dict
        """
        data = {}
        #'value': {'position_id': False}
       
        if add:
            address = self.pool.get('res.partner.address').browse(cr, uid, add)
            data['value'] = {'position_id': address and address.title.name or
                              False}

        return data
    
    def _msg_urgency_date(self, cr, uid, ids, context=None):
        """ Function to display the error message on validation the urgency
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Return an exception
        :rtype: raise
        :raise Error: Occurs when the urgency is not a value between 1 and the maximum response time
        """
        
        raise osv.except_osv(_("The urgency should be between 1 and %s.") % \
            self._get_max_response_time_line_product(cr, uid, ids), "\n")
                

    def check_value(self, cr, uid, ids, context = None):
        """ Function to validate that the urgency is between 1 
            and the maximum response time
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns true when the urgency is between 1 
            and the maximum response time
        :rtype: boolean
        """
        value = self.read(cr, uid, ids[0], ['urgency'])
        max_time=self._get_max_response_time_line_product(cr, uid, ids)
        if max_time:
            if value['urgency'] < 1 or value['urgency'] > max_time:
                return False
        return True

#    def check_product_partner(self, cr, uid, ids, context = None):
#        value = self.read(cr, uid, ids[0], ['product_id', 'partner_id'])
#        obj=self.pool.get('df.issue.configuration')
#        conf_ids=obj.search(cr,uid, [] , context=context)
#        contract_type=obj.browse(cr,uid,conf_ids, context={})[0] 
#        contract_ids=self.pool.get('df.contract').search(cr, uid,
#                                     [('contract_type_id.id','=',contract_type['contract_type_id']['id']),
#                                ('partner_id', '=', value['partner_id'][0])],
#                                                             context=context)
#        
#        product_ids=[]
#        for contract in self.pool.get('df.contract').browse(cr, uid,
#                                                       contract_ids,context):
#            product_ids=[line.line_product.id for line in contract.lines_ids]
#        
#        if value['product_id'][0] in product_ids:
#            return True
#        return False
   
    

    def select_cmdb_item(self, cr, uid, ids, context = None):
        """ Function to call the form of CMDB
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a call to a form view of CMDB
        :rtype: view
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang  
        value = self.read(cr, uid, ids[0], ['product_id', 'partner_id'])
        return {
              'name': _('Configuration Items'),
              'view_type': 'form',
              "view_mode": 'tree,form',
              'res_model': 'df.issue.cmdb.configitem',
              'type': 'ir.actions.act_window',
              'domain': [('product_id', '=', value['product_id'][0]),
                          ('partner_id', '=', value['partner_id'][0])],
              'target': 'new'
              }



    def _function_get_partners_with_contract(self, cr, uid, ids, field_name, 
                                             arg, context = None):
        """ Function that gets customers with support contracts
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains the values of customers with support contracts.
        :rtype: dict
        """
        
        current_date=time.strftime('%Y-%m-%d')
        conf_ids=self.pool.get('df.issue.configuration').search(cr,uid, [] , context=context)
        conf_obj=self.pool.get('df.issue.configuration').browse(cr,uid,conf_ids, context={})[0]
        contract_type_ids = []
        var=[attr.id for attr in conf_obj.contract_type_id]
        contract_type_ids.append(var)
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                        [ ('contract_type_id.id','in',contract_type_ids[0]),
                         ('validity_date','>=',current_date)], context=context)
        partner_ids=[contract.partner_id.id for contract in
                 self.pool.get('df.contract').browse(cr, uid, 
                                                        contract_ids,context)]

        if ids:
            return dict((var_id, str(partner_ids)) for var_id in ids)
        return str(partner_ids)
    
    
    def _function_get_product_contracted(self, cr, uid, ids, field_name, arg,
                                          context = None):
        """ Function that gets the products of the support contract
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains the values of products of the
                 support contracts.
        :rtype: dict
        """
        
        obj=self.pool.get('df.issue.configuration')
        contract_ids=obj.search(cr,uid, [] , context=context)
        contract_type=obj.browse(cr,uid,contract_ids, context={})[0]
        contract_type_ids = []
        var=[attr.id for attr in contract_type.contract_type_id]
        contract_type_ids.append(var)
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                                     [('contract_type_id.id','in',contract_type_ids[0])],
                                                             context=context)
                                                     
        product_ids=[]
        for contract in self.pool.get('df.contract').browse(cr, uid,
                                                       contract_ids,context):
            products=[line.line_product.id for line in contract.lines_ids]
            product_ids.append(products)
            
        
        if ids:
            return dict((var_id, str(product_ids)) for var_id in ids)
        return str(product_ids)
    
    
    def _function_get_contract_type(self, cr, uid, ids, field_name, arg,
                                          context = None):
        """ Function to get the type contract that was defined in configuration
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param field_name: field_name
        :param dict context: optional context arguments, like lang, time zone
        :return: Return a list of id of contract type team.
        :rtype: list
        """
        obj=self.pool.get('df.issue.configuration')
        contract_ids=obj.search(cr,uid, [] , context=context)
        contract_type=obj.browse(cr,uid,contract_ids, context={})[0]
        contract_type_ids = []
        var=[attr.id for attr in contract_type.contract_type_id]
        contract_type_ids.append(var)
     
        
        if ids:
            return dict((var_id, str(contract_type_ids[0])) for var_id in ids)
        return str(contract_type_ids[0])
    
        
    def _function_get_work_team_category(self, cr, uid, ids, field_name, arg,
                                          context = None):
        """ Function to get the work team category that was defined in configuration
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :param field_name: field_name        
        :return: Return a list of id of work team.
        :rtype: list
        :raise Error: It happens when you have not created the categories for teams
        """
        
        obj=self.pool.get('df.issue.configuration')
        conf_ids=obj.search(cr,uid, [] , context=context)
        conf_obj=obj.browse(cr,uid,conf_ids, context={})[0]
        
        work_team_ids=[]        
        work_team_category=[conf_obj.work_team_category_id.id]
        work_team_ids.append(work_team_category)     
        
        if not conf_obj.work_team_category_id.id: 
                raise osv.except_osv(_(' '), _('To create incident you must create the work team category'))  
        
        if ids:
            return dict((var_id, str(work_team_ids)) for var_id in ids)
        return str(work_team_ids)
       
    def create(self, cr, uid, vals, context={}):
        """ Override function create to 
            specifying the field secuence and do some validation.
            :param self: The self object of class Python
            :param cr: A database cursor
            :param integer uid: ID of the user currently logged in
            :param ids: List of ID
            :param dict vals: field values for new record
            :param dict context: optional context arguments, like lang, time zone
            :return: id of new record created
            :rtype: integer
            :raise Error: It occurs when there are errors in the dates of contact or response
        """
        
        context['response_var'] = []
        context['solution_var'] = []
        context['create_var'] = []
        ids =[]
         
                                                
        if 'response_date' in vals:
            context['response_var'] = vals['response_date']
        if 'solution_date' in vals:
            context['solution_var'] = vals['solution_date']
        if 'date' in vals:
            context['create_var'] = vals['date']   
        
        errors_valid =self.pool.get('df.issue')._check_date(cr, uid, ids,
                                                                  context)        
        if errors_valid:
            raise osv.except_osv(_('Error ! You can not save the incident'), "\n".join(errors_valid))
        
        date=time.strftime('%Y-%m-%d').split('-')
        sequence_name='df_issue_support-' + str(date[0])
        prefix='INC-'
        suffix = '-'+ str(date[0])
        sequence_type_ids = self.pool.get('ir.sequence.type').search(cr, uid,
                                                [('code', '=', sequence_name)])
        if not sequence_type_ids:
            self.pool.get('ir.sequence.type').create(cr, uid,
                                {'name':sequence_name , 'code':sequence_name})
        
        sequence_ids = self.pool.get('ir.sequence').search(cr, uid,
                [('code', '=', sequence_name), ('name', '=', sequence_name) ])
        if not sequence_ids:
            self.pool.get('ir.sequence').create(cr, uid,
                {'name':sequence_name, 'code':sequence_name,'suffix' :suffix,'prefix' :prefix})

        number = self.pool.get('ir.sequence').get(cr, uid, sequence_name)
        vals['ref'] = number
        self.send_request(cr,uid,number,context) 
        return super(df_issue_support, self).create(cr, uid, vals, context)
    
    
    def write(self, cr, uid, ids, vals, context={}):
        """ Override function write to 
            specifying the field secuence and do some validation.
            :param self: The self object of class Python
            :param cr: A database cursor
            :param integer uid: ID of the user currently logged in
            :param ids: List of ID
            :param dict vals: field values to update
            :param dict context: optional context arguments, like lang, time zone
            :return: id of new record updated
            :rtype: integer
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
            date=time.strftime('%Y-%m-%d').split('-')
            code='df_issue_support-' + str(date[0])
            sequence_name=code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name','=',sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid, seq_id,
                                                                     'id=%s')
            vals['ref'] = seq_number
            return super(df_issue_support, self).write(cr, uid, ids,
                                                                 vals, context)
        return super(df_issue_support, self).write(cr, uid, ids, vals, context)
    
    def _call_service_order(self, cr, uid, ids, context = None):
        """ Function to call the form of service orders
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a call to a form view of service order
        :rtype: view
        """
        return {
          'name': 'Service orders',
          'view_type': 'form',
          'view_mode': 'form',
          'res_model': 'df.issue.support.service.order',
          'action':'action_issue_support_service_order',
          'type': 'ir.actions.act_window',
          'target': 'new'
       }

    def find_article_in_kb(self, cr, uid, ids, context = None):
        """ Function to call the search view of article
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a call to a search view of article
        :rtype: view
        """
        return {
            'type': 'ir.actions.act_window',
            'name':  _('Find Article in KB'),
            'view_mode': 'tree',
            'res_model': 'df.issue.support.article',
            'domain': [('validated','=',True)],
            'target': 'new',
            'context': context,
            'flags': {'search_view': True, 'selectable': True},
            'view_ref': 'df_support_article_search_view'
        } 
   
    def call_scalate_wizard(self,cr,uid,context):
        """Call a wizard for escalate case to parent level
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a call to a wizard
        :rtype: wizard
        """ 
       
        return {
          'name': _('Select Work Team to escalate'),
          'view_type': 'form',
          'view_mode': 'form',
          'res_model':'df.issue.support.case.escalate.wizard',
          'action':'df_action_issue_support_case_escalate_wizard',
          'type': 'ir.actions.act_window',
          'target':'new',
          'context':context,
          'domain':[('section_id.parent_id', '=', context['section_id'])]
        }


    def case_escalate(self, cr, uid, ids, context={}, *args):
        """Escalates case to parent level
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :raise Error: It happens when it is in the last level of support
        """          
                
        for case in self.browse(cr, uid, ids):
                      
                           
            if case.section_id:
                section_ids = self.pool.get('crm.case.section').search(cr, uid,
                                  [('parent_id', '=', case.section_id.id),
                                   ])
                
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
    
    
    def call_scalate_supplier_wizard(self,cr,uid,context):
        """Call a wizard for escalate case to supplier
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a call to a wizard
        :rtype: wizard
        """ 
       
        return {
          'name': _('Select Supplier to escalate'),
          'view_type': 'form',
          'view_mode': 'form',
          'res_model':'df.issue.support.case.escalate.supplier.wizard',
          'action':'df_action_issue_support_case_escalate_supplier_wizard',
          'type': 'ir.actions.act_window',
          'target':'new',
          'context':context,
          'domain':[]
        }


    def case_escalate_supplier(self, cr, uid, ids, context={}, *args):
        """Escalates case to supplier
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :raise Error: Occurs when the team of suppliers is not defined in the configuration
        """          
        config_ids=self.pool.get('df.issue.configuration').search(cr,uid, [] , context=context)
        type=self.pool.get('df.issue.configuration').browse(cr,uid,config_ids, context={})[0]
        work_team = type.supplier_team_id.id  
        supplier_ids=[]  
        supplier_ids = self.pool.get('res.partner').search(cr, uid,
                                  [('supplier', '=', True),
                                   ])    
        for case in self.browse(cr, uid, ids):
                
                
            if supplier_ids and work_team:
                context['section_id'] = work_team
                context['issue_id'] = case.id
                context['level'] = case.level
                return self.call_scalate_supplier_wizard(cr, uid, context)
               
            else:
                raise osv.except_osv(_(""), _("You can not escalate, \
because supplier work team is not defined in confoguration \
or any supplier is defined in the system."))

        return True
        
    def case_open(self, cr, uid, ids, *args):
        """Function that Open the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        cases = self.browse(cr, uid, ids)
        for case in cases:
            data = {'state': 'open'}
            self.write(cr, uid, [case.id], data)

        return True
    
    def case_reset(self, cr, uid, ids, *args):
        """Function that Reset the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        issue = self.browse(cr, uid, ids)[0]
        
        order_id = self.pool.get('df.issue.support.service.order').search(cr, 
                uid, [ ('so_result', '=', 'solved'),('issue_support_id', 'in', ids)])  
        context={}

        for servi_order in self.pool.get('df.issue.support.service.order').browse(cr,uid,
                                                         order_id, context):
                                               
            self.pool.get('df.issue.support.service.order').write(cr, uid,
                                                               [servi_order.id],
                                {'so_result': 'unsolved', 'state': 'closed',
                                'date_end': time.strftime('%Y-%m-%d %H:%M:00')},
                                                                   context) 
        
#       Looking the work team category  
        config_ids=self.pool.get('df.issue.configuration').search(cr,uid, [] , context=context)
        obj_conf=self.pool.get('df.issue.configuration').browse(cr,uid,config_ids, context={})[0]
        work_team_category_id = obj_conf.work_team_category_id.id   
        
#       Looking for work teams of the first level of support 
        work_team_ids = self.pool.get('crm.case.section').search(cr, uid, [('parent_id', '=', False),('category_id', '=', work_team_category_id)])  
        obj_work_team=self.pool.get('crm.case.section').browse(cr,uid,work_team_ids, context={})   
        
        if issue.section_id in obj_work_team:
            return self.pool.get('df.issue').case_reset(cr, uid, [issue.issue_support_id.id], *args)
        else:
            return self.pool.get('df.issue').case_open(cr, uid, [issue.issue_support_id.id], *args)
            
         
#        cases = self.browse(cr, uid, ids)
#        for case in cases:
#            data = {'state': 'draft'}
#            self.write(cr, uid, [case.id], data) 
#        return self.pool.get('df.issue').case_reset(cr, uid, [issue.issue_support_id.id], *args)
    
    def case_close_support(self, cr, uid, ids, *args):
        """Function that close the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :raise Error: It occurs when the incident has on response or closing dates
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
        
        resource_id = self.pool.get('resource.resource').search(cr, uid, 
                        [ ('user_id', '=', uid)])                     
        
        employee_id = self.pool.get('hr.employee').search(cr, uid, 
                        [ ('resource_id', '=', resource_id)])[0]
                    
        values = {'responsible_employee_id': employee_id, 'so_result': 'solved', 
                      'contact_date': issue.response_date,
                      'date_end': issue.solution_date,                      
                      'name': 'Respuesta dada por la Base de Conocimiento',
                      'issue_support_id': issue.id,'state':'done',
                      'comments': 'Respuesta dada por la Base de Conocimiento',
                      'date':  issue.date}
        pool.get( 'df.issue.support.service.order').create( cr, uid, values)

        order_id = self.pool.get('df.issue.support.service.order').search(cr,
          uid, [ ('issue_id', 'in', [issue.id]),('state', 'in', ['draft',
                                                                   'open'])])  
        context={}

        for servi_order in self.pool.get('df.issue.support.service.order').browse(cr,uid,
                                                         order_id, context):                                
            self.pool.get('df.issue.support.service.order').write(cr, uid,
                                [servi_order.id], {'state': 'closed'}, context) 

        issue = self.browse(cr, uid, ids)[0]
        
        close_time_var=self.pool.get('df.issue').onchange_closed_time_calc(cr, uid, [issue.id],
                        issue.solution_date, issue.date)['value']['close_time']
        
        data = {'solution':'solved', 'close_time': close_time_var}
        
        self.write(cr, uid, [issue.id], data) 
            
        return True
    
    def onchange_solution_time_calc(self, cr, uid, ids, solution_date, date):
        """ Function to update the view with the calculations of the time invested
           in the solution and close the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param datetime solution_date: solution date of incident
        :param datetime date: creation date of incident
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
        :param datetime response_date: response date of incident
        :param datetime date: creation date of incident
        :return: Returns a dict that contains value for 'response_time' field.
        :rtype: dict
        """
        
        return self.pool.get('df.issue').onchange_response_time_calc(cr,
                                             uid, ids, response_date, date)
        
    def onchange_closed_time_calc(self, cr, uid, ids, end_date, date):
        """ Function to update the view with the  calculating the time 
            taken to close the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param datetime date_closed: closed date of incident
        :param datetime date: creation date of incident
        :return: Returns a dict that contains value for 'close_time' field.
        :rtype: dict
        """
        return self.pool.get('df.issue').onchange_closed_time_calc(cr,
                                             uid, ids, end_date, date)
            
    def case_cancel(self, cr, uid, ids, *args):
        """Function that Cancel the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        issue = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue').case_cancel(cr, uid, [issue.issue_support_id.id], *args)
    
    def case_pending(self, cr, uid, ids, *args):
        """Function that put pending the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
          
        issue = self.browse(cr, uid, ids)[0]  
        return self.pool.get('df.issue').case_pending(cr, uid, [issue.issue_support_id.id], *args)
    
    def send_request(self,cr,uid,par,context):
        """ Call any function that sends an email message
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param integer par: Id of incident
        :param context: optional context arguments, like lang, time zone
        """
        
        msj = _('New Incident in the Contact Center: '+par) 
        self.send_mail(cr, uid,context, msj)
        return True   
    
    def send_mail(self,cr,uid,context,msj,to_applicant = None):
        """Send an email message
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param dict context: optional context arguments, like lang, time zone
        :param msj: Message content
        :param to_applicant: Users to whom the message is sent
        :raise Error: It occurs when the users have not assigned a valid e-mail address
        """
        
        group_obj = self.pool.get('res.groups')
        cat_obj = self.pool.get('ir.module.category')
        cat_id = cat_obj.search(cr,uid,[('name','=','Administration')])[0]
        if not to_applicant:
            groups_ids = group_obj.search(cr,uid,[('name','=','Access Rights'),('category_id.id','=',cat_id)])
            groups_records = group_obj.browse(cr,uid,groups_ids)
            users_to_email = []
            for gr in groups_records:
                for usr in gr.users:
                    if usr.user_email and usr.user_email not in users_to_email:
                        users_to_email.append(usr.user_email)
        else:
            users_to_email = [to_applicant]
        if users_to_email.__len__()==0:
            raise osv.except_osv(_('Users have not assigned a valid e-mail address.'),_('Go to settings module and set it.'))
        mail_server = self.pool.get('ir.mail_server')
        mail_smtp_id = mail_server.search(cr,uid,[])
        
        mail_smtp_user = mail_server.browse(cr,uid,mail_smtp_id[0]).smtp_user
        #mail_smtp_host = mail_server.browse(cr,uid,mail_smtp_id[0]).smtp_host.split('.', 1)[1]
        #user = '%s@%s' % (mail_smtp_user, mail_smtp_host)
        user = mail_smtp_user
            
        
        msj_body = mail_server.build_email(user, users_to_email,_("Contact Center"),msj,subtype='html')
        mail_server.send_email(cr,uid,msj_body)
    
    _columns = {
#        'name': fields.char('Name', size = 128, required = True),
        'reported_by': fields.char('Reported by', size=128),
        'affected_area': fields.char('Affected area', size = 128),
        'affected_service': fields.char('Affected service', size = 128),
        'urgency': fields.float('Urgency', required = True, 
                                help="An urgency value between 1 and the maximum response time in the support contract (hours)"),
        'priority_support': fields.char("Priority", size = 128, required = True, store = True),
        'partner_ids': fields.function(_function_get_partners_with_contract,
                                       method=True,  type='char'),
        'partner_support_id': fields.many2one('res.partner','Client',
                                                             required = True),
        'supplier_id': fields.many2one('res.partner','Supplier'),       
        'partner_address_id': fields.many2one('res.partner.address',
                 'Partner Contact', domain = "[('partner_id','=',partner_id)]",
                                                            required = True),
        'position_id': fields.char('Position', size=128, readonly = True, store = True),   
        'contract_type_id': fields.function(_function_get_contract_type,
                                       method=True,  type='char'),
          
        'contract_id': fields.many2one('df.contract',
                 'Partner Contract', required = True),
#        'product_ids': fields.function(_function_get_product_contracted,
#                                       method=True,  type='char'),
        'product_ids': fields.many2one('df.contract.detail_line','Category of support',help="Support category ,related to an existing product or service in support procces",
                                             required = True,Store = True),
        'product_id': fields.many2one('product.product','Category of support',help="Support category ,related to an existing product or service in support procces",
                                              Store = True),
        'response_ids': fields.many2many('df.issue.support.response',
                                          'df_issue_support_response_rel',
                                           'response_id', 'support_id',
                                            'Responses'),
        # one2many relation needed to work on Register report
        'support_serv_order_ids':fields.one2many('df.issue.support.service.order','issue_support_id','Service Orders'),
        'work_team_category_id': fields.function(_function_get_work_team_category,
                                       method=True,  type='char'),       
#        'level': fields.integer('Level', store = True), 
    }

    _defaults = {
        'state': 'draft',
        'receives_id': lambda self, cr, uid, c: uid,
        'impact': 'low',
       # 'channel_id': 2,
        'urgency': 1,
#        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:00'),

        'partner_ids': lambda self, cr, uid, 
                    context: self._function_get_partners_with_contract(cr, uid,
                                                 None, None, None, context),
        'contract_type_id': lambda self, cr, uid, 
                    context: self._function_get_contract_type(cr, uid,
                                                 None, None, None, context), 
        'work_team_category_id': lambda self, cr, uid, 
                    context: self._function_get_work_team_category(cr, uid,
                                                 None, None, None, context),       
#        'product_ids': lambda self, cr, uid, 
#                        context: self._function_get_product_contracted(cr, uid,
#                                                    None, None, None, context),
        'level': 1
    }

    _constraints = [
        #(check_product_partner, _('The client has not signed a contract concerning this product.'), ['product_id']),
        (check_value, _msg_urgency_date,['urgency']),
       
    ]

    #_auto = True

df_issue_support()
