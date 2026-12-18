#-*- coding:utf-8 -*-
'''
Created on 03/07/2012

@author: bedael
'''

from osv import fields, osv
import re
from tools.translate import _

def _check_code(code):
    if (code != False and re.match("^[a-zA-Z0-9_]+$", code)):
        return True
    else:
        return False
            
def _check_name(name):
    if (name != False and re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", name)):
        return True
    else:
        return False
    
class hr_payslip(osv.osv):
    '''
    Pay Slip
    '''

    _name = 'hr.payslip'
    _description = 'Pay Slip'
    _inherit = 'hr.payslip'
    _columns = {
                'payslip_run_id': fields.many2one('hr.payslip.run', 'Payslip Batches', readonly=True, states={'draft': [('readonly', False)]},
                                                  ondelete='cascade'),
    }
hr_payslip()

class hr_payroll_structure(osv.osv):
    _name = 'hr.payroll.structure'
    _inherit = 'hr.payroll.structure'
    _description = 'Salary Structure'
    
    def _get_rules_names(self, cr, uid, ids, name, args, context=None):
        """
        Forming a string containing a list of salary rule names.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ids for which name should be read
        @param name: List of function fields.
        @param args: Other arguments

        @return: Returns a string containing a list of salary rule names
        """
        result = {}
        
        for struct_id in ids:
            struct = self.browse(cr, uid, struct_id, context=context)
            
            lista = [rule.name for rule in struct.rule_ids if not rule.name.isspace()] or []
            result[struct_id] = ",".join(lista)
                            
        return result
    
    _columns = {
                'rule_ids_names': fields.function(_get_rules_names, type='char', string='Salary rules'),
    }

    def _check_structure_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1

    def _check_structure_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z_]+$", obj.code):
                return True
            else:
                return False

    def _check_payroll_structure_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
            
    def _check_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z ]+$", obj.name):
            if re.match("^[a-zA-Z() u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):
                return True
            else:
                return False

    _constraints = [
        (_check_name, _('The name just admit letters, parenthesis and blanks.'),
            ['name']),
        (_check_payroll_structure_name_spaces, _('The name must have at least one letter.'),
            ['name']),                               
        (_check_structure_unique_code, _('The reference must be unique.'),
            ['code']),
        (_check_structure_code, _('The reference just admit letters and underscore.'),
            ['code']),
        ] 
hr_payroll_structure()

class hr_salary_rule(osv.osv):

    _name = 'hr.salary.rule'
    _inherit = 'hr.salary.rule'
    
    _columns = {
                'condition_select': fields.selection([('none', 'Always True'), ('python', 'Python Expression')], "Condition Based on", required=True),
                'appears_on_history': fields.boolean('Appears on History', help="Used for save the rule on history."),
    }

    def _check_salary_rule_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.code):
                return True
            else:
                return False

    def _check_positive_fixed_amount(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.amount_fix >= 0:
                return True
            else:
                return False
            
    def _check_valid_range(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.condition_range_min <= obj.condition_range_max:
                return True
            else:
                return False

    def _check_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z ]+$", obj.name):
            if re.match("^[a-zA-Z() u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):
                return True
            else:
                return False
    
    def _check_salary_rule_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
    
    def _check_salary_rule_quantity(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.quantity != False:
            try:
                num=float(obj.quantity)
                
                return num >= 0
            except ValueError:
                return False

    def _check_salary_rule_sequence(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.sequence != False:
            try:
                num=int(obj.sequence)
                return num >= 0
            except ValueError:
                return False
                        
    _constraints = [
        (_check_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_salary_rule_name_spaces, _('The name must have at least one letter.'), 
            ['name']),                               
        (_check_salary_rule_code, _('The Salary Rule''s code just admit letter, number and underscore.'),
            ['code']),
        (_check_positive_fixed_amount, _('The fixed amount must be greater than 0 (Ex. 0,1,2...).'),
            ['amount_fix']),
        (_check_salary_rule_quantity, _('The quantity must be a positive float number (Ex. 1.0,2.0,...).'),
            ['quantity']),            
        (_check_salary_rule_sequence, _('The sequence must be a positive integer number (Ex. 1,2,...).'),
            ['sequence']),            
        (_check_valid_range, _('The "Maximum Range" must be greater than "Minimum Range".'),
            ['condition_range_min','condition_range_max']),
        ]

    _sql_constraints = [
        ('code_uniq', 'unique(code)', _('The code must be unique.')),
        ]

hr_salary_rule()

class hr_payroll(osv.osv):
    """
    Payrolls Definition          
    - Salary
    - Holidays
    - Stimulation
    """

    _name = 'hr.payroll'
    _description = 'Payroll Definition'
    _columns = {
        'name':fields.char('Name', size=256, required=True),
        'code':fields.char('Reference', size=64, required=True),
        'company_id':fields.many2one('res.company', 'Company', required=True),
        'currency_id': fields.many2one('res.currency', 'Currency', required=True),
        'note': fields.text('Description'),
        'rule_ids':fields.many2many('hr.salary.rule', 'df_payroll_salary_rule_rel', 'payroll_id', 'rule_id', 'Salary Rules'),
    }

    _defaults = {
        'company_id': lambda self, cr, uid, context: \
                self.pool.get('res.users').browse(cr, uid, uid,
                    context=context).company_id.id,
        'currency_id': lambda self, cr, uid, context: \
                self.pool.get('res.users').browse(cr, uid, uid,
                    context=context).company_id.currency_id.id,
    }

    def _check_payroll_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1

    def _check_payroll_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.code):
                return True
            else:
                return False
            
    def _check_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z ]+$", obj.name):
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):
                return True
            else:
                return False

    def _check_payroll_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
            
    _constraints = [
        (_check_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_payroll_name_spaces, _('The name must have at least one letter.'), 
            ['name']),            
        (_check_payroll_unique_code, _('The reference must be unique.'),
            ['code']),
        (_check_payroll_code, _('The reference just admit letters, numbers and underscore.'),
            ['code']),
        ]
    
    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'The code must be unique!'),
        ]
    
    def copy(self, cr, uid, id, default=None, context=None):
        """
        Create a new record in hr_payroll model from existing one
        @param cr: cursor to database
        @param uid: id of current user
        @param id: list of record ids on which copy method executes
        @param default: dict type contains the values to be override during copy of object
        @param context: context arguments, like lang, time zone

        @return: returns a id of newly created record
        """
        if not default:
            default = {}
        default.update({
            'code': self.browse(cr, uid, id, context=context).code + "(copy)",
            'company_id': self.pool.get('res.users').browse(cr, uid, uid, context=context).company_id.id
        })
        return super(hr_payroll, self).copy(cr, uid, id, default, context=context)

    def get_all_rules(self, cr, uid, payroll_ids, context=None):
        """
        Return 'id' and 'sequence' fields of salary rules related for each payroll in
        'payroll_ids' param.

        @param cr: cursor to database
        @param uid: id of current user
        @param payroll_ids: list of payroll
        @param context: context arguments, like lang, time zone

        @return: returns a dictionary where the 'value' key contain a list
        of tuples (id, sequence) of rules that are maybe to apply
        For example:{1000002: [(100011,5), (100012,5),(100013,10)]}
        """

        all_rules = []
        for payroll in self.browse(cr, uid, payroll_ids, context=context):
            for rule in payroll.rule_ids:
                tuple_ebb = (rule.id,rule.sequence)
                if tuple_ebb not in all_rules:
                    all_rules += [tuple_ebb]
            #all_rules += self.pool.get('hr.salary.rule')._recursive_search_of_rules(cr, uid, payroll.rule_ids, context=context)
        return all_rules
    
    def get_amount_to_pay_rule_id(self, cr, uid, payroll_id, context=None):
        """
        Return an 'id' of salary rule that identify the employee's amount to pay.

        @param cr: cursor to database
        @param uid: id of current user
        @param payroll_id: payroll for determine the employee's amount to pay salary rule
        @param context: context arguments, like lang, time zone

        @return: returns an integer identifying the employee's amount to pay salary rule
        """
        if not payroll_id: 
            return False
        
        cr.execute('''SELECT sr.sequence , sr.id as rule_id FROM df_payroll_salary_rule_rel AS psr \
                    INNER JOIN hr_salary_rule sr on (psr.rule_id = sr.id) \
                    WHERE psr.payroll_id = %s\
                    ORDER BY sr.sequence desc limit 1''', (payroll_id,))
        
        resFetch = cr.dictfetchone()
        if resFetch:
            return resFetch['rule_id']
        return False
    
