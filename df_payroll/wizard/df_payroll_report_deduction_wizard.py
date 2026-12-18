# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _

from report import report_sxw

REPORT_TITLE = _('List of applied and not applied deductions')

class df_payroll_report_deduction(report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context):
        super(df_payroll_report_deduction, self).__init__(cr, uid, name, context)
        
        if context is None:
            context = {}
        
        self.localcontext.update({
            'report_title': 'Listado de retenciones aplicadas y no aplicadas',
        })
        
        payslip_run_id = context.get('payslip_run_id',False)
        if payslip_run_id:
            self.cr.execute("SELECT date_start, date_end FROM hr_payslip_run run WHERE run.id=%s"%(payslip_run_id))
            
            run_dict = self.cr.dictfetchone()
            pp_desde = run_dict['date_start']
            pp_hasta = run_dict['date_end']  
            
            self.localcontext.update({
                'pp_desde': pp_desde,
                'pp_hasta': pp_hasta,
            })
            
            deduction_type_id = context.get('deduction_type_id',False)
            
            if deduction_type_id:
                deduction_type_name = context.get('deduction_type_name',False)
                self.localcontext.update({'deduction_type_id': deduction_type_id,
                                          'deduction_type_name': deduction_type_name})
                self._update_deduction_details(deduction_type_id, payslip_run_id)
            
    def _update_deduction_details(self,deduction_type_id, payslip_run_id):
        
        if not deduction_type_id:
            return False
        
        str_query = """SELECT line.employee_code as code, emp.identification_id as ci, emp.full_name as name, line.amount, ded.amount_cash, 
                line.department_id, line.department_name, slip.payslip_run_id, slip.id
            FROM hr_payslip_line line
                INNER JOIN hr_payslip slip ON line.slip_id = slip.id 
                INNER JOIN hr_payslip_run run ON slip.payslip_run_id = run.id
                INNER JOIN hr_employee emp ON slip.employee_id = emp.id
                INNER JOIN hr_payroll_deduction_type ded_type ON ded_type.rule_id = line.salary_rule_id
                LEFT JOIN hr_payroll_deductions ded ON ded.employee_id = emp.id AND ded.deduction_type_id = ded_type.id
            WHERE 
                emp.id in (SELECT ded2.employee_id FROM hr_payroll_deductions ded2 INNER JOIN hr_payroll_deduction_type ded_type2 
                            ON ded2.deduction_type_id = ded_type2.id WHERE ded2.deduction_type_id = ded_type.id)
                AND slip.payslip_run_id = %s AND ded_type.id = %s
            ORDER BY slip.id"""%(payslip_run_id, deduction_type_id)
        print  str_query
        self.cr.execute(str_query)
            
        res_lines = {'applied':{}, 'not_applied':{}}
        applied_departments = {}
        not_applied_departments = {}
        
        res_lines_deductions = self.cr.dictfetchall()
        for line in res_lines_deductions:
            department_id = line['department_id']
            
            if line['amount'] == 0.00:
                not_applied_departments[department_id] = {'department_id':line['department_id'] , 'department_name':line['department_name']}
                detail_list = res_lines['not_applied'][department_id] if department_id in res_lines['not_applied'] else [] 
                detail_list.append(line)
                res_lines['not_applied'][department_id] = detail_list 
            else:
                applied_departments [department_id] = {'department_id':line['department_id'] , 'department_name':line['department_name']}
                detail_list = res_lines['applied'][department_id] if department_id in res_lines['applied'] else [] 
                detail_list.append(line)
                res_lines['applied'][department_id] = detail_list
        
        applied_departments = applied_departments.values()
        applied_departments_lines = res_lines['applied']
        not_applied_departments = not_applied_departments.values()
        not_applied_departments_lines = res_lines['not_applied']
        
        self.localcontext.update({
            'applied_departments': applied_departments,
            'applied_departments_lines': applied_departments_lines,
            'not_applied_departments': not_applied_departments,
            'not_applied_departments_lines': not_applied_departments_lines,
        })
    
class df_payroll_report_deduction_wizard(osv.osv_memory):
        
    _name = 'df.payroll.report.deduction.wizard'
    _columns = {
        'payslip_run_id': fields.many2one('hr.payslip.run','Payslip run',required=True),
        'deduction_id': fields.many2one('hr.payroll.deduction.type','Deduction type',required=True),
    }
    
    def get_default_payslip_run(self, cr, uid, context=None):
        deduction_type_ids = self.pool.get('hr.payslip.run').search(cr,uid,[('state','in',['close'])],context=context)
        res_run_id = None
        for run_id in deduction_type_ids:
            res_run_id = run_id
        return res_run_id
    
    def get_default_deduction_type(self, cr, uid, context=None):
        deduction_type_ids = self.pool.get('hr.payroll.deduction.type').search(cr,uid,[],context=context)
        return deduction_type_ids[0] if deduction_type_ids else None
     
    _defaults = {
        'payslip_run_id': get_default_payslip_run,
        'deduction_id':get_default_deduction_type,
    }

    def print_report_ded(self, cr, uid, ids, context=None):
        
        if context is None or not ids:
            context = {}
            
        wzd_report = self.browse(cr, uid, ids[0], context=context)
        
#        cr.execute("""SELECT rsr.order, sr.id, rsr.leaded, rc.width, 
#                              rc.height, rc.left_margin, rc.right_margin, 
#                              rc.top_margin, rc.bottom_margin, rc.orientation, rc.name, 
#                              rc.payroll_id, p.name as payroll_name
#                        FROM 
#                              hr_payroll_report_config rc, 
#                              hr_payroll_report_config_salary_rule rsr, 
#                              hr_salary_rule sr,
#                              hr_payroll p
#                        WHERE 
#                              rc.id = rsr.report_id AND sr.id = rsr.rule_id
#                              AND rc.payroll_id = p.id
#                              AND rc.service_name='report_base'""")
#        res_query = cr.dictfetchone()
#        if not res_query:
#            return {                    
#                'type': 'ir.actions.act_window',
#                'name': _('Report definition error!'),
#                'view_mode': 'form',
#                'res_model' : 'df.payroll.report.definition.error.message',
#                'view_type' : 'form',
#                'target' : 'new',
#                'width':'30'
#                }
#            
#        ################### 
#        cr.execute("SELECT id,date_start,date_end from hr_payslip_run pr where pr.state='close' AND pr.payroll_id = %s order by id desc limit 1"%(res_query['payroll_id']))
#        
#        if not cr.dictfetchone():
#            raise osv.except_osv(_('Error.'), _("There is no closed payslip run for '%s' payroll!")%(res_query['payroll_name']))
          
        res = self.read(cr, uid, ids, [], context=context)
        res = res and res[0] or {}
        data = {}
        data['form'] = res
        
        report_name = 'report.%s'%(REPORT_TITLE)
        name = REPORT_TITLE
        
        if not report_sxw.report_sxw._services.has_key(report_name):
            report_sxw.report_sxw(report_name, 'hr.payslip.line', 'addons/df_payroll/report/df_payroll_report_deductions.rml', 
                                  parser=df_payroll_report_deduction, header="internal")                 
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': name,
            'datas': data,
            'context': {'deduction_type_id': wzd_report.deduction_id.id, 
                        'deduction_type_name': wzd_report.deduction_id.name,  
                        'payslip_run_id':wzd_report.payslip_run_id.id
                        },
        }
        
df_payroll_report_deduction_wizard()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
