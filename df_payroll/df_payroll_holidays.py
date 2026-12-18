#-*- coding:utf-8 -*-
'''
Created on 13/07/2012

@author: bedael
'''

#
#Add from df_hr_holidays
#
from osv import fields, osv
import time
from tools.translate import _ 
import math

class res_company(osv.osv):
    _inherit = "res.company"
    
    _columns = {
                 'holidays_account_id': fields.many2one('account.account','Holidays Account'),
               }
res_company()


class df_hr_holidays_subsidiary_ledger_crosstab(osv.osv_memory):        
        """
        Report Crosstab
        """    
        _inherit = 'df.hr.holidays.subsidiary.ledger.crosstab'
            
        def onchange_employee(self,cr, uid, ids,employee_id,contract_id,context=None):
            if employee_id and contract_id:
                obj_sub_ledger_emp = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
                sub_ledger_emp_id = obj_sub_ledger_emp.search(cr,uid,[('contract_id','=',contract_id)])
                if sub_ledger_emp_id: 
                    read = obj_sub_ledger_emp.read(cr,uid,sub_ledger_emp_id,['total_days_months','total_amounts_months'])
                    days_months = read[0]['total_days_months']
                    amounts_months = read[0]['total_amounts_months'] 
                    return {'value':{'days_months':days_months,'amounts_months':amounts_months}}
                else:
                    return {'value':{'days_months':0.0,'amounts_months':0.0}}
            return {'value':{}}
             
df_hr_holidays_subsidiary_ledger_crosstab()

class df_hr_holidays_subsidiary_ledger_wzd(osv.osv_memory):
    _inherit = 'df.hr.holidays.subsidiary.ledger.wzd'
    
    _columns = {
                'total_not_selected': fields.float('Total Not Selected', digits=(6,2), help="Sum of the amounts of the employees not selected."),
                'new_balance': fields.float('New Balance', digits=(6,2), help="Sum of the amounts of the employees not selected plus the total of accumulated amount.The value of the new balance must be equal to the holiday's account balance."),
                'account_balance': fields.float("Holiday's Account Balance", digits=(6,2),help="Holiday's account balance."),
    }
    
    def _get_total_account(self, cr, uid, context=None):
        company = self.pool.get('res.users').browse(cr,uid,uid).company_id
        account_balance = 0.0
        if company and company.holidays_account_id:
            result = self.pool.get('account.account')._account_account__compute(cr, uid,[company.holidays_account_id.id],'balance',arg=None,context=None,query='',query_params=())
            if 'balance' in result: 
                account_balance = result['balance']
        return account_balance                    
    
    _defaults = {
                  'account_balance': _get_total_account,                  
                }
    
    def onchange_crosstab(self, cr, uid, ids, crosstab_ids,context=None):
        amounts_months = 0.0
        crosstab = self.pool.get('df.hr.holidays.subsidiary.ledger.crosstab')
        contract_ids = []
        for cross in crosstab_ids:
            if 'amounts_months' in cross[2] and cross[2]['amounts_months']: 
                amounts_months += cross[2]['amounts_months']
            if 'contract_id' in cross[2] and cross[2]['contract_id']:
                contract_ids.append(cross[2]['contract_id'])
        obj_sub_employee = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
        total_amount_old = 0.0
        sub_employee_ids = obj_sub_employee.search(cr,uid,[('contract_id','not in',contract_ids)])
        result =  obj_sub_employee._function_get_total_amount_months(cr,uid,sub_employee_ids)         
        for id in sub_employee_ids:
            total_amount_old += result[id]
            
        return {'value':{'total_not_selected':total_amount_old,
                         'new_balance':amounts_months + total_amount_old,
                         }}
        
    def adjust_values(self, cr, uid, ids, context=None):
         """
         Accomplish the adjustment of the values of the holidays subsidiary ledger

         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         @param ids: ids that referenced in the view.
         @param context: additional data from the view.

         @return: dictionary with Description of the action of the model df.hr.holidays.subsidiary.ledger.employee

         """

         obj = self.browse(cr,uid,ids[0])
         if obj.crosstab_ids:
             obj_subsidiary_ledger = self.pool.get('df.hr.holidays.subsidiary.ledger')
             obj_sub_ledger_emp = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
             total_amount_new = 0.0
             contract_ids = []
             for cross in obj.crosstab_ids:
                 total_amount_new += cross.amounts_months
                 contract_ids.append(cross.contract_id.id)
             obj_sub_employee = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
             total_amount_old = 0.0
             sub_employee_ids = obj_sub_employee.search(cr,uid,[('contract_id','not in',contract_ids)])
             result =  obj_sub_employee._function_get_total_amount_months(cr,uid,sub_employee_ids)         
             for id in sub_employee_ids:
                 total_amount_old += result[id]
                              
             obj_company = self.pool.get('res.company')
             company_ids = obj_company.search(cr,uid,[])
             for company in obj_company.browse(cr,uid,company_ids):
                    holidays_account = company.holidays_account_id
                    if not holidays_account:
                        raise osv.except_osv(_('Error'),_("You can't perform a closure because you have not set the holidays account of your company."))
                    else: 
                        result = self.pool.get('account.account')._account_account__compute(cr, uid,[holidays_account.id],'balance',
                                                                                                arg=None,context=None,query='',query_params=())
                        if 'balance' in result: 
                            if result['balance'] != total_amount_old + total_amount_new:
                                raise osv.except_osv(_('Error'),_("The adjust doesn't fit with the balance of the holidays account."))
                        elif total_amount_old + total_amount_new != 0.0:
                            raise osv.except_osv(_('Error'),_("The adjust doesn't fit with the balance of the holidays account."))     
             for cross in obj.crosstab_ids:
                 sub_ledger_emp_id = obj_sub_ledger_emp.search(cr, uid,[('contract_id','=',cross.contract_id.id)] , context=context)
                 days_months = amounts_months = 0.0
                 if not sub_ledger_emp_id:
                     sub_id = obj_sub_ledger_emp.create(cr,uid,{'contract_id':cross.contract_id.id,
                                                                'employee_id':cross.employee_id.id,
                                                                'total_days_months':cross.days_months,
                                                                'total_amounts_months':cross.amounts_months
                                                               },context = context)
                     sub_ledger_emp_id = [sub_id]
                     days_months = cross.days_months
                     amounts_months = cross.amounts_months
                 else:
                     read = obj_sub_ledger_emp.read(cr,uid,sub_ledger_emp_id,['total_days_months','total_amounts_months'])
                     days_months = cross.days_months - read[0]['total_days_months']
                     amounts_months = cross.amounts_months - read[0]['total_amounts_months']
                 sub_id = self.pool.get('df.hr.holidays.subsidiary.ledger').create(cr, uid, {'subsidiary_ledger_employee_id':sub_ledger_emp_id[0],
                                                                                    'days_months':days_months,
                                                                                    'amounts_months':amounts_months,
                                                                                    'annotation_date':time.strftime('%Y-%m-%d'),
                                                                                    'operation':"adjust",
                                                                                    'state':'created',
                                                                                    'create_by':cross.create_by.id,
                                                                                    })
                 self.pool.get('df.hr.holidays.subsidiary.ledger').write(cr, uid,[sub_id],{'state':'approved'},context = context)
             models_data = self.pool.get('ir.model.data')
             tree_view = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_employee_view_tree')
             form_view = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_employee_view_form')
             return  {
                  'view_type': 'form',
                  'view_mode': 'tree',
                  'res_model': 'df.hr.holidays.subsidiary.ledger.employee',
                  'view_id': False,
                  'views': [(tree_view and tree_view[1] or False, 'tree'),
                            (form_view and form_view[1] or False, 'form')],
                  'type': 'ir.actions.act_window',
                  'target': 'current',
                  'context':context,
                }
         
