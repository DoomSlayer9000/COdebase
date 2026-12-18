#-*- coding:utf-8 -*-
'''
Created on 02/08/2012

@author: bedael
'''
from osv import fields, osv
import time
from datetime import datetime
from dateutil import relativedelta

from tools.translate import _

class hr_payroll_evaluation(osv.osv):
    """
    Evaluation Class          
    """
    _name = 'hr.payroll.evaluation'
    _description = 'Evaluation Bonification Prepayroll'
    
    def amount_over_compute(self, cr, uid, ids, field_name, arg, context=None):
        if not ids: 
            return {}

        res = {}

        for record in self.browse(cr, uid, ids, context=context):            
            if record.month_real > record.month_plan:  
                res[record.id] = record.month_real - record.month_plan
            else:
                res[record.id] = 0.000

        return res
    
    _columns = {
        'evaluation': fields.float('Month Evaluation'),
        'plan': fields.float('Month Production Plan'),
        'real': fields.float('Month Production Real'),
        'employee_id':fields.many2one('hr.employee', 'Employee', required=True),
        'amount_over': fields.function(amount_over_compute, method=True, type='float', string='Amount Over'),       
        #'ips_value': fields.function(amount_over_compute, method=True, type='float', string='Amount Over'), 
        #### EBB#'employee_id':fields.many2one('df.employee', 'Employee', required=True),
    }
    

hr_payroll_evaluation()

class hr_payroll_globaldata(osv.osv):
    """
    Global clas for bonifocation compute:
    Amount to fix pay
    Amount to pay IPS
    """
    _name = 'hr.payroll.globaldata'
    _description = 'Global clas for bonifocation compute'
    _columns = {
        'date_from': fields.date('Evaluation Date From', required=True),
        'date_to': fields.date('Evaluation Date To', required=True),
        'global_amount': fields.float('Amount for Global distribution '),
        'ips_amount': fields.float('Amount for IPS distribution'),
    }
    _default={
        'date_from': lambda *a: time.strftime('%Y-%m-01'),
        'date_to': lambda *a: str(datetime.now() + relativedelta.relativedelta(months=+1, day=1, days=-1))[:10],
        'global_amount':0.00,
        'ips_amount':0.00,     
    }
    
    def _check_dates(self, cr, uid, ids, context=None):
        for globaldata in self.browse(cr, uid, ids, context=context):
            if globaldata.date_from > globaldata.date_to:
                return False
        return True
    
    def _check_positive_global_amount(self, cr, uid, ids, context=None):
        if not ids:
            return False
        
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.global_amount < 0:
            return False
        
        return True
    
    def _check_positive_ips_amount(self, cr, uid, ids, context=None):
        if not ids:
            return False
        
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.ips_amount < 0:
            return False
        
        return True
            
    _constraints = [
        (_check_dates, _("Global data period: 'Date From' must be before 'Date To'."), ['date_from', 'date_to']),
        (_check_positive_global_amount, _("'Amount for Global distribution' must be greater or equal than 0 (Example: 0,1.5,2,5,etc.)"),
            ['global_amount']),
        (_check_positive_ips_amount, _("'Amount for IPS distribution' must be greater or equal than 0 (Example: 0,1.5,2,5,etc.)"),
            ['ips_amount'])
        ]  
   
    
hr_payroll_globaldata()