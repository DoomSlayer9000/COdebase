# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import time
from tools.translate import _
import df_hr_contract
from datetime import datetime, timedelta

class df_hr_payroll_movement(osv.osv):
    """ Payroll movements of the employee contract """
    _name = "df.hr.payroll.movement"
    _description = "Payroll Movement"
    _rec_name = 'type_id'
    _order = 'contract_id, date desc'

    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        res = []
        for record in self.browse(cr, uid, ids,context=context):
            res.append((record['id'], record.type_id.name + _(' of ') + record.employee_id.name))
        return res

    _columns = {
         'contract_id': fields.many2one('hr.contract','Contract',required=True,ondelete='cascade'),
         'employee_id': fields.many2one('hr.employee','Employee',required=True,ondelete='cascade'),
         'code': fields.related('employee_id','code',type='char',string="Code",store=False),
         'identification_id': fields.related('employee_id','identification_id',type='char',string="DNI",store=False),
         'type_id': fields.many2one('df.hr.classifier.payroll.movement.type', 'Type'),
         'motive_id': fields.many2one('df.hr.classifier.payroll.movement.motive', 'Motive'),
         'date': fields.date('Date', required=True),
         'notes': fields.text(string='Notes'),
         #----------------------------------------
         'job_id':fields.char('Job', size = 256),
         'working_hours_id': fields.char('Employee Working Schedule',size = 256),
         'position_id':fields.char('Position',size = 256),
         'department_id':fields.char('Department', size = 256),
         'dep_id': fields.many2one('hr.department', 'Department'),
         'salary_scale': fields.float('Scale Salary',digits=(6,2)),
         'basic_salary': fields.float('Basic Salary',digits=(6,2),help="Sum of the scale salary plus the additional pays included in basic."),
         'total_salary': fields.float('Total Salary',digits=(6,2),help="Sum of the scale salary plus all the additional pays."),
         'salarial_group_id': fields.char('Salary Group',size = 128),
         'method_pay': fields.selection(df_hr_contract.METHOD_PAY, 'Method Pay', select=True),
         'schedule_pay': fields.selection(df_hr_contract.SCHEDULE_PAY, 'Scheduled Pay', select=True),
         'occupational_cat_id': fields.char('Occupational Category',size = 128),
         'contract_type':fields.char('Contract Type', size = 256),
         'other_payment_ids': fields.many2many("df.hr.payroll.movement.other.payment","df_hr_payroll_movement_other_pay","movement_id","other_pay_id", string='Other Payments'),

         'work_time_daily':fields.float('Worked Hours Daily'),
         'work_time_month':fields.float('Worked Hours Monthly(Average)'),
         'work_day_month':fields.integer('Worked Days Monthly(Average)'),
    }

    _defaults = {
                 'date': lambda *a: time.strftime("%Y-%m-%d")
                }

    def _check_date(self, cr, uid, ids, context=None):
        """ Checks that the movement date must be greater or equal than to the
        contract date start.
        """
        for mov in self.browse(cr, uid, ids):
            if datetime.strptime(mov.date, "%Y-%m-%d").date() < datetime.strptime(mov.contract_id.date_start, "%Y-%m-%d").date():
                    return False
        return True

    def _check_date1(self, cr, uid, ids, context=None):
        """ Checks that the movement date must be lower or equal than today's date """
        for mov in self.browse(cr, uid, ids):
            if datetime.strptime(mov.date, "%Y-%m-%d").date() > datetime.today().date():
                    return False
        return True

    def _check_date2(self, cr, uid, ids, context=None):
        """ Checks that the movement date must be greater than the date of
        the last movement for this contract.
        """
        for mov in self.browse(cr, uid, ids):
            #Searching the last movement
            cr.execute("select m.date from df_hr_payroll_movement m where m.id != %s and m.employee_id = %s and m.contract_id = %s order by id desc",(str(mov.id),str(mov.employee_id.id),str(mov.contract_id.id),))
            last_mov = cr.fetchone()
            #if last_mov and self._check_type_per_same_date(cr, uid, ids, context=None) and datetime.strptime(self.browse(cr, uid, last_mov[1]).date, "%Y-%m-%d").date() > datetime.strptime(mov.date, "%Y-%m-%d").date():
            if last_mov and datetime.strptime(last_mov[0], "%Y-%m-%d").date() > datetime.strptime(mov.date, "%Y-%m-%d").date():
                return False
        return True

    _constraints = [
                     (_check_date, 'The date of the movement must be greater than or equal to the date start of the contract.', []),
                     (_check_date1, "The date of the movement must be lower than or equal to today's date.", []),
                     (_check_date2, 'The date of the movement must be greater that to the date of the last movement for this contract.', []),
                   ]

    def print_annexe(self, cr, uid, ids, context=None):
        """ This function prints a report with the payroll movement as an annex """
        return {
                'type': 'ir.actions.report.xml',
                'report_name': 'contract_annexes',
                'datas': {
                    'model':'df.hr.payroll.movement',
                    'id': ids and ids[0] or False,
                    'ids': ids and ids or []
                }
            }

df_hr_payroll_movement()


class df_hr_payroll_movement_other_payment(osv.osv):
    """ Other payments for a payroll movement """
    _name = "df.hr.payroll.movement.other.payment"
    _description = "Other Payment"
    _rec_name = "concept_id"

    _columns = {
         'concept_id':fields.many2one("df.hr.classifier.pay.concept","Pay Concept"),
         'amount': fields.float('Amount', digits=(6,2)),
    }

df_hr_payroll_movement_other_payment()

