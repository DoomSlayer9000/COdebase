#-*- coding:utf-8 -*-
'''
Created on 13/07/2012

@author: bedael
'''

from osv import fields, osv
import re

from tools.translate import _

class hr_payroll_holidays_compute(osv.osv):
    _name = 'hr.payroll.holidays.compute'
    _description = 'Holidays Compute Rules'
    def _get_rules_names(self, cr, uid, ids, name, args, context=None):
        """
        Return 'id' field of salary rules used for manipulate holiday ledger.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param name: list of function fields.
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns a dictionary where the 'value' key contain a list
         of salary rules id used for manipulate holiday ledger.
        """
        result = {}
        
        for holiday_id in ids:
            holiday = self.browse(cr, uid, holiday_id, context=context)
            
            lista = []
            for rule in holiday.rule_ids:
                lista += [rule.name]
                
            result[holiday_id] = ",".join(lista)
                            
        return result
    _columns = {
        'name':fields.char('Name', size=256, required=True),
        'code':fields.char('Reference', size=64, required=True),
        'is_for_days':fields.boolean('Is for days',  help="If true, the rule affects days else amount.", required=True),
        'rule_ids':fields.many2many('hr.salary.rule', 'df_holidays_salary_rule_rel', 'holiday_id', 'rule_id', 'Salary Rules'),
        'rule_ids_names': fields.function(_get_rules_names, type='char', string='Salary rules'),
    }
    _defaults = {
        'is_for_days':True
    }    
    
    def _check_holidays_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1

    def _check_holidays_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.code):
                return True
            else:
                return False
            
    def _check_holidays_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z0-9 ]+$", obj.name):
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):    
                return True
            else:
                return False

    def _check_holidays_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True

    _constraints = [
        (_check_holidays_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_holidays_name_spaces, _('The name must have at least one letter.'),
            ['name']),            
        (_check_holidays_unique_code, _('The reference must be unique.'),
            ['code']),
        (_check_holidays_code, _('The reference just admit letters, numbers and underscore.'),
            ['code']),
        ]
    
hr_payroll_holidays_compute()  