hr_payroll()

class hr_payroll_validation(osv.osv):
    """
    Calc's validations.
    The basic function is compare two salary rules.
    """
    
    def _get_rules_from_payroll(self, cr, uid, ids, name, args, context=None):
        """
        Return 'id' field of salary rules related with the payrolls.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param name: list of function fields.
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns a dictionary where the 'value' key contain a list
         of salary rules id related with each payroll
        """
        result = {}    
        for id in ids:
            validation = self.browse(cr, uid, id, context=context)
            payroll = validation.payroll_id
            
            if not payroll:
                continue
            
            lista = []
            for rule in payroll.rule_ids:
                lista.append(rule.id)                    
                    
            result[id] = str(lista)
                            
        return result

    _name = 'hr.payroll.validation'
    _description = 'Calc Validation Definition'
    _columns = {
        'name':fields.char('Name', size=256, required=True),
        'code':fields.char('Code', size=64, required=True),
        'payroll_id': fields.many2one('hr.payroll', 'Payroll', required=True),
        'rule_one':fields.many2one('hr.salary.rule', 'First rule', required=True,
                                   domain="[('id','in', eval(rules_id and rules_id or '[]'))]"),
        'operator':fields.selection([
                       ('<','<'), ('<=','<='),
                       ('>','>'), ('>=','>='),
                       ('==','=='), ('<>','<>')
                   ],'Operator', required=True),
        'rule_two':fields.many2one('hr.salary.rule', 'Second rule', required=True,
                                   domain="[('id','in', eval(rules_id and rules_id or '[]'))]"),
        'rules_id': fields.function(_get_rules_from_payroll, type='char', string='Filtered rules'),
    }
    
    def onchange_payroll(self, cr, uid, ids, payroll_id=False,context=None):
        
        rule_ids = []
        
        if payroll_id:
            for rule in self.pool.get('hr.payroll').browse(cr,uid,payroll_id,context=context).rule_ids:
                rule_ids.append(rule.id)
                
        return {'value': {
                    'rule_one':None,
                    'rule_two':None,
                    'operator': None,
                    'rules_id': str(rule_ids),
                    }
                }
    
    def _check_validation_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1

    def _check_validation_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.code):
                return True
            else:
                return False
    
    def _check_validation_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z ]+$", obj.name):
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):
                return True
            else:
                return False
    
    def _check_payroll_validation_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
            
    def _check_distinct_rules(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.rule_one.id != obj.rule_two.id:
                return True
            else:
                return False

    _constraints = [
        (_check_validation_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_payroll_validation_name_spaces, _('The name must have at least one letter.'), 
            ['name']),            
        (_check_validation_unique_code, _('The code must be unique.'),
            ['code']),
        (_check_validation_code, _('The code just admit letters, numbers and underscore.'),
            ['code']),
        (_check_distinct_rules, _('The first rule and second rule must be distinct.'),
            ['rule_one','rule_two']),
        ]    
    
hr_payroll_validation()

class hr_salary_rule_category(osv.osv):
    """
    HR Salary Rule Category
    """

    _name = 'hr.salary.rule.category'
    _description = 'Salary Rule Category'
    _inherit = 'hr.salary.rule.category'
    
    def _check_category_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1
        
    _constraints = [            
        (_check_category_unique_code, _('The code must be unique.'),
            ['code']),
    ]
    
hr_salary_rule_category()

class contrib_register(osv.osv):
    '''
    Contribution Register
    '''

    _name = 'hr.contribution.register'
    _description = 'Contribution Register'
    _inherit = 'hr.contribution.register'
    
    def _check_contrib_unique_name(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('name', '=', asset.name),], context=None, count=True)
        return count == 1
        
    _constraints = [            
        (_check_contrib_unique_name, _('The name must be unique.'),
            ['name']),
    ]
    
contrib_register()
