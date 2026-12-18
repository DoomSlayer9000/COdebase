# -*- coding: utf-8 -*-
'''
Created on 06/06/2012

@author: Desoft SSP
'''

from osv import osv
from osv import fields
import time
from datetime import datetime
import df_issue_constant
from tools.translate import _
from openerp import pooler
from crm.crm import crm_case

SOLUTIONS = [
        ('solved', 'Solved'),
        ('partially', 'Partially Solved'),
        ('unsolved', 'Unsolved'),
        ]

CATEGORY = [
        ('support', 'Support'),
        
        ]

class df_issue_work_team_category(osv.osv):
    " Work Team Category"
    """ Categories classifier of support work team 
        This is a class that saves the work team category.
        Fields:
            category: { type: (char), help: (Description of category) }
    """
    _name = "df.issue.work.team.category"
    _description = "Work Team Category"
    _rec_name = "category"
    
    _columns = {               
        'category': fields.char('Category', size = 128, required = True),
        
    }

class df_crm_case_section(osv.osv):
    " Sales Team EXTEND"
    """ Class that inherits to add a field of supports category to work team.
        Inheritances:
          Type of inheritance: by extension 
          Inherited model: crm.case.section
        Fields:
        category_id: { type: (many2one), help: (Category) }        
    """ 
    _name = "crm.case.section"
    _inherit = "crm.case.section"
    _description = "CRM Case Section Extend"
    
    _columns = {
         'category_id': fields.many2one('df.issue.work.team.category', 'Category'),
         'company_id':fields.many2one('res.company', 'Company'),      
#        'category': fields.selection(CATEGORY, 'Category'),

    }

class df_issue_configuration(osv.osv):
    """ Class that stores the settings needed to create  incidents
         Fields:
            hours: { type: (float), help: (Hours) }  
            work_team_category_id: { type: (many2one), 
                                     help: (Category of Work Team) } 
    """
    DATE_FORMAT = '%Y-%m-%d %H:%M:00'

    _name = 'df.issue.configuration'
    _description = 'Issue Configuration'
     
    
    _columns = {
        #'name': fields.char('Name', size = 128, required = True),
        'hours': fields.float('Hours', required = True,  help="Company working hours attending incidents. This will be  utilized as base for the calculations of the response and solution times."),
        'work_team_category_id': fields.many2one('df.issue.work.team.category', 'Category of Work Team'),
        #'contract_type_id': fields.many2one('df.contract_config.contract_type', 'Type of contract'),
        
    }
    def _check_hours(self, cr, uid, ids, context = None):
        """ Function to checks that the value of the hours is greater than zero.
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns true if the value of the hours is greater than zero.
        :rtype: boolean      
        """  
        return  self.read(cr, uid, ids[0], ['hours'])['hours'] > 0
   
    _defaults = {
        'hours': 24,
    }

    _constraints = [(_check_hours, _("The amount of hours cannot be minor than 0"),['hours'])
        ] 
    _auto = True


df_issue_configuration()

