'''
Created on 03/07/2012

@author: kalandraka
'''

from datetime import datetime
from osv import fields, osv
from tools.translate import _
import df_issue
import pooler
import time

so_result = [
        ('solved', 'Solved'),
        ('partially', 'Partially Solved'),
        ('unsolved', 'Unsolved'),
        ]
so_state = [('draft', 'Draft'),
            ('open', 'Open'),
            ('done', 'Held'),
            ('cancelled', 'Cancelled'),
            ('closed', 'Closed')
            ]

class df_issue_service_order_base_activity(osv.osv):
    """         
    Inherits from df.work.order.activity
    Defines the activity for service order base
    """
    _name = 'df.issue.service.order.base.activity'
    _description = 'Issue Service Order Base Activity'
    _inherit = 'df.work.order.activity'
  
    def closed_time_calc(self, cr, uid, ids, date_closed, date):
        """
        Function to calculate the closed time of an activity
        :param self: the self object of class Python
        :param cr: cursor to database
        :param integer uid: id of current user
        :param array ids: list of ids for which name should be read
        :param datetime date_closed: activity close date        
        :return: returns a dict with the calculated close time value
        :rtype: dict
        """
        date_from = date
        date_to = date_closed
        diff_hours = False
        if date_from and date_to:       
            from_dt = datetime.strptime(date_from, '%Y-%m-%d %H:%M:%S')
            to_dt = datetime.strptime(date_to, '%Y-%m-%d %H:%M:%S')
            timedelta = to_dt - from_dt
            diff_day = timedelta.days + float(timedelta.seconds) / 86400
            diff_hours = diff_day * 24  
            
        return {'value': {'close_time':diff_hours}}
            
    def check_date_consistency(self, cr, uid, ids, context = None):
        """ 
        Function to check the consistency of the activity date
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :return: True if the activity date is greater or equal than the order date or False if not
        :rtype: boolean
        """
        order_id=self.read(cr, uid, ids[0], ['order_id'])['order_id'][0]
        order=self.pool.get('df.issue.service.order.base').browse(cr,uid,order_id, context)
        order_date =order.date
        act_date = self.read(cr, uid, ids[0], ['date'])['date']
        return act_date >= order_date
    
    _columns = {
            'order_id': fields.many2one('df.issue.service.order.base',
                                        'Service Order', ondelete='cascade'),
            'date': fields.datetime('Date', required=True),
            'time_in_hours': fields.float('Time in hours'),
            'comments':fields.text('Comments', size=255, readonly=False),
            'channel_response_id': fields.many2one('crm.case.channel',
                                'Channel', help="Communication channel.",
                                                             required=True),                
            'solved': fields.boolean('Solved', required=True),
                
    }  
    _defaults = {
        'solved' : lambda *a: False
    }
    
    _constraints = [(check_date_consistency, _('Activity date cannot be previous than asociated service order date'),['date'])                    
        ]                
    
   
df_issue_service_order_base_activity()

