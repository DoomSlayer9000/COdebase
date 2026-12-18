#-*- coding:utf-8 -*-
'''
Created on 12/07/2012

@author: bedael
'''
from osv import  osv
from tools.translate import _

class hr_payroll_deductions_update(osv.osv):
    _inherit = 'hr.payroll.deductions'
    _name = 'hr.payroll.deductions'
    
    def _check_positive_amount_cash(self, cr, uid, ids, context=None):
        if not ids:
            return False
        
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.amount_cash < 0:
            return False
        
        return True
    
    def _check_positive_available_amount(self, cr, uid, ids, context=None):
        if not ids:
            return False
        
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.available_amount < 0:
            return False
        
        return True
            
    _constraints = [
        (_check_positive_amount_cash, _("'Amount Cash' must be greater or equal than 0 (Example: 0,1.5,2,5,etc.)"),
            ['amount_cash']),
        (_check_positive_available_amount, _("'Available Amount' must be greater or equal than 0 (Example: 0,1.5,2,5,etc.)"),
            ['available_amount'])
        ]

    def deduction_update(self, cr, uid, pay_cycle, employee, context = None):
        """
        This method update the deduction ledger, depending if it is necessary.
        Sometimes a deduction is used only for deduct without a ledger control (like a pension)
        In this case a deduction type's field 'update_submayor' is False.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param pay_cycle: Payslip run which is calling this method
        @param employee: Employee associated
        """

        type_obj = self.pool.get('hr.payroll.deduction.type')
        type_ids = type_obj.search(cr, uid, [], context=context)
        type_lst = type_obj.browse(cr, uid, type_ids, context=context)
               
        payslip_obj = self.pool.get('hr.payslip')
        payslip_ids = payslip_obj.search(cr, uid, [('payroll_id', '=', pay_cycle.payroll_id.id),
                                                   ('payslip_run_id', '=', pay_cycle.id),
                                                   ('employee_id', '=', employee.id)], context = context)

        ps_line_obj = self.pool.get('hr.payslip.line')
        for tipo in type_lst:
            if tipo.update_submayor:
                line_ids = ps_line_obj.search(cr, uid, [('slip_id', '=', payslip_ids[0]),
                                                        ('salary_rule_id', '=', tipo.rule_id.id),
                                                        ('employee_id', '=', employee.id)], context = context)
                line_lst = ps_line_obj.browse(cr, uid, line_ids, context = context)
                
                if line_lst:
                    deduction_ids = self.search(cr, uid, [('employee_id', '=', employee.id),
                                                               ('deduction_type_id', '=', tipo.id)], context = context)
                    
                    if deduction_ids:
                        deducion_lst = self.browse(cr, uid, deduction_ids, context = context)
                        deducion_lst[0].available_amount -= line_lst[0].total
                        self.write(cr, uid, deducion_lst[0].id, {'available_amount':deducion_lst[0].available_amount}, context = context)
    
hr_payroll_deductions_update()

