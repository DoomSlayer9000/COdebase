#-*- coding:utf-8 -*-
'''
Created on 13/07/2012

@author: Eduardo Barea Bermudez
'''

from osv import fields, osv
from tools.translate import _
import time
from calendar import month

('draft', 'Draft'),

MONTH_SELECTION = [('1', _('January')),   ('2', _('February')),      ('3', _('March')),
                ('4', _('April')),     ('5', _('May')),           ('6', _('June')),
                ('7', _('July')),      ('8', _('August')),        ('9', _('September')),
                ('10', _('October')),   ('11', _('November')),      ('12', _('December'))]

class df_payroll_sc408(osv.osv):
    
    _name = 'df.payroll.sc408'
    _order = 'year,employee_last_name1,employee_last_name2,employee_name'
    
    def _get_sc408_name(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}.fromkeys(ids,' ')
        
        for sc408 in self.browse(cr, uid, ids, context=context):
            
            res[sc408.id] =  _('SC 4-08 of %s')%(sc408.employee_id.full_name)
        
        return res
    
    def _get_total_employee_lines_sc408(self, cr, uid, ids, field_name=None, args=None, context=None):
        
        res = {}.fromkeys(ids,0.0)
        
        for sc408 in self.browse(cr, uid, ids, context=context):
            res[sc408.id] = sc408.month_1 + sc408.month_2 + sc408.month_3 + sc408.month_4 
            res[sc408.id] += sc408.month_5 + sc408.month_6 + sc408.month_7 + sc408.month_8
            res[sc408.id] += sc408.month_9 + sc408.month_10 + sc408.month_11 + sc408.month_12
        return res
    
    def _get_total_accrued(self,is_detailed_entry, total, total_from_lines):
        total_amount = 0.0
            
        if not is_detailed_entry:
            total_amount = total
        else:
            total_amount = total_from_lines
        
        return total_amount
    
    def _get_total_employee_sc408(self, cr, uid, ids, field_name=None, args=None, context=None):
        
        res = {}.fromkeys(ids,0.0)
        
        for sc408 in self.browse(cr, uid, ids, context=context):
            
            res[sc408.id] =  self._get_total_accrued(sc408.is_detailed_entry, sc408.total, sc408.total_from_lines)
        
        return res
    
    def get_field_name(self, month):
        return 'month_%s'%month
    
    def get_month_name(self,field_name):
        
        field_splited = field_name.split('_')
        if field_splited.__len__()<= 1:
            return False
        
        return field_splited[1]
    
    
    def _get_total_month(self, cr, uid, ids, field_name=None, args=None, context=None):
        
        res = {}.fromkeys(ids,0.00)
        if field_name:
            
            month = self.get_month_name(field_name)
            if not month:
                return res 
            
            line_obj = self.pool.get('df.payroll.sc408.line')
            
            for snc in self.browse(cr, uid, ids, context=context):
                total = 0.00
                if snc.is_detailed_entry:
                    line_ids = line_obj.search(cr, uid, [('snc_id','=',snc.id),
                                          ('month','=',month),
                                          ], context=context)
                    total = 0.00
                    for line in line_obj.browse(cr, uid, line_ids, context=context):
                        total += line.value
                else:
                    total = snc.total / 12 # Total from user / 12 months
                res[snc.id] = total
        
        return res
    
    _columns = {
                'name': fields.function(_get_sc408_name, type='char', string='Name '),
                'year': fields.integer('Year',required = True, help=''),
                'employee_id': fields.many2one('hr.employee','Employee', required = True),
                'employee_name': fields.related('employee_id', 'name', type='char', relation='hr.employee', string='Name',store=True),
                'employee_last_name1': fields.related('employee_id', 'last_name1', type='char', relation='hr.employee', string='First last name',store=True),
                'employee_last_name2': fields.related('employee_id', 'last_name2', type='char', relation='hr.employee', string='Second last name',store=True),
                
                'is_detailed_entry': fields.boolean('Detailed entry'),
                                
                'total': fields.float('Amount', digits=(6,2), help=""),
                'average_month': fields.function(_get_total_month, type='float', string='Average month', digits=(6,2)),
                'total_from_lines': fields.function(_get_total_employee_lines_sc408, type='float', string='Total from lines',help='Total from lines'),
                'total_accrued': fields.function(_get_total_employee_sc408, type='float', string='Total accrued',help='Total accrued'),
                
                'month_1': fields.function(_get_total_month, type='float', string='January', digits=(6,2)),
                'month_2': fields.function(_get_total_month, type='float', string='February', digits=(6,2)),
                'month_3': fields.function(_get_total_month, type='float', string='March', digits=(6,2)),
                'month_4': fields.function(_get_total_month, type='float', string='April', digits=(6,2)),
                'month_5': fields.function(_get_total_month, type='float', string='May', digits=(6,2)),
                'month_6': fields.function(_get_total_month, type='float', string='June', digits=(6,2)),
                'month_7': fields.function(_get_total_month, type='float', string='July', digits=(6,2)),
                'month_8': fields.function(_get_total_month, type='float', string='August', digits=(6,2)),
                'month_9': fields.function(_get_total_month, type='float', string='September', digits=(6,2)),
                'month_10': fields.function(_get_total_month, type='float', string='October', digits=(6,2)),
                'month_11': fields.function(_get_total_month, type='float', string='November', digits=(6,2)),
                'month_12': fields.function(_get_total_month, type='float', string='December', digits=(6,2)),
                
                'sc408_line_ids': fields.one2many('df.payroll.sc408.line', 'snc_id', 'SC 4-08 lines'),
               }
    
    _defaults = {
        'is_detailed_entry': True,
        'year': lambda *a: int(time.strftime('%Y')),
    }
    
    def onchange_is_detailed_entry(self, cr, uid, ids, is_detailed_entry, total, total_from_lines,context=None):
        
        result = {'value':{'total_accrued':0.0,'average_month':0.00}}
        
        if is_detailed_entry and total and total_from_lines:
            total_accrued = self._get_total_accrued(is_detailed_entry, total, total_from_lines)
            result['value']['total_accrued'] = total_accrued 
            result['value']['average_month'] = total_accrued / 12
        
        return result
    
    def onchange_total(self, cr, uid, ids, total, context=None):
        
        result = {'value':{'average_month':0.00}}
        
        if total: 
            result['value']['average_month'] = total / 12
        
        return result
    
    def extract_year_month(self, str_date):
        year = time.strftime('%Y')
        month = time.strftime('%m')
        if str_date:
            date_splitted = str_date.split('-') # We suppose the date is in '%Y-%m-%d' format
            year = date_splitted[0]
            month = str(int(date_splitted[1]))
        return year, month
    
    def update_employee_sc408_month(self,cr, uid, run_id, date_end, payslip_ids=[], context=None):
        
        if not (payslip_ids and date_end):
            return False
        
        year, month = self.extract_year_month(date_end)
        
        where = ''
        if payslip_ids.__len__() > 1:
            where = ('%s'%payslip_ids)[1:-1]
        else:
            where = '%s'%payslip_ids[0]
                    
        cr.execute('''SELECT distinct(ps.employee_id) FROM hr_payslip ps WHERE ps.id in (%s)'''%(where))
        resFetch = cr.dictfetchall()
        if not resFetch:
            return False
        
        employee_snc = {}
        for res in resFetch:
            employee_id = res['employee_id']
            employee_sc408_id = self.search(cr, uid, [('year','=',year),
                                                           ('employee_id','=',employee_id),
                                                ], context=context)
            if employee_sc408_id:
                employee_sc408_id = employee_sc408_id[0]
            else:
                employee_sc408_id = self.create(cr, uid, {'year':year, 
                                                           'employee_id':employee_id,
                                              },context=context)
            
            employee_snc[employee_id] = employee_sc408_id
        
        cr.execute('''SELECT ps.employee_id, con.id AS concept_id, sum(psl.total) AS total
                  FROM hr_payslip_line psl INNER JOIN hr_payslip  ps ON psl.slip_id = ps.id
                      INNER JOIN hr_salary_rule sr ON psl.salary_rule_id = sr.id
                      INNER JOIN sc408_concept_salary_rule_rel sr_con ON sr.id = sr_con.salay_rule_id
                      INNER JOIN df_payroll_sc408_concept con ON sr_con.sc408_concept_id = con.id
                  WHERE ps.id in (%s)                      
                  GROUP BY  ps.employee_id, con.id 
                  ORDER BY ps.employee_id'''%(where))
        resFetch = cr.dictfetchall()
        if not resFetch:
            return False
        
        sc408_concept_obj = self.pool.get('df.payroll.sc408.line')
        
        for res in resFetch:
            #if res['total'] > 0.00:
                sc408_concept_obj.create(cr,uid,{'snc_id': employee_snc[res['employee_id']],
                                             'snc_concept_id': res['concept_id'],
                                             'month' : month,
                                             'run_id': run_id,
                                             'value': res['total'],
                                             'is_generated_by_payroll':True,
                                    },context=context)
        return True

    def get_salary_between_dates(self,cr, uid, date_start, date_end, employee_id, context=None):
        '''
            Return salary and number of months. 
        '''
        
        year_start, month_start = self.extract_year_month(date_start)
        year_end, month_end = self.extract_year_month(date_end)
        
        employee_sc408_id_start = self.search(cr, uid, [('year','=',year_start),
                                                   ('employee_id','=',employee_id),
                                            ], context=context)
        employee_sc408_id_end = self.search(cr, uid, [('year','=',year_end),
                                                   ('employee_id','=',employee_id),
                                            ], context=context)
        if not employee_sc408_id_end:
            return 0, 0
        
        if not (employee_sc408_id_start):
            employee_sc408_id_start = employee_sc408_id_end
            year_start = year_end
            month_start = month_end
        
        fields = ['month_1','month_2','month_3','month_4','month_5','month_6',
                  'month_7','month_8','month_9','month_10','month_11','month_12']
        
        sc408_start = self.read(cr, uid, employee_sc408_id_start[0], fields, context=context)
        amount = 0.00
        n_months = 0
        if employee_sc408_id_end != employee_sc408_id_start:
            sc408_end = self.read(cr, uid, employee_sc408_id_end[0], fields, context=context)
            
            i = int(month_start)
            m_start = i
            n = 12
            while i <= n:
                amount += sc408_start['month_%s'%i] 
                i += 1
            
            n_months = n - m_start + 1
                
            i = 1
            m_start = i
            n = int(month_end)
            while i <= n:
                amount += sc408_end['month_%s'%i] 
                i += 1
            
            n_months += n - m_start + 1
        else:
            i = int(month_start)
            m_start = i
            n = int(month_end)
            while i <= n:
                amount += sc408_start['month_%s'%i]
                i += 1
            
            n_months = n - m_start + 1
            
        return amount , n_months