df_hr_holidays_subsidiary_ledger_wzd()

class df_hr_holidays_subsidiary_ledger_employee(osv.osv):
    
    _inherit = 'df.hr.holidays.subsidiary.ledger.employee'
    
    def _function_get_total_amount_months(self, cr, uid, ids, field_name=None, args=None, context=None):
        """
        Forming a total amount on months.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ids for which name should be read
        @param field_name: List of function fields.
        @param args: Other arguments
        @param context: context arguments, like lang, time zone

        @return: Returns a total amount on months
        """

        res = {}.fromkeys(ids,0.0)
        for subsidiary_ledger_emp in self.browse(cr, uid, ids, context=context):
            last_subsidiary_ledger = None
            for subsidiary_ledger in subsidiary_ledger_emp.subsidiary_ledger:
                if subsidiary_ledger.amounts_months:
                    last_subsidiary_ledger = subsidiary_ledger
            if last_subsidiary_ledger:
                res[subsidiary_ledger_emp.id] =  last_subsidiary_ledger.amounts_accrued
#            amounts_months = 0.0
#            for subsidiary_ledger in subsidiary_ledger_emp.subsidiary_ledger:
#                if subsidiary_ledger.amounts_months:                
#                    amounts_months += subsidiary_ledger.amounts_months     
#            res[subsidiary_ledger_emp.id] =  amounts_months
        return res

    _columns = {
                'total_amounts_months':fields.function(_function_get_total_amount_months, string='Amounts accrued', type='float', help="Amount accrued to date"),
    }
    
df_hr_holidays_subsidiary_ledger_employee()


#---------------------------------
#     Submayor de vacaciones
#---------------------------------
 