class df_issue_service_order_base(osv.osv):
    """         
    Inherits from df.work.order
    Defines the service order base
    """
    _name = 'df.issue.service.order.base'
    _description = 'Issue Service Order Base'
    _inherits = {'df.work.order': "work_order_id"}
    _rec_name = "order_no"    
    
    def _get_order_employee(self, cr, uid, ids, context=None):
        """ 
        Function to get the orders assigned to employees
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :return: a dict with the id of the orders assigned to employees
        :rtype: dict
        """
        result = {}
        for employee in self.pool.get('df.work.order.employee').browse(cr, uid,
                                                         ids, context=context):
            result[employee.order_id.id] = True
        return result.keys()
    
    def _get_order_product(self, cr, uid, ids, context=None):
        """ 
        Function to get the orders associated to products
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :return: a dict with the id of the orders associated to products
        :rtype: dict
        """
        result = {}
        for product in self.pool.get('df.work.order.product').browse(cr, uid,
                                                        ids, context=context):
            result[product.order_id.id] = True
        return result.keys()
    
    def _calc_labor_total_amount(self, cr, uid, ids, args, context=None):
        """ 
        Function to get the labor total amount
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :return: a dict with the order ids as keys and the order labor amount as values
        :rtype: dict
        """
        res = {}
        cr.execute('''SELECT order_id, COALESCE(SUM(amount),0) 
                   FROM work_order_employee 
                   WHERE order_id IN %s GROUP BY order_id''', (tuple(ids),))
        amounts = dict(cr.fetchall())
        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = amounts.get(order.id, 0.0)
        return res
    
    def _calc_product_total_amount(self, cr, uid, ids, args, context=None):
        """ 
        Function to get the product total amount
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs
        :param dict context: context arguments, like lang, time zone        
        :return: a dict with the order ids as keys and the order product amount as values
        :rtype: dict
        """
        res = {}
        cr.execute('''SELECT order_id, COALESCE(
                    SUM(product_qty * price_unit),0) 
                    FROM work_order_product 
                    WHERE order_id IN %s GROUP BY order_id''',
                    (tuple(ids),))
        amounts = dict(cr.fetchall())
        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = amounts.get(order.id, 0.0)
        return res   
       
    _columns = {
            'work_order_id': fields.many2one('df.work.order', 'Work Order', 
                                         ondelete='cascade'),
            'date': fields.datetime('Date', required = True),   
            'contact_date': fields.datetime('Start Date'),
            'responsible_employee_id':fields.many2one('hr.employee',
                                             'Responsible', required=True),
            'comments': fields.text('Actual Situation Found', required=False),
            'name':fields.char('Description', required=True, size=128) ,
            'issue_id': fields.many2one('df.issue',
                                'Issue', domain=[('state', '<>', 'done'), ('level', '>', '1')]),
            'so_result': fields.selection(so_result, 'Result', required=True),
            'state':fields.selection(so_state, 'State', required=True),
            'issue_activity_ids': fields.one2many('df.issue.service.order.base.activity',
                                            'order_id', 'Activities'),  
            
    }   
    _defaults = {      
        'state':'open',
        'so_result':'unsolved',
        'company_id': lambda self, cr, uid,
            context: self.pool.get('res.company')._company_default_get(cr,
                                                 uid, 'df.issue.service.order.base',
                                                 context=context)
         
    }     
    
    _sql_constraints = [
        ('order_no_uniq', 'unique (order_no)',_('Duplicated Order Number!')),
    ] 
    
    def case_cancel(self, cr, uid, ids, *args):
        """ 
        Function executed when a service order is cancelled, call the model write method to update some fields(state)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs    
        :rtype: boolean
        :return: always true                
        """
        cases = self.browse(cr, uid, ids)
        for case in cases:
            data = {'state': 'cancelled'}
            self.write(cr, uid, [case.id], data)   
        return True
    
    def case_open(self, cr, uid, ids, *args):
        """ 
        Function executed when a service order is opened, call the model write method to update some fields(state)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs      
        :rtype: boolean
        :return: always true              
        """
        cases = self.browse(cr, uid, ids)
        for case in cases:
            data = {'state': 'open'}
            self.write(cr, uid, [case.id], data)   
        return True
    
    def case_close(self, cr, uid, ids, *args):
        """ 
        Function executed when a service order is cancelled, call the model write method to update some fields(state)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs       
        :raise exception: if the user is trying to close a service order without close date 
        :rtype: boolean
        :return: always true            
        """
        data = {}
        cases = self.browse(cr, uid, ids)
        for case in cases:
            if case.so_result == 'solved':
                data['state'] = 'done'
            else:
                data['state'] = 'closed'
            if case.date_end:
                data['date_end'] = case.date_end
            else:
                raise osv.except_osv(_("Error"),
                                     _('Service Order cannot be closed without a close date'))
            self.write(cr, uid, [case.id], data)   
        return True   
    
    def onchange_product_ids(self, cr, uid, ids, product_ids, labor_amount): 
        """ 
        Function executed when the order products changes, call the model write method to update some fields (product_amount and total_amount)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs       
        :param product_ids: list of products IDs
        :param labor_amount: the labor amount
        :return: a dict with the values of product_amount and total_amount    
        :rtype: dict   
        """       
        product_amount = 0.0
        for prod in product_ids:            
            if prod[0] == 0:
                product_amount += prod[2].get('product_qty', 0.0) * prod[2].get('price_unit', 0.0) 
            elif prod[0] == 1:
                product_amount += prod[2].get('product_qty', 0.0) * prod[2].get('price_unit', 0.0)
            elif prod[0] == 4:
                product = self.pool.get('df.work.order.product').browse(cr, uid, prod[1])
                product_amount += product.product_qty * product.price_unit
        total_amount = labor_amount + product_amount        
        self.write(cr, uid, ids, {'product_amount': product_amount, 'total_amount': total_amount})
        
        return {'value': {'product_amount': product_amount, 'total_amount': total_amount}}
    
    def onchange_employees_ids(self, cr, uid, ids, employee_ids, product_amount):   
        """ 
        Function executed when the order employees changes, call the model write method to update some fields (labor_amount and total_amount)
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs       
        :param array employee_ids: list of employees IDs
        :param number product_amount: the product amount
        :return: a dict with the values of labor_amount and total_amount      
        :rtype: dict
        """
        labor_amount = 0.0
        for empl in employee_ids:            
            if empl[0] == 0:
                labor_amount += empl[2].get('amount', 0.0)
            elif empl[0] == 1:
                labor_amount += empl[2].get('amount', 0.0)
            elif empl[0] == 4:
                employee = self.pool.get('df.work.order.employee').browse(cr, uid, empl[1])
                labor_amount += employee.amount
        total_amount = labor_amount + product_amount        
        self.write(cr, uid, ids, {'labor_amount': labor_amount, 'total_amount': total_amount})
        
        return {'value': {'labor_amount': labor_amount, 'total_amount': total_amount}}
    
    def _check_activity_date_consistency(self):
        """ 
        Function to check the consistency of the order dates
        :param self: the self object of class Python            
        :return: True if the creation_date is lesser than the closed_date or False if not
        :rtype: boolean
        """
        create_date = self.read(cr, uid, ids[0], ['creation_date'])
        close_date = self.read(cr, uid, ids[0], ['closed_date'])
        if close_date['closed_date'] and create_date['creation_date'] > close_date['closed_date']:
            return False
        return True
    
df_issue_service_order_base()