df_payroll_sc408()

class df_payroll_sc408_line(osv.osv):
    '''
    
    '''
    _name = 'df.payroll.sc408.line'
    _order = 'snc_id, month'
    
    def _get_month_total_accrued(self, cr, uid, ids, field_name=None, args=None, context=None):
        
        res = {}.fromkeys(ids,0.00)
        
        for line_month in  self.browse(cr, uid, ids, context=context):
            other_amounts = 0.00
            list_ids = self.search(cr, uid,[('snc_id','=',line_month.snc_id.id),
                                            ('month','<=',line_month.month),
                                            ('id','<=',line_month.id),
                                            ] , context=context)
            
            for tmp in self.browse(cr, uid, list_ids, context=context):
                if tmp.value:
                    other_amounts += tmp.value 
            
            res[line_month.id] =  other_amounts
        
        return res
    
    _columns = {
                'snc_id': fields.many2one('df.payroll.sc408','SC 4-08', ondelete='cascade'),
                'month' : fields.selection(MONTH_SELECTION, 'Month', required= True),
                'snc_concept_id': fields.many2one('df.payroll.sc408.concept','Concept', required= True, ondelete='cascade'),
                'run_id' : fields.many2one('hr.payslip.run','Payslip run'),
                
                'value': fields.float('Value', digits=(6,2)),
                'total_accrued': fields.function(_get_month_total_accrued, type='float', string='Total accrued',help='Total accrued'),
                
                'is_generated_by_payroll': fields.boolean('Is generated by payroll',help='This field is used for invalidate the edition of this SC 4-08 line.'),
    }
    
    _defaults = {
        'value': 0.00,
        'is_generated_by_payroll': False,
    }
    
    '''
    def on_change_value(self, cr, uid, ids, value, snc_id, month, context=None):
        
        result = {'value':{'total_accrued':0.00}}
        
        if value and value != 0.00:
            total_accrued = value
            if snc_id:
                filtro = [('snc_id','=',snc_id),'month','<=',month]
                                
                if ids:
                    filtro.append(('id','<=',ids[0]))
                
                line_month_obj = self.pool.get('df.payroll.sc408.line')
                lines_month_ids = line_month_obj.search(cr, uid, filtro, context=context)
                for tmp in self.browse(cr, uid, lines_month_ids, context=context):
                    if tmp.value:
                        total_accrued += tmp.value
            
            result['value']['total_accrued'] = total_accrued
        
        return result
    '''