class df_hr_holidays_subsidiary_ledger(osv.osv):
    _inherit = "df.hr.holidays.subsidiary.ledger"
                
    def close_initial_charge(self, cr, uid,*args):
        """
        Making some actions to close holidays initial charge. In other module (Maybe df_payroll_account)
         there is necessary to make another actions with holiday's account

        @param cr: cursor to database
        @param uid: id of current user
        @param args: other arguments
        """
        
        context = {}
        user = self.pool.get('res.users').browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
          
        if user.company_id and not user.company_id.holidays_initial_charge_done:
            self.pool.get('res.company').write(cr,uid,[user.company_id.id],{'holidays_initial_charge_done':True}, context=context)
        
        self.pool.get('df.hr.init.config')._update_holidays_menus(cr,uid,None)
        
        action = {
            'type': 'ir.actions.act_window',
            'view_type': 'tree',
            'view_mode': 'tree,form',
            'res_model': 'df.hr.holidays.subsidiary.ledger.employee',
            'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_employee_view_tree')[1],
            'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holiday_sl_consultation_item_menu')[1]
        }
        return action
    
    def _check_days_amount1(self, cr, uid, ids, context=None):
            amounts_months = self.read(cr,uid,ids[0],['amounts_months'])['amounts_months']
            total_days_months = self._function_get_total_time(cr,uid,ids)[ids[0]]
            total_amount_months = self._function_get_total_amount(cr,uid,ids)[ids[0]]
            if (total_days_months != 0 and amounts_months == 0 and total_amount_months == 0):
                return False
            return True    
    
    def _check_days_amount2(self, cr, uid, ids, context=None):
            days_months = self.read(cr,uid,ids[0],['days_months'])['days_months']
            total_days_months = self._function_get_total_time(cr,uid,ids)[ids[0]]
            total_amount_months = self._function_get_total_amount(cr,uid,ids)[ids[0]]
            if (days_months == 0 and total_days_months == 0 and total_amount_months != 0):
                return False
            return True    
            
    _constraints = [
                       (_check_days_amount1, "The total amount accumulated must be different than zero when the total days accumulated is different than zero.", []),
                       (_check_days_amount2, "The total days accumulated must be different than zero when the total amount accumulated is different than zero.", []),
                   ]    
   
df_hr_holidays_subsidiary_ledger()


#
#Old done
#
class hr_payroll_holidays_update(osv.osv):
    _inherit ='hr.payroll.holidays.compute'
    _name = 'hr.payroll.holidays.compute'
    
    def update_holidays(self, cr, uid, date_end, payslip_ids, context = None):
        """
        Updating the holiday's ledger and generating the corresponding account move for a
        list of employees.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param date_end: Date for the account move
        @param payslip_ids: List of payslip run ids for which holiday's ledger will be updated
        @param context: context arguments, like lang, time zone
        """
        
        payslip_obj = self.pool.get('hr.payslip')
        holiday_obj = self.pool.get('df.hr.holidays.subsidiary.ledger')
        
        for payslip in payslip_obj.browse(cr, uid, payslip_ids, context=context):
            
            cr.execute('SELECT DISTINCT(wd.contract_id) AS contract_id\
                        FROM hr_contract c INNER JOIN hr_payslip_worked_days wd ON wd.contract_id = c.id\
                            INNER JOIN hr_payslip_line pl ON pl.worked_days_id = wd.id\
                        WHERE pl.slip_id = %s'%(payslip.id))
            
            for contract in cr.dictfetchall():
                contract_id = contract['contract_id']
                contract = self.pool.get('hr.contract').browse(cr,uid,contract_id) 
                if contract.state == 'approved':
                    cr.execute('SELECT h_emp.id AS subsidiary_ledger_employee_id FROM df_hr_holidays_subsidiary_ledger_employee h_emp\
                                WHERE h_emp.employee_id = %s AND h_emp.contract_id = %s'%(payslip.employee_id.id, contract_id))
                    res = cr.dictfetchone()
                    if res:
                        subsidiary_ledger_employee_id = res['subsidiary_ledger_employee_id']
                        
                        cr.execute('''SELECT pl.employee_id, pl.salary_rule_id, wd.contract_id, hc_emp.is_for_days, SUM(total) AS total
                                        FROM hr_payslip_line pl INNER JOIN hr_payslip_worked_days wd ON pl.worked_days_id = wd.id
                                            INNER JOIN hr_salary_rule sr ON pl.salary_rule_id = sr.id
                                            INNER JOIN df_holidays_salary_rule_rel rule_x_hol ON rule_x_hol.rule_id = sr.id
                                            INNER JOIN hr_payroll_holidays_compute hc_emp ON rule_x_hol.holiday_id = hc_emp.id
                                        WHERE wd.contract_id = %s AND pl.slip_id = %s
                                        GROUP BY pl.employee_id, pl.salary_rule_id, wd.contract_id, hc_emp.is_for_days'''%(contract_id,payslip.id))
                        
                        days_months = 0.0
                        amounts_months = 0.0
                        
                        for hol_subtotal in cr.dictfetchall():
                            if hol_subtotal['is_for_days']:
                                days_months = hol_subtotal['total']
                            else:  
                                amounts_months = hol_subtotal['total']
                                
                        if days_months > 0.0:
                            record = {'subsidiary_ledger_employee_id': subsidiary_ledger_employee_id,
                                      'operation': 'automatic',
                                      'annotation_date': date_end,
                                      'payroll_number': 0,
                                      'days_months': days_months,
                                      'amounts_months': amounts_months
                                      }
                            
                            holiday_obj.create(cr, uid, record, context = context)
            
        return True
   
hr_payroll_holidays_update()

 
