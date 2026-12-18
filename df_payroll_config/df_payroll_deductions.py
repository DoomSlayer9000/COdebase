#-*- coding:utf-8 -*-
'''
Created on 12/07/2012

@author: bedael
'''
from osv import fields, osv
import re

from tools.translate import _

class hr_payroll_deduction_type(osv.osv):
    """
    Deduction Type Class          
    """

    _name = 'hr.payroll.deduction.type'
    _description = 'Deductions Type'
    _columns = {
        'name':fields.char('Name', size=256, required=True),
        'code':fields.char('Code', size=64, required=True),
        'rule_id':fields.many2one('hr.salary.rule','Salary Rule'),
        'update_submayor':fields.boolean('Update submayor',help='Sometimes a deduction is used only for deduct without a ledger control. In this case the field is unchecked.')
    }
    
    _defaults = {
        'update_submayor': True,
    }

    def _check_deduction_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1

    def _check_deduction_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.code):
                return True
            else:
                return False

    def _check_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #La expresión regular siguiente admite letras en mayúsculas y minúsculas, espacios, eñes mayúscula y minúscula
            
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):
                return True
            else:
                return False

    def _check_deduction_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
            
    _constraints = [
        (_check_name, _('The name just admit letters and blanks.'),
            ['name']),                    
        (_check_deduction_name_spaces, _('The name must have at least one letter.'),
            ['name']),                               
        (_check_deduction_unique_code, _('The code must be unique.'),
            ['code']),
        (_check_deduction_code, _('The code just admit letters, numbers and underscore.'),
            ['code']),
        ]

hr_payroll_deduction_type()

class hr_payroll_deductions(osv.osv):
    """
    Deductions Class          
    """

    _name = 'hr.payroll.deductions'
    _description = 'Deductions Update'
    _columns = {
        'amount_cash': fields.float('Amount Cash'),
        'available_amount': fields.float('Available Amount'),
        'employee_id':fields.many2one('hr.employee', 'Employee', required=True),
        'deduction_type_id':fields.many2one('hr.payroll.deduction.type', 'Deduction Type', required=True),
    }

    def _check_deduction_employee(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('employee_id', '=', asset.employee_id.id),
                                      ('deduction_type_id', '=', asset.deduction_type_id.id)], context=None, count=True)
        return count == 1
    _constraints = [
        (_check_deduction_employee, _('The employee must have only one deduction for each deduction type.'),
            ['employee_id', 'deduction_type_id']),
        ]
    
hr_payroll_deductions()