df_payroll_sc408_line()

class df_payroll_sc408_concept(osv.osv):
    '''
    
    '''
    _name = 'df.payroll.sc408.concept'
    _order = 'name'
    
    def _get_rules_names(self, cr, uid, ids, name, args, context=None):
        
        result = {}
        
        for concept in self.browse(cr, uid, ids, context=context):
            
            lista = [rule.name for rule in concept.rel_rule_ids if not rule.name.isspace()] or []
            result[concept.id] = ",".join(lista)
                            
        return result
    
    _columns = {
                'name': fields.char('Concept name',size=20),
                'rel_rule_ids': fields.many2many('hr.salary.rule', 'sc408_concept_salary_rule_rel', 'sc408_concept_id', 'salay_rule_id', 'Salary rules'),
                
                'rule_ids_names': fields.function(_get_rules_names, type='char', string='Salary rules'),
    }
    
    def get_concepts(self, cr, uid, context=None):
        concept_ids = self.search(cr, uid, [], context=context)
        rule_ids = []
        rule_concept = {}
        for concept in self.browse(cr, uid, concept_ids, context=context):
            for rel_rule in concept.rel_rule_ids:
                rule_id = rel_rule.id #rel_rule.inherit_rule_id
                rule_ids.append(rule_id)
                rule_concept[rule_id] = concept.id
                
        return concept_ids, rule_ids, rule_concept
    
df_payroll_sc408_concept()