class df_issue(osv.osv):
    """ Class that inherits from crm.helpdeks to add fields 
        to control the incident. 
        This is a class that saves the work team category.
        Inheritances:
          Type of inheritance: inheritance by prototyping
          Inherited model: crm.helpdeks
        Fields:
            name: { type: (char), help: (Subject) }  
            receives_id: { type: (many2one), help: (Person receiving) }
            channel_id: { type: (many2one), help: (Communication channel) }
            impact: { type: (selection), help: (Impact), values: (low, 
                      medium, high) }
            solution: { type: (selection), help: (Solution), values: (solved, 
                      partially, unsolved) }
            response_date: { type: (datetime), help: (Contact Date) }
            solution_date: { type: (datetime), help: (Solution Date) }
            solution_time: { type: (float), help: (Time involved in solution 
                            (Calculated)) }
            response_time: { type: (float), help: (Time involved in response
                            (Calculated) }
            close_time: { type: (float), help: (Time involved in close the 
                        issue (Calculated)") }
            description: { type: (text), help: (Description) }              
            date: { type: (datetime), help: (Date) }
            ref: { type: (char), help: (Issue Number) }
            reported_by: { type: (char), help: (Reported by) }
            department_id: { type: (many2one), help: (Department)}
            section_id: { type: (many2one), help: (Work team to which issue
                          belongs)}
            level: { type: (integer), help: (Level)}
            serv_order_ids: { type: (one2many), help: (Service Orders for this
                              issue )}       
    """
    DATE_FORMAT = '%Y-%m-%d %H:%M:00'

    _name = 'df.issue'
    _description = 'Issue'
    _inherit = 'crm.helpdesk'
    _rec_name = "ref"
    

    def onchange_solution_time_calc(self, cr, uid, ids, solution_date, date):
        """ Function to update the view with the calculations of the time invested
           in the solution and close the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dateTime solution_date: solution date of incident
        :param dateTime date: creation date of incident
        :return: Returns a dict that contains value for 'solution_time' and 'close_time' fields.
        :rtype: dict
        """
        date_from = date
        obj=self.pool.get('df.issue.configuration')
        ids=obj.search(cr,uid, [] , context={})
        hours=obj.browse(cr,uid,ids, context={})[0]
        
        date_to = solution_date
        diff_hours = False
        if date_from and date_to:
            from_dt = datetime.strptime(date_from, '%Y-%m-%d %H:%M:%S')
            to_dt = datetime.strptime(date_to, '%Y-%m-%d %H:%M:%S')
            timedelta = to_dt - from_dt
            diff_day = timedelta.days + float(timedelta.seconds) / 86400
            diff_hours = diff_day * hours['hours']

        return {'value': {'solution_time': diff_hours, 'close_time': diff_hours}}

    def onchange_response_time_calc(self, cr, uid, ids, response_date, date):
        """ Function to update the view with the calculations of the time 
           spent in responding to the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dateTime response_date: response date of incident
        :param dateTime date: creation date of incident
        :return: Returns a dict that contains value for 'response_time' field.
        :rtype: dict 
        """
        date_from = date
        obj=self.pool.get('df.issue.configuration')
        ids=obj.search(cr,uid, [] , context={})
        hours=obj.browse(cr,uid,ids, context={})[0]
        
        date_to = response_date
        diff_hours = False
        if date_from and date_to:
            from_dt = datetime.strptime(date_from, '%Y-%m-%d %H:%M:%S')
            to_dt = datetime.strptime(date_to, '%Y-%m-%d %H:%M:%S')
            timedelta = to_dt - from_dt
            diff_day = timedelta.days + float(timedelta.seconds) / 86400
            diff_hours = diff_day * hours['hours']

        return {'value': {'response_time': diff_hours}}

    def onchange_closed_time_calc(self, cr, uid, ids, date_closed, date):
        """ Function to update the view with the  calculating the time 
            taken to close the incident
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dateTime date_closed: closed date of incident
        :param dateTime date: creation date of incident
        :return: Returns a dict that contains value for 'close_time' field.
        :rtype: dict 
        """
        date_from = date
        obj=self.pool.get('df.issue.configuration')
        ids=obj.search(cr,uid, [] , context={})
        hours=obj.browse(cr,uid,ids, context={})[0]
        
        date_to = date_closed
        diff_hours = False
        if date_from and date_to:
            from_dt = datetime.strptime(date_from, '%Y-%m-%d %H:%M:%S')
            to_dt = datetime.strptime(date_to, '%Y-%m-%d %H:%M:%S')
            timedelta = to_dt - from_dt
            diff_day = timedelta.days + float(timedelta.seconds) / 86400
            diff_hours = diff_day * hours['hours']

        return {'value': {'close_time': diff_hours}}

    def _check_date(self, cr, uid, ids, context = None):
        """ Function to validate dates of contact, response and solution
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns the errors detected
        :rtype: List with errors detected
        """
        errors = []
        response_date = context['response_var']
        solution_date = context['solution_var'] 
        create_date1 = context['create_var'] 
        if response_date and response_date < create_date1:
                errors.append(_('- Contact date must be greater than the creation date.'))
        if solution_date and not response_date:
            errors.append(_('- Must enter a value to the response date field.'))
        if  solution_date and  response_date and solution_date<response_date:
            errors.append(_('- Solution date must be greater than the contact date.'))          
        return errors
     
   
    
   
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
          'res_model': 'df.issue.base.service.order',
          'action':'df_action_issue_base_service_order_tree',
          'type': 'ir.actions.act_window',
          'target': 'new'
       }

    def case_cancel(self, cr, uid, ids, *args):
        """Function that Cancel the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :return: Returns a call a function case_cancel of the father object
        """
        crm_case.case_cancel(self, cr, uid, ids, *args)
        
          
        return True
    
    
    def case_open(self, cr, uid, ids, *args):
        """Function that Open the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :return: Returns a call a function case_open of the father object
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
        :return: Returns a call a function case_open of the father object
        """
        crm_case.case_reset(self, cr, uid, ids, *args) 
        return True
      
    def case_pending(self, cr, uid, ids, *args):
        """Function that put pending the incidents
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :return: Returns a call a function case_open of the father object
        """
        crm_case.case_pending(self, cr, uid, ids, *args) 
        return True
    
        
    def _check_contact_date(self, cr, uid, ids, context=None):
        """ Function to validate the date of contact
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns false when when the contact date is greater than the current date.
        :rtype: boolean
        """
        context= context or {};
        format = '%Y-%m-%d %H:%M:%S'
        current_date=time.strftime(format)
                 
        for issue in self.read(cr, uid, ids, ['response_date'], 
                               context=context):
            if current_date and issue['response_date']:
                response=time.strptime(issue['response_date'],'%Y-%m-%d %H:%M:%S')
                response_date=str(response[0])+'-'+str(response[1])+'-'+str(response[2])+' 00:00:00'
                if time.strptime(current_date,'%Y-%m-%d %H:%M:%S')  <=  time.strptime(response_date,'%Y-%m-%d %H:%M:%S'):
                    return False
                #if issue['response_date'] > current_date:
                #    return False
        return True

    def _msg_contact_date(self, cr, uid, ids, context=None):
        """ Function to display the error message on validation contact date
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Return an exception
        :rtype: raise
        :raise Error: It occurs when the contact date is greater than the current date
        """
        raise osv.except_osv('Error :', _('The contact date cannot be bigger to current date.'))
        
    def _check_solution_date(self, cr, uid, ids, context=None):
        """ Function to validate the date of solution
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns false when the solution date is greater than the current date.
        :rtype: boolean
        """
        context= context or {};
        current_date=time.strftime('%Y-%m-%d %H:%M:%S')
        for issue in self.read(cr, uid, ids, ['solution_date'], 
                               context=context):
            if current_date and issue['solution_date']:
                solution=time.strptime(issue['solution_date'],'%Y-%m-%d %H:%M:%S')
                solution_date=str(solution[0])+'-'+str(solution[1])+'-'+str(solution[2])+' 00:00:00'
                if time.strptime(current_date,'%Y-%m-%d %H:%M:%S')  <=  time.strptime(solution_date,'%Y-%m-%d %H:%M:%S'):
                    return False
                #if issue['solution_date'] > current_date:
                #    return False
        return True

    def _msg_solution_date(self, cr, uid, ids, context=None):
        """ Function to display the error message on validation solution date
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Return an exception
        :rtype: raise
        :raise Error: It occurs when the solution date is greater than the current date
        """
        raise osv.except_osv('Error :', _('The solution date cannot be bigger to current date.'))
        
    def _check_channel(self, cr, uid, ids, context=None):
        """ Function to validate that the channel is active.
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns False when the channel not is active.
        :rtype: boolean
        """ 
        context= context or {};
        for issue in self.browse(cr, uid, ids,context=context):
            if issue['channel_id']['active']==False:
                return False
        return True

    def _msg_channel(self, cr, uid, ids, context=None):
        """ Function to display the error message on validation the channel
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Return an exception
        :rtype: raise
        :raise Error: It occurs when the channel is not active
        """
        raise osv.except_osv('Error :', _('The channel must be active.'))
            
    def _check_create_date(self, cr, uid, ids, context=None):
        """ Function to validate the date of creation
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns false when the create date is greater than the current date.
        :rtype: boolean
        """
        context= context or {};
        current_date=time.strftime('%Y-%m-%d %H:%M:%S')
        for issue in self.read(cr, uid, ids, ['date'], 
                               context=context):
            creation=time.strptime(issue['date'],'%Y-%m-%d %H:%M:%S')
            creation_date=str(creation[0])+'-'+str(creation[1])+'-'+str(creation[2])+' 00:00:00'
            if time.strptime(current_date,'%Y-%m-%d %H:%M:%S')  <=  time.strptime(creation_date,'%Y-%m-%d %H:%M:%S'):
                    return False
            #if current_date and issue['date']:
            #    if time.strptime(current_date,'%Y-%m-%d %H:%M:%S')  <= \
            #       time.strptime(issue['date'],
            #                     '%Y-%m-%d %H:%M:%S'):
            #        return False
        return True

    def _msg_create_date(self, cr, uid, ids, context=None):
        """ Function to display the error message on validation creation date
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Return an exception
        :rtype: raise
        :raise Error: It occurs when the create date is greater than the current date
        """
        raise osv.except_osv('Error :', _('The create date cannot be bigger to current date.'))
    
    _columns = {
        'name': fields.char('Name', size = 128, required = True),
        'receives_id': fields.many2one('res.users', 'Person receiving',
                                        readonly = True),
        'channel_id': fields.many2one('crm.case.channel', 'Channel',
                                       help = "Communication channel.",
                                        required = True),
            
        
        'impact': fields.selection(df_issue_constant.IMPACTS, 
                                   'Impact', size = 6, required = True),
        'solution': fields.selection(SOLUTIONS, 'Solution', readonly = True),
        'response_date': fields.datetime('Contact Date'),
        'solution_date': fields.datetime('Solution Date'),
        'solution_time': fields.float('Solution time', readonly = True,
                            store = True, help="Time involved in solution (Calculated)"),
        'response_time': fields.float('Response time', readonly = True,
                            store = True, help="Time involved in response (Calculated)"),
        'close_time': fields.float('Closed time', readonly = True,
                            store = True, help="Time involved in close the issue (Calculated)"),
        'description': fields.text('Description', required = True),
        'date': fields.datetime('Date', required = True),
        'ref': fields.char('Reference', size=128, readonly = True,
                            store = True),
        'reported_by': fields.char('Reported by', size=128),
        'department_id': fields.many2one('hr.department','Department',
                                                             ),
        'section_id': fields.many2one('crm.case.section', 'Work Team', \
                            select=True, help='Support team to which Case belongs to.\
                                 Define Responsible user and Email account for mail gateway.',required = True),
        'level': fields.integer('Level', store = True),
        # one2many relation needed to work on Register report
        'serv_order_ids':fields.one2many('df.issue.service.order.base','issue_id','Service Orders'),
        
    }
    
    _constraints = [(_check_contact_date, _msg_contact_date, 
                     ['response_date']),
                    (_check_solution_date, _msg_solution_date,
                     ['solution_date']),
                    (_check_channel, _msg_channel, 
                     ['channel_id']),
                    (_check_create_date, _msg_create_date, 
                     ['date'])
        ]
    
    _sql_constraints = [
        ('ref_issue_uniq', 'unique (ref)',_('Duplicated Issue Primary Key!')),
    ]

    _defaults = {
        'state': 'draft',
        'receives_id': lambda self, cr, uid, c: uid,
        'impact': 'low',
        'priority': '4',
        # 'channel_id': 2,
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'level': 1
    }

    _auto = True
#    _sql = """
#      CREATE INDEX df_issue_description_fts_idx ON df_issue USING \
#      gin(to_tsvector('spanish', description));
#    """

df_issue()

