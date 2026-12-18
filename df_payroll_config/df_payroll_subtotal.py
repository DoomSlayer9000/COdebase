#-*- coding:utf-8 -*-
'''
Created on 24/09/2012

@author: iliasnoel
'''
from osv import osv
from osv import fields
import time
import re
from datetime import datetime
from datetime import date as conv_date
from dateutil import relativedelta

from tools.translate import _

class hr_payroll_subtotal_type(osv.osv):
    ''' 
    Subtotal types 
    '''
    _name = 'hr.payroll.subtotal.type'
    _description = 'Subtotal Type'
    _columns = {
        'code': fields.char('Reference', size=64, required=True),
        'name':fields.char('Name', size=256, required=True),
        'payroll_compute_id': fields.many2one('hr.payroll', 'Compute in Payroll', required=True),
        'payroll_source_id': fields.many2one('hr.payroll', 'Payroll source', required=True, help="Payroll contain rule to compute."),
        'rule_id': fields.many2one('hr.salary.rule', 'Salary Rule', required=True, help="Rule to compute."),
        'field_name':fields.selection([
            ('company_id','Company'),
            ('department_id','Departament'),
            ('id','Employee'),
        ],'Subtotal for', select=True, required=True, help="Descriptor for subtotal's grouping method."),
        'is_last_payment': fields.boolean('Is last payment', help="Used for last payments."),
        'payment_count': fields.integer('Last payment count')
    }
    _default = {
        'payment_count': 0,
        'field_name': 'company_id',
    }    
    
    def _check_payroll_subtotal_unique_code(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', asset.code),], context=None, count=True)
        return count == 1

    def _check_payroll_subtotal_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.code):
                return True
            else:
                return False
            
    def _check_payroll_subtotal_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z0-9_]+$", obj.name):
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):    
                return True
            else:
                return False
            
    def _check_subtotal_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True        
    
    def _check_positive_count(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.payment_count >= 0:
                return True
            else:
                return False

    _constraints = [
        (_check_payroll_subtotal_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_subtotal_name_spaces, _('The name must have at least one letter.'),
            ['name']),                               
        (_check_payroll_subtotal_unique_code, _('The reference must be unique.'),
            ['code']),
        (_check_payroll_subtotal_code, _('The reference just admit letters, numbers and underscore.'),
            ['code']),
        (_check_positive_count, _('The count must be greater than 0 (Ex. 0,1,2...).'),
            ['payment_count'])
        ]
    
hr_payroll_subtotal_type()        

class hr_payroll_subtotal_data(osv.osv):
    ''' 
    Subtotals 
    '''
    _name = 'hr.payroll.subtotal.data'
    _description = 'Subtotal data'
    
    def get_interval(self, cr, uid, payroll_id, cicle_count, context = None):
        """
        Return date_start and date_end of a payslip run.

        @param cr: cursor to database
        @param uid: id of current user
        @param payroll_id: payroll id
        @param cicle_count: payslip run id to get date_start and date_end
        @param context: context arguments, like lang, time zone

        @return: returns a dictionary containing 'date_start' and 'date_end'
        for a payslip run passed as param.
        For example:{'date_start': '2014-07-01', 'date_end': '2014-07-31'}
        """

        dia = time.strftime('%Y-%m-01')
        ds = conv_date(int(dia[:4]),int(dia[5:7]), int(dia[8:]))
        
        dia = str(datetime.now() + relativedelta.relativedelta(months=+1, day=1, days=-1))[:10]
        de = conv_date(int(dia[:4]),int(dia[5:7]), int(dia[8:]))
                          
        interval = {'date_start': ds, 
                    'date_end': de }

        cr.execute('''select date_end, date_start \
                    from hr_payslip_run \
                    where payroll_id = %s and state = %s \
                    order by date_end desc limit %s''',
                    (payroll_id, 'close', cicle_count))

#        cycle_obj = self.pool.get("hr.payslip.run")
#        cycle_ids = cycle_obj.search(cr, uid, [('payroll_id','=',payroll_id),  ('state','=','close')], 
#                         order = 'date_end desc', limit = cicle_count, context = context)
        
        
        resFetc = cr.dictfetchone()
        if resFetc:
            res = dict(resFetc)
            
            interval['date_end'] = res['date_end']
            interval['date_start'] = res['date_start']
            
            res2 = cr.dictfetchall()
            
            for inter in res2:
                interval['date_start'] = inter['date_start']
                
        return interval
    
    def get_subtotal(self, cr, uid, subtotal_type, descriptor_id, context=None):
        """
        Return subtotal value for a subtotal type determined by a descriptor code.

        @param cr: cursor to database
        @param uid: id of current user
        @param subtotal_type: subtotal type
        @param descriptor_id: subtotal's descriptor code
        @param context: context arguments, like lang, time zone

        @return: returns a dictionary where the 'key' is subtotal type's code, and the 'value'
        is the subtotal value for that subtotal type code {subtotal_type.code: subtotal_value}
        """

        subtotal_obj = None

        if not subtotal_type.is_last_payment:
            subtotal_id = self.search(cr, uid, [('subtotal_type_id', '=', subtotal_type.id),
                                             ('rule_id', '=', subtotal_type.rule_id.id),
                                             ('field_name', '=', subtotal_type.field_name),
                                             ('descriptor_id', '=', descriptor_id.id)
                                            ])
            if subtotal_id:
                subtotal_obj = self.browse(cr, uid, subtotal_id[0], context = context)
                    
        subtotal_value = float(0.0)
        if subtotal_obj:
            subtotal_value = subtotal_obj.subtotal_value
        else:
            cicle_count = 1 if subtotal_type.payment_count < 1 else subtotal_type.payment_count
            interval = self.get_interval(cr, uid, subtotal_type.payroll_source_id.id, cicle_count, context = context)

            resource = self.pool.get('resource.resource')
            employee = self.pool.get('hr.employee')
            payslip = self.pool.get('hr.payslip')
            ps_line = self.pool.get('hr.payslip.line')
            payroll = self.pool.get('hr.payroll')
            
            if subtotal_type.field_name == 'company_id':
                company_id = descriptor_id
                resource_ids = resource.search(cr, uid, [('company_id', '=', company_id.id)])
                employee_ids = employee.search(cr, uid, [('resource_id', 'in', resource_ids)])
                
            else:
                company_id = context['current_user_company_id'] 
                resource_ids = resource.search(cr, uid, [('company_id', '=', company_id)])
                employee_ids = employee.search(cr, uid, [('resource_id', 'in', resource_ids), 
                                                         (subtotal_type.field_name, '=', descriptor_id.id)])
            
            payroll_ids = [subtotal_type.payroll_source_id.id]
            #payroll_ids.extend(payroll.search(cr, uid, [('parent_id','=', subtotal_type.payroll_compute_id.id)]))
                  
            payslip_ids = payslip.search(cr, uid, [('employee_id', 'in', employee_ids), 
                                                   ('date_from', '>=', interval['date_start']), 
                                                   ('date_to', '<=', interval['date_end']),
                                                   ('payroll_id', 'in', payroll_ids)
                                                   ])
            
            ps_line_ids = ps_line.search(cr, uid, [('slip_id', 'in', payslip_ids),
                                                   ('code', '=', subtotal_type.rule_id.code)
                                                   ])
            
            ps_line_obj = ps_line.browse(cr, uid, ps_line_ids, context = context)
            subtotal_rule = float(0.00)
            
            for psl in ps_line_obj:
                subtotal_rule += psl.amount
            
            if not subtotal_type.is_last_payment:
                self.create(cr, uid, {'rule_id': subtotal_type.rule_id.id, 'field_name': subtotal_type.field_name, 
                                     'descriptor_id': descriptor_id.id, 'subtotal_value': subtotal_rule, 'subtotal_type_id': subtotal_type.id}, context = context)
            subtotal_value = subtotal_rule
            
        return {subtotal_type.code: subtotal_value}    
    
    _columns = {
        'rule_id': fields.many2one('hr.salary.rule', 'Salary Rule', required=True),
        'field_name': fields.char('Field name', size=50, required = True), 
        'descriptor_id': fields.integer('Descriptor code', required = True),
        'subtotal_value': fields.float('Subtotal value', required=False, help="Subtotal value, applied for this rule."),
        'subtotal_type_id':fields.many2one('hr.payroll.subtotal.type','Subtotal Type', required=True),
    }
        
hr_payroll_subtotal_data()
