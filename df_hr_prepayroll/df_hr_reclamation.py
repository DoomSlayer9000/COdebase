'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
import datetime
import time

class df_hr_prepayroll_reclamation(osv.osv):
    """
        Desoft's solution that promotes the claims carried out to is prosecuted 
        in the closing of prepayroll that correspond.
    """
    _name = "df.hr.prepayroll.reclamation"
    _description = "Employee's Reclamations"
    _rec_name = "employee_id"
    _columns = {
        'employee_id': fields.many2one('hr.employee','Employee',required = True, domain="[('status','!=','not_hired'),('status','!=','in_hiring')]", ondelete="cascade"),        
        'date': fields.date('Date',required = True),
        'type': fields.selection([('to_be_pay','To be pay'),('to_be_discount','To be discount')],string="Type"),
        'cause': fields.text("Cause"),   
    }
    
    def _check_date(self, cr, uid, ids, context=None):
        """
            It verifies that the date of the claim is or previous or equal to the current date.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        reclamation = self.browse(cr, uid, ids[0], context=None)
        date = datetime.datetime.strptime(reclamation.date, '%Y-%m-%d')
        if date.date() > datetime.date.today():
            return False
        return True
    
    def _check_is_hired_employee_date(self, cr, uid, ids, context=None):
        """
            It verifies that the date of the claim this in the period of the contract of the employee.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        reclamation = self.browse(cr, uid, ids[0], context=None)
        return self.pool.get('hr.employee')._is_hired_date(cr,uid,reclamation.employee_id.id,reclamation.date)
    
    _constraints = [
                      (_check_date, 'The date must be less than today', []),
                      (_check_is_hired_employee_date, 'The employee is not hired in the selected date.', []),
                   ]  
    _defaults = { 
                 'date': lambda *a: time.strftime("%Y-%m-%d"),
                }  

df_hr_prepayroll_reclamation()


class df_hr_prepayroll_reclamation_time(osv.osv):
    """
        Desoft's solution that promotes the claims in time carried out to is prosecuted 
        in the closing of prepayroll that correspond.
    """
    _name = "df.hr.prepayroll.reclamation.time"
    _description = "Employee's Time Reclamations"
    _inherits = { "df.hr.prepayroll.reclamation": 'reclamation_id'}
    _columns = {
        'reclamation_id': fields.many2one('df.hr.prepayroll.reclamation','Reclamation',required = True,ondelete='cascade'),        
        'hours': fields.float('Hours',required=True, help='Hour format 00:00.'),
    }
    
    def _check_hours(self, cr, uid, ids, context=None):
        """
            It verifies that it exists decoied time.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        reclamation = self.browse(cr, uid, ids[0], context=None)
        return reclamation.hours > 0
    
    _constraints = [
                      (_check_hours, 'The hours must be greater than 0', []),
                   ]  
    _defaults = { 
                 'hours': 1.0,
                }  

df_hr_prepayroll_reclamation_time()

class df_hr_prepayroll_reclamation_amount(osv.osv):
    """
        Desoft's solution that promotes the claims in amount carried out to is prosecuted 
        in the closing of prepayroll that correspond.
    """
    _name = "df.hr.prepayroll.reclamation.amount"
    _description = "Employee's Amount Reclamations"
    _inherits = { "df.hr.prepayroll.reclamation": 'reclamation_id'}
    _columns = {
        'reclamation_id': fields.many2one('df.hr.prepayroll.reclamation','Reclamation',required = True,ondelete='cascade'),        
        'amount': fields.float('Amount',required=True),
    }
    
    def _check_amount(self, cr, uid, ids, context=None):
        """
            It verifies that it exists decoied amount.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        reclamation = self.browse(cr, uid, ids[0], context=None)
        return reclamation.amount > 0.0
    
    _constraints = [
                      (_check_amount, 'The amount must be greater than 0', []),
                   ] 
    _defaults = { 
                 'amount': 1.0,
                }    

df_hr_prepayroll_reclamation_amount()

class hr_payslip_input(osv.osv):
    """
        Class Payslip Input of Desofts that he inherits for extension of the class OpenERP's Payslip Input.
    """
    _inherit = 'hr.payslip.input'
    _columns = {
        'payslip_id': fields.many2one('hr.payslip', 'Pay Slip'),
        'sequence': fields.integer('Sequence'),
        'code': fields.char('Code', size=52),
        'contract_id': fields.many2one('hr.contract', 'Contract',ondelete="cascade"),
        'name': fields.text('Description'),
        'employee_id': fields.many2one('hr.employee', 'Employee',required=True, ondelete="cascade"),
        'pay_period_id': fields.many2one('df.hr.pay.period', "Pay period", required=True),
        'date': fields.date('Date',required=True),
        'amount': fields.float('Amount',required=True),
    }
    
    def _check_date(self, cr, uid, ids, context=None):
        """
            It verifies that the date is smaller to the current date.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        reclamation = self.browse(cr, uid, ids[0], context)
        date = datetime.datetime.strptime(reclamation.date, '%Y-%m-%d')
        if date.date() > datetime.date.today():
            return False
        return True
    
#    def _check_period_date(self, cr, uid, ids, context=None):
#        reclamation = self.browse(cr, uid, ids[0], context=None)
#        date_from = datetime.datetime.strptime(reclamation.date_from, '%Y-%m-%d')
#        date_to = datetime.datetime.strptime(reclamation.date_to, '%Y-%m-%d')
#        if date_from.date() >= date_to.date()  or date_to.date() > datetime.date.today():
#            return False
#        return True 
 
    
    def _check_is_hired_employee_date(self, cr, uid, ids, context=None):
        """
            It verifies that the employee is contracted in the date selected.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        reclamation = self.browse(cr, uid, ids[0], context=None)
        return self.pool.get('hr.employee')._is_hired_period(cr,uid,reclamation.employee_id.id,reclamation.pay_period_id.start_date,reclamation.pay_period_id.end_date)
    
    _constraints = [
                      (_check_date, 'The date must be less than today.', []),
                      (_check_is_hired_employee_date, 'The employee is not hired in the selected date.', []),
                   ]  
    _defaults = { 
                 'date': lambda *a: time.strftime("%Y-%m-%d"),
                }  
 
hr_payslip_input()
