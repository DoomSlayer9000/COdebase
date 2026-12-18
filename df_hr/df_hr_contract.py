#-*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import time
from tools.translate import _
from datetime import datetime, timedelta
from df_hr_base import df_hr_job
import df_hr_job_schedule
from df_hr_base.df_hr_utils import _check_unique

class df_hr_classifier_pay_concept(osv.osv):
    """ Classifier of pay concepts """
    _name = "df.hr.classifier.pay.concept"
    _description = "Pay Concepts"

    _columns = {
        'code': fields.char('Code', size=3),
        'name':fields.char("Name", size=64),
    }

    _order = 'name'

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
        to the domain's application
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove concepts that belong to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code',], context=context)
        for record in reads:
            code = record['code']
            if code and code in '123456789':
               raise osv.except_osv(_('Error'), _("You can not delete this concept because it belongs to the domain's application!"))
        return super(df_hr_classifier_pay_concept, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, vals,context=None):
        """ Override function write to deny modifying concepts that belong
        to the domain's application
        :see: For params see function ``write`` in orm.py
        :raise ValidateError: if user try to modify concepts that belong to the domain's application
        """
        if 'code' not in vals:
            reads = self.read(cr, uid, ids, ['code',], context=context)
            for record in reads:
                code = record['code']
                if code in '123456789':
                    raise osv.except_osv(_('Error'), _("You can not modify this concept because it belongs to the domain's application!"))
        return super(df_hr_classifier_pay_concept, self).write(cr, uid, ids, vals,context=context)

    _constraints = [
        (_check_unique, 'The name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unico', 'unique(name)', 'The name must be unique!'),
    ]

df_hr_classifier_pay_concept()


class df_hr_contract_other_payment(osv.osv):
    """ Class that manages other payments """
    _name = "df.hr.contract.other.payment"
    _description = "Other Payment"
    _rec_name = "concept_id"

    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        reads = self.read(cr, uid, ids, ['concept_id'], context=context)
        res = []
        for record in reads:
            concept_id = record['concept_id']
            name= ''
            if concept_id:
                name = concept_id[1]
            res.append((record['id'], name))
        return res

    #def _get_selected_concept_ids(self, cr, uid, ids=None, field_name=None, args=None, context=None):
        #""" Returns already selected pay concepts
        #:return: Dictionary of values id=>string containing a list of selected concepts
        #"""
        #res = {}.fromkeys(ids,'[]')
        #concept_ids = self.search(cr, uid, [],context = context)
        #concepts = []
        #for obj in self.browse(cr,uid,concept_ids, context=context):
            #concepts.append(obj.concept_id.id)
        #for obj in self.browse(cr,uid,ids, context=context):
            #res[obj.id] = str(concepts)
        #return res

    _columns = {
        'code': fields.char('Code', size=3, invisible=True,),
        'concept_id':fields.many2one("df.hr.classifier.pay.concept","Pay Concept", required=True, ondelete="restrict"),
        'amount':fields.float('Amount', required=True, digits=(6,2)),
        'include_basic':fields.boolean('Include in Basic Salary'),
        #'selected_concept_ids': fields.function(_get_selected_concept_ids, type='char', method=True),
    }

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
        to the domain's application
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove concepts that belong to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code',], context=context)
        for record in reads:
            code = record['code']
            if code and code in '12':
                raise osv.except_osv(_('Error'), _("You can not delete this pay because it belongs to the domain's application!"))
            cr.execute("select * from df_hr_contract_other_payment_relation o where o.other_payment_id=%s" % (record['id'],))
            if cr.fetchall():
                raise osv.except_osv("Error!", _("You can not delete this pay because it's being used."))
        return super(df_hr_contract_other_payment, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, vals,context=None):
        """ Override function write to deny modifying concepts that belong
        to the domain's application
        :see: For params see function ``write`` in orm.py
        :raise ValidateError: if user try to modify concepts that belong to the domain's application
        """
        if 'code' not in vals:
            reads = self.read(cr, uid, ids, ['code',], context=context)
            for record in reads:
                code = record['code']
                if code and code in '12' and not ('include_basic' in vals and len(vals.keys()) == 1):
                    raise osv.except_osv(_('Error'), _("You can not modify this pay because it belongs to the domain's application!"))
        cr.execute("select * from df_hr_contract_other_payment_relation o where o.other_payment_id=%s" % (ids[0],))
        if cr.fetchall():
            raise osv.except_osv("Error!", _("You can not modify this pay because it's being used."))
        return super(df_hr_contract_other_payment, self).write(cr, uid, ids, vals,context=context)

    def _check_amount(self, cr, uid, ids,context= None):
        """ Checks that amount field must be greater than 0 """
        reads = self.read(cr, uid, ids, ['amount'], None)
        for record in reads:
            if record['amount'] <= 0:
                return False
        return True

    #def _check_unique_concept(self, cr, uid, ids,context= None):
        #""" Checks that the pay concept must be unique """
        #for id in ids:
            #concept_id = self.read(cr,uid,id,['concept_id'])['concept_id'][0]
            #if self.search(cr,uid,[('id','!=',id),('concept_id','=',concept_id)],context):
                #return False
        #return True

    _constraints = [
                     (_check_amount, 'Amount field value is incorrect. The value must be greater than 0.', []),
                     #(_check_unique_concept, 'There is another pay with the same concept. The pay concept must be unique!', []),
                   ]

    #def _get_default_selected_concept_ids(self, cr, uid, context=None):
        #""" Returns a string containing already selected conecpts """
        #concept_ids = self.search(cr, uid, [],context = context)
        #concepts = []
        #for obj in self.browse(cr,uid,concept_ids, context=context):
            #concepts.append(obj.concept_id.id)
        #return str(concepts)

    _defaults = {
                 #'selected_concept_ids': _get_default_selected_concept_ids,
                 'include_basic':True,
                }

df_hr_contract_other_payment()

class hr_contract_type(osv.osv):
    """ Inherits by extension from original class of contract types for including new fields """
    _inherit = 'hr.contract.type'

    _columns = {
        'name': fields.char('Name', size=50, required=True),
        'code': fields.char('Code', size=32,),
    }

    _constraints = [
        (_check_unique, 'The contract type must be unique !', ['name'])
    ]

    _sql_constraints = [
        ('hr_contract_type_name_uniq', 'unique (name)', 'The contract type must be unique !')
    ]

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
        to the domain's application
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove concepts that belong to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code', ], context=context)
        for record in reads:
            code = record['code']
            if code and code in '12345':
                raise osv.except_osv('Error', _("You can not delete this type of contract because belongs to the domain application!"))
        return super(hr_contract_type, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        """ Override function write to deny modifying concepts that belong
        to the domain's application
        :see: For params see function ``write`` in orm.py
        :raise ValidateError: if user try to modify concepts that belong to the domain's application
        """
        if 'code' not in vals and ('name' in vals or 'type' in vals):
            reads = self.read(cr, uid, ids, ['code', ], context=context)
            for record in reads:
                code = record['code']
                if code and code in '12345':
                    raise osv.except_osv('Error', _("You can not edit this type of contract because belongs to the domain application!"))
        return super(hr_contract_type, self).write(cr, uid, ids, vals, context=context)

hr_contract_type()

SCHEDULE_PAY = [
                ('daily', _('Daily')),
                ('weekly', _('Weekly')),
                ('biweekly', _('Bi-weekly')),
                ('monthly', _('Monthly')),
               ]

METHOD_PAY = [
                ('salaried', _('Salaried')),
                ('hours_tax', _('Hours Tax')),
             ]

class res_company(osv.osv):
    """ Inherits by extension from original class of companies for including new fields """
    _inherit = "res.company"

    def _members_list(self, cr, uid, ids, field=None, arg=None, context=None):
        """ Returns a list of employees for every company whose id is in ids param.
        :return: Dictionary of values id=>list of employees IDs
        """
        res = {}
        for id in ids:
            cr.execute("select e.id from hr_employee e, resource_resource r where \
                        e.resource_id = r.id and e.active = True and e.status not in ('not_hired','in_hiring') \
                        and r.company_id = %s",(id,))
            emp_ids = map(lambda x: x[0], cr.fetchall())
            res[id] = emp_ids
        return res

    _columns = {
        'work_day_amount':fields.integer('Worked Days Amount(Average)'),
        'work_time_daily':fields.float('Worked Hours Daily'),
        'work_time_month':fields.float('Worked Hours Monthly(Average)'),
        'schedule_pay': fields.selection(SCHEDULE_PAY, 'Scheduled Pay', select=True),
        'members_id': fields.function(_members_list, string='Employees', type='many2many', relation='hr.employee'),
    }

    _defaults = {
              'work_day_amount':24,
              'work_time_daily':8.0,
              'work_time_month':190.6,
              'schedule_pay':'monthly',
    }

    def onchange_schedule_pay(self, cr, uid, ids,schedule_pay,work_time_month,work_day_amount,work_time_daily, context=None):
        """ Updates some fields in the view when user changes the schedule pay """
        work_time = 0.0
        work_day = 0
        if schedule_pay == 'monthly':
            work_time = 190.6
            work_day = 24
        elif schedule_pay == 'biweekly':
            work_time = 95.3
            work_day = 12
        elif schedule_pay == 'weekly':
            work_time = 47.6
            work_day = 6
        else:
            work_time = work_time_daily
            work_day = 1
        return {'value':{'work_time_month':work_time,'work_day_amount':work_day}}

    def write(self, cr, uid, ids,vals, context=None):
        """ Override function write to deny modifying schedules pay with approved contracts
        :see: For params see function ``write`` in orm.py
        :raise ValidateError: if user try to modify schedules pay that contains approved contracts
        """
        values = {}
        if 'schedule_pay' in vals:
            if self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('schedule_pay','!=',vals['schedule_pay'])],context = context):
                raise osv.except_osv('Error', _("You can not change the schedule of pay because there are approved contracts with the previous value. If you want to change the schedule of pay you have to cancel those contracts."))
        return super(res_company,self).write(cr,uid,ids,vals,context = context)

    def _check_work_time_month(self, cr, uid, ids, context=None):
        """ Checks the concordancy between the work time and the schedule pay """
        reads = self.read(cr, uid, ids, ['work_time_month','schedule_pay'], None)
        for record in reads:
          if record['schedule_pay'] == 'monthly' and (record['work_time_month'] > 240.0 or record['work_time_month'] < 190.6):
              return False
          if record['schedule_pay'] == 'biweekly' and (record['work_time_month'] > 120.0 or record['work_time_month'] < 95.3):
              return False
          if record['schedule_pay'] == 'weekly' and (record['work_time_month'] > 56.0 or record['work_time_month'] < 47.6):
              return False
          if record['schedule_pay'] == 'daily' and (record['work_time_month'] > 8.0 or record['work_time_month'] <= 0):
              return False
        return True

    def _check_work_day_amount(self, cr, uid, ids, context=None):
        """ Checks the concordancy between the day amount and the schedule pay """
        reads = self.read(cr, uid, ids, ['work_day_amount','schedule_pay'], None)
        for record in reads:
          if record['schedule_pay'] == 'monthly' and (record['work_day_amount'] > 31 or record['work_day_amount'] < 24):
              return False
          if record['schedule_pay'] == 'biweekly' and (record['work_day_amount'] > 15 or record['work_day_amount'] < 12):
              return False
          if record['schedule_pay'] == 'weekly' and (record['work_day_amount'] > 7 or record['work_day_amount'] < 5):
              return False
          if record['schedule_pay'] == 'daily' and (record['work_day_amount'] > 1 or record['work_day_amount'] <= 0):
              return False
        return True

    def _check_work_time_daily(self, cr, uid, ids, context=None):
        """ Checks for a valid value to work time daily """
        reads = self.read(cr, uid, ids, ['work_time_daily'], None)
        for record in reads:
          if record['work_time_daily'] > 24.0 or record['work_time_daily'] <= 0:
              return False
        return True

    _constraints = [
                      (_check_work_time_month, 'Value incorrect for the field: Work Time Month', []),
                      (_check_work_day_amount, 'Value incorrect for the field: Work Day Amount', []),
                      (_check_work_time_daily, 'Value incorrect for the field: Work Time Daily', []),
                   ]
res_company()


class hr_contract(osv.osv):
    """ Employee's contracts """

    _inherit = 'hr.contract'

    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        res = []
        for record in self.browse(cr, uid, ids,context=context):
            type = ''
            if record.type_id.code and record.type_id.code == '1':
                type = 'Permanent contract'
                if 'lang' in context and context['lang'].startswith('es_'):
                    type = 'Contrato Indeterminado'
            elif record.type_id.code and record.type_id.code != '1':
                type = 'Contract ' + record.type_id.name
                if 'lang' in context and context['lang'].startswith('es_'):
                    type = 'Contrato ' + record.type_id.name
            res.append((record['id'], type))
        return res

    def _get_contract_changed(self, cr, uid, ids, context=None):
        """ Returns a list of contract IDs whose job ID is in ids param """
        return self.pool.get('hr.contract').search(cr, uid, [('job_id', 'in', ids)],context = context)

    def _get_job_info(self, cr, uid, ids, field_name = None, args = None, context=None):
        """ Obtains all information related to the job.
        :return: dict of values
        """
        res = {}
        for contract in self.browse(cr, uid, ids, context=context):
            res[contract.id] = {}
            wage = 0.0
            if contract.job_id and contract.job_id.position_id:
                wage = contract.job_id.position_id.salarial_group_id.salary
            other_pays = 0.0
            basic_salary = 0.0
            if contract.other_payment_ids:
                for pay in contract.other_payment_ids:
                    if pay.include_basic:
                         basic_salary += pay.amount
                    other_pays += pay.amount
            res[contract.id]['contract_code'] = contract.type_id.code  if contract.type_id else None
            res[contract.id]['position_id'] = contract.job_id.position_id.id  if contract.job_id.position_id else None
            res[contract.id]['department_id'] = contract.job_id.department_id.id  if contract.job_id.department_id else None
            res[contract.id]['wage'] = wage
            res[contract.id]['basic_salary'] = wage + basic_salary
            res[contract.id]['total_salary'] = wage + other_pays
            res[contract.id]['general_job_function_ids'] = [funtion.id for funtion in contract.job_id.position_id.general_job_function_ids] if contract.job_id and contract.job_id.position_id and contract.job_id.position_id.general_job_function_ids else None
            res[contract.id]['specific_job_function_ids'] = str([funtion.id for funtion in contract.job_id.specific_job_function_ids]) if contract.job_id and contract.job_id.specific_job_function_ids else '[]'
            res[contract.id]['specific_contract_function_ids'] = [funtion.id for funtion in contract.job_id.specific_job_function_ids] if contract.job_id and contract.job_id.specific_job_function_ids else None
        return res

    def _get_employees_who_approved_contracts(self, cr, uid, ids=None, context=None):
        """ Returns those employees can approve contracts
        :return: list of employee IDs
        """
        if not context:
            context = {}
        context['all'] = True
        emp_ids = []
        users = self.pool.get('res.users').users_belong_to_group(cr, uid, 'df_hr.group_hr_approve_contract',context = context)
        emp_ids = self.pool.get('hr.employee').search(cr,uid,[('user_id','in',users)],context = context)
        #Searching for the contracts that Administrator Employee has approved
        cr.execute("SELECT count(c.id) as cantidad FROM public.hr_contract c,public.hr_employee e,public.res_users u,public.resource_resource r WHERE c.approved_by = e.id AND e.resource_id = r.id AND r.user_id = u.id AND c.state in ('draft','confirm','approved') AND u.id = 1")
        result = cr.fetchone()
        if result[0] == 0 and not emp_ids:
            cr.execute("select e.id from hr_employee e,resource_resource r where e.resource_id = r.id and (r.name ='Administrator' or r.user_id = 1)")
            result = cr.fetchone()
            return [result[0]] if result else []
        elif emp_ids:
            return emp_ids
        else:
            return []

    def _get_employees_ids(self, cr, uid, ids=None, field_name=None, args=None, context=None):
        """ Returns those employees can approve contracts
        :return: * dict of values if ids is defined containing id=>list of employee IDs
                 * or a string representing the list of employee IDs
        """
        list = self._get_employees_who_approved_contracts(cr, uid, context=context)
        value = str(list) if list else '[]'
        if ids:
            return dict((id, value) for id in ids)
        return value

    def _get_available_job_ids(self, cr, uid, ids=None, field_name=None, args=None, context=None):
        """ Returns available jobs
        :return: dict of values
        """
        res = {}.fromkeys(ids,'[]')
        training_jobs_ids = self.pool.get('hr.job').search(cr, uid, [('position_id.is_training', '=', True)],context = context)
        for obj in self.browse(cr,uid,ids, context=context):
            res[obj.id] = str(self.pool.get('hr.job').search(cr,uid,[('id','not in',training_jobs_ids),('state','=','vacancy')],context = context))
        return res

    def _get_job_changed(self, cr, uid, ids, context=None):
        """ Returns a list of contract IDs whose job_id is in ids param """
        return self.pool.get('hr.contract').search(cr, uid, [('job_id', 'in',ids)],context = context)

    def _get_position(self, cr, uid, ids, context=None):
        """ Returns a list of contract IDs filtered by position """
        job_ids = self.pool.get('hr.job').search(cr, uid, [('position_id', 'in', ids)],context = context)
        return self.pool.get('hr.contract').search(cr, uid, [('job_id', 'in', job_ids)],context = context)

    def _get_salarial_group_changed(self, cr, uid, ids, context=None):
        """ Returns a list of contract IDs filtered by salarial group """
        pos_ids = self.pool.get('df.hr.position').search(cr, uid, [('salarial_group_id', 'in', ids)],context = context)
        job_ids = self.pool.get('hr.job').search(cr, uid, [('position_id', 'in', pos_ids)],context = context)
        return self.pool.get('hr.contract').search(cr, uid, [('job_id', 'in', job_ids)],context = context)

    def _get_department(self, cr, uid, ids, context=None):
        """ Returns a list of contract IDs filtered by department """
        job_ids = self.pool.get('hr.job').search(cr, uid, [('department_id', 'in', ids)],context = context)
        return self.pool.get('hr.contract').search(cr, uid, [('job_id', 'in', job_ids)],context = context)

    def _get_other_pay_changed(self, cr, uid, ids, context=None):
        """ Returns a list of contract IDs whose other payment ID is in ids param """
        return self.pool.get('hr.contract').search(cr, uid,[('other_payment_ids.id','in',ids)])

    def _get_selected_concept_ids(self, cr, uid, ids=None, field_name=None, args=None, context=None):
        """ Returns already selected concepts
        :return: dict of values containing id=>list of selected concepts IDs
        """
        res = {}.fromkeys(ids,'[]')
        concepts = []
        for obj in self.browse(cr,uid,ids, context=context):
            for concept in obj.other_payment_ids:
                if concept.code and concept.code == '1': #MAESTRIA
                    concepts += self.pool.get('df.hr.contract.other.payment').search(cr,uid,[('code','=','2')]) # DOCTORADO
                elif concept.code and concept.code == '2': #DOCTORADO
                    concepts += self.pool.get('df.hr.contract.other.payment').search(cr,uid,[('code','=','1')]) # MAESTRIA
            res[obj.id] = str(concepts)
        return res

    _columns = {
        'name': fields.char('Contract Reference', size=64),
        'reference_contract': fields.boolean('Reference Contract', help="Determine if this contract is the reference contract for the employee."),
        'contract_code': fields.function(_get_job_info, string='Contract Type Code', type='char',
                                  store={
                                           'hr.contract': (lambda self, cr, uid, ids, c=None: ids, ['type_id', 'state', ], 10),
                                        }, multi="_job_info"),
        'position_id': fields.function(_get_job_info, string='Position', type='many2one', relation="df.hr.position",
                                  store={
                                           'hr.contract': (lambda self, cr, uid, ids, c=None: ids, ['job_id', 'state'], 10),
                                           'hr.job': (_get_position, ['position_id'], 10),
                                        }, multi="_job_info"),
        'department_id': fields.function(_get_job_info, string='Department', type='many2one', relation="hr.department",
                                  store={
                                           'hr.contract': (lambda self, cr, uid, ids, c=None: ids, ['job_id', 'state'], 10),
                                           'hr.job': (_get_department, ['department_id'], 10),
                                        }, multi="_job_info"),
        'wage': fields.function(_get_job_info, string='Scale Salary', type='float', multi="_job_info",
                                store={
                                      'hr.contract': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                      'hr.job': (_get_job_changed, ['position_id', ], 10),
                                      'df.hr.position': (_get_position, ['salarial_group_id',], 10),
                                      'df.hr.salarial.group': (_get_salarial_group_changed, ['salary'], 10),
                                     }),
        'basic_salary': fields.function(_get_job_info, string='Basic Salary', type='float',multi="_job_info",
                                store={
                                      'hr.contract': (lambda self, cr, uid, ids, c=None: ids, ['job_id','other_payment_ids'], 10),
                                      'hr.job': (_get_job_changed, ['position_id', ], 10),
                                      'df.hr.position': (_get_position, ['salarial_group_id',], 10),
                                      'df.hr.salarial.group': (_get_salarial_group_changed, ['salary'], 10),
                                      'df.hr.contract.other.payment': (_get_other_pay_changed, ['include_basic'], 10),
                                     },help="Sum of the scale salary plus the additional pays included in basic."),
        'total_salary': fields.function(_get_job_info, string='Total Salary', type='float', multi="_job_info",
                                store={
                                      'hr.contract': (lambda self, cr, uid, ids, c=None: ids, ['job_id','other_payment_ids'], 10),
                                      'hr.job': (_get_job_changed, ['position_id', ], 10),
                                      'df.hr.position': (_get_position, ['salarial_group_id',], 10),
                                      'df.hr.salarial.group': (_get_salarial_group_changed, ['salary'], 10),
                                     },help="Sum of the scale salary plus all the additional pays."),
        'general_job_function_ids': fields.function(_get_job_info, string='General Functions', type='many2many', relation="df.hr.general.job.function", readonly=True, multi="job_id"),
        'specific_job_function_ids': fields.function(_get_job_info, string='Specific Functions', type='char', readonly=True, multi="job_id"),
        'available_job_ids': fields.function(_get_available_job_ids, type='char', method=True),

        'job_id': fields.many2one('hr.job', "Employee Job"),
        'salarial_group_id': fields.related('job_id','position_id', 'salarial_group_id', type='many2one', relation="df.hr.salarial.group", string="Salary Group",readonly=True),
        'scholarly_level_id': fields.related('job_id','position_id', 'scholarly_level_id', type='many2one', relation='df.hr.classifier.scholarly.level', string="Scholarly Level", readonly=True),
        'occupational_cat_id': fields.related('job_id','occupational_cat_id', type='many2one', relation='df.hr.classifier.occupational.category', string="Occupational Category", readonly=True),
        'is_by_resolution': fields.related('job_id','position_id', 'is_by_resolution', type='boolean', string="By Resolution", readonly=True),

        'resolution_ids': fields.one2many('df.hr.contract.resolution','contract_id', string='Resolutions'),
        'working_hours': fields.many2one('resource.calendar', 'Employee Working Schedule'),
        'employee_id': fields.many2one('hr.employee', 'Employee', ondelete='cascade'),
        'workstation_id': fields.many2one('df.hr.workstation', 'Workstation'),
        'specific_contract_function_ids': fields.many2many('df.hr.specific.job.function', 'df_hr_contract_specific_function', 'contract_id', 'function_id', 'Specific Functions',ondelete='cascade'),

        'other_payment_ids': fields.many2many('df.hr.contract.other.payment', 'df_hr_contract_other_payment_relation', 'contract_id', 'other_payment_id', 'Other Payments', help="Other payments or bounties of the employee",ondelete='cascade'),
        'selected_concept_ids': fields.function(_get_selected_concept_ids, type='char', method=True),

        'work_time_daily':fields.float('Worked Hours Daily'),
        'work_time_month':fields.float('Worked Hours Monthly(Average)'),
        'work_day_month':fields.integer('Worked Days Monthly(Average)'),
        'fcnt_approved_by': fields.function(_get_employees_ids, type='char', method=True),
        'approved_by': fields.many2one('hr.employee', "Approved By"),
        'state': fields.selection([('draft', 'Created'), ('confirm', 'Waiting Approval'), ('refuse', 'Refused'),
                                   ('approved', 'Approved Contract'), ('modified', 'Modified'), ('cancel', 'Cancelled')], string='State'),
        'has_trial_period': fields.boolean('Has Trial Period'),
        'wzd_mode': fields.boolean('Wizard Mode'),
        'generate_movement': fields.boolean('Generate Movement'),
        'method_pay': fields.selection(METHOD_PAY, 'Method Pay', select=True),
        'schedule_pay': fields.related('employee_id','company_id','schedule_pay',  type='selection',selection = SCHEDULE_PAY, string="Scheduled Pay", readonly="1",store=True),
        'movement_ids':fields.one2many('df.hr.payroll.movement', 'contract_id', 'Annexes', required=False, domain=[('type_id.name', 'not in', ('Alta','Baja'))]),
        'employee_full_name': fields.dummy(string='Employee', type='char'),
        'show_name_wzd': fields.dummy(string='Employee',type='boolean'),
    }

    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        """ Override original method read_group to remove a expression from domain
        :see: For params see function ``read_group`` in orm.py
        """
        if ['state','!=','cancel'] in domain:
            domain.remove(['state','!=','cancel'])
        return super(hr_contract, self).read_group(cr, uid, domain, fields, groupby, offset=0, limit=limit, context=context, orderby=orderby)

    def search(self, cr, user, args, offset=0, limit=None, order=None, context=None, count=False):
        """ Override original method search to remove a expression from arguments
        :see: For params see function ``search`` in orm.py
        """
        if ['state','!=','cancel'] in args:
            args.remove(['state','!=','cancel'])
        return super(hr_contract, self).search(cr, user, args, offset, limit, order, context, count)

    def write(self, cr, uid, ids, vals, context=None):
        """ Checking contract type and job state """
        if 'state' in vals and vals['state'] in ('approved','cancel'):
            vals['generate_movement'] = False
            cont = self.browse(cr,uid,ids[0])
            if vals['state'] == 'approved' and cont.position_id.is_training:
                date_start = cont.date_start
                date = datetime.strptime(date_start, "%Y-%m-%d").date()
                date_end = None
                if cont.employee_id.gender == 'male':
                    date_end = datetime.strptime(str(date.year+2)+'-'+str(date.month)+'-'+str(date.day) , "%Y-%m-%d").date()
                else:
                    date_end = datetime.strptime(str(date.year+3)+'-'+str(date.month)+'-'+str(date.day) , "%Y-%m-%d").date()
                self.pool.get('hr.employee').write(cr,uid,[cont.employee_id.id],{'social_service_start_date':cont.date_start,
                                                                                 'social_service_end_date':str(date_end)},context = context)
            if vals['state'] == 'approved':
                values = {'type_workforce':cont.job_id.type_workforce.id}
                if cont.job_id.department_id.manager_id:
                   values['parent_id'] = cont.job_id.department_id.manager_id.id
                self.pool.get('hr.employee').write(cr,uid,[cont.employee_id.id],values,context= context)
            elif vals['state'] == 'cancel':
                self.pool.get('hr.employee').write(cr,uid,[cont.employee_id.id],{'type_workforce':None})
        if 'state' in vals and vals['state'] == 'approved' and 'default_wzd_mode' in context:
            vals['wzd_mode'] = False
        if 'employee_id' in vals:
            vals['name'] = self.pool.get('hr.employee').read(cr,uid,vals['employee_id'],['name'])['name']
        elif ids and not self.browse(cr,uid,ids[0]).name:
            vals['name'] = self.browse(cr,uid,ids[0]).employee_id.name
        return super(hr_contract, self).write(cr, uid, ids, vals, context)

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing approved contracts and check some fields
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove approved contracts
        """
        if not context:
           context = {}
        for id in ids:
            read = self.read(cr, uid, id, ['state', 'reference_contract', 'employee_id'], context)
            if read['state'] == 'approved':
                raise osv.except_osv('Error', _("You can not delete a contract on approved state."))
            job_id = self.read(cr, uid, id, ['job_id'], context=context)['job_id'][0]
            super(hr_contract, self).unlink(cr, uid, id, context)

            job = self.pool.get('hr.job').browse(cr, uid, job_id, context=context)
            self.pool.get('hr.job').write(cr, uid, [job_id], {'state_changed':not job.state_changed }, context=context)

            if read['reference_contract'] and read['state'] in ('draft','confirm','approved'):
                reference_contract_deleted = self.pool.get('hr.employee').read(cr, uid, read['employee_id'][0], ['reference_contract_deleted'], context=context)['reference_contract_deleted']
                self.pool.get('hr.employee').write(cr, uid, [read['employee_id'][0]], {'reference_contract_deleted': not reference_contract_deleted}, context=context)
        return True

    def _show_payroll_movement(self, cr, uid, ids, type_code, motive_code, context=None):
        """Shows the wizard of the payroll movement"""

        if not context:
            context = {}
        contract = self.browse(cr, uid, ids[0], context=context)
        employee_id = contract.employee_id.id
        job_id = self.pool.get('hr.job').name_get(cr, uid, [contract.job_id.id])[0][1]  if contract.job_id else None
        working_hours_id = contract.working_hours.name if contract.working_hours else None
        position_id = contract.job_id.position_id.name if contract.job_id.position_id else None
        department_id = contract.job_id.department_id.name if contract.job_id.department_id else None
        occupational_cat_id = contract.job_id.occupational_cat_id.name if contract.job_id.occupational_cat_id else None
        salarial_group_id = contract.job_id.position_id.salarial_group_id.name if contract.position_id and contract.job_id.position_id.salarial_group_id else None
        method_pay = contract.method_pay
        schedule_pay = contract.schedule_pay
        contract_type = contract.type_id.name
        other_payment_ids = []
        payroll_mov_other_payment_obj = self.pool.get('df.hr.payroll.movement.other.payment')
        for obj in contract.other_payment_ids:
            payroll_mov_ids = payroll_mov_other_payment_obj.search(cr,uid,[('concept_id','=', obj.concept_id.id),('amount','=',obj.amount)], context=context)
            if not payroll_mov_ids:
                other_payment_ids.append(payroll_mov_other_payment_obj.create(cr, uid, {'concept_id': obj.concept_id.id, 'amount': obj.amount}, context=context))
            else:
                other_payment_ids += payroll_mov_ids
        context.update({'default_employee_id': employee_id})
        context.update({'default_contract_id': contract.id})
        context.update({'default_job_id': job_id})
        context.update({'default_working_hours_id': working_hours_id})
        context.update({'default_method_pay': method_pay})
        context.update({'default_schedule_pay': schedule_pay})
        context.update({'default_position_id': position_id})
        context.update({'default_department_id': department_id})
        context.update({'default_dep_id': contract.job_id.department_id.id})
        context.update({'default_occupational_cat_id': occupational_cat_id})
        context.update({'default_salarial_group_id': salarial_group_id})
        context.update({'default_salary_scale': contract.wage})
        context.update({'default_basic_salary': contract.basic_salary})
        context.update({'default_total_salary': contract.total_salary})
        context.update({'default_contract_type': contract_type})
        context.update({'default_other_payment_ids': other_payment_ids})

        type_id = self.pool.get('df.hr.classifier.payroll.movement.type').search(cr, uid, [('code', '=', type_code)],context = context)
        motive_id = self.pool.get('df.hr.classifier.payroll.movement.motive').search(cr, uid, [('code', '=', motive_code)],context = context)

        context.update({'default_type_id': type_id[0]})
        context.update({'default_motive_id': motive_id[0]})
        if self.pool.get('df.hr.classifier.payroll.movement.type').browse(cr,uid,type_id[0]).name == 'Alta':
           context.update({'default_date':  contract.date_start})
        else:
           context.update({'default_date': time.strftime("%Y-%m-%d")})
        context.update({'default_show_btn': True})

        context.update({'default_work_time_daily': contract.work_time_daily})
        context.update({'default_work_time_month': contract.work_time_month})
        context.update({'default_work_day_month': contract.work_day_month})

        models_data = self.pool.get('ir.model.data')
        # Get form and tree views
        form_view = models_data.get_object_reference(cr, uid, 'df_hr', 'df_hr_payroll_movement_wzd_view_form')
        return  {
                  'name':_('Payroll Movement'),
                  'context':context,
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'df.hr.payroll.movement.wzd',
                  'view_id': False,
                  'views': [(form_view and form_view[1] or False, 'form')],
                  'type': 'ir.actions.act_window',
                  'target': 'new',
                }

    def refuse_contract(self, cr, uid, ids, context=None):
        """ Refuses contracts whose ID is in ids param """
        if context is None or not 'lang' in context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user_id = res_users_obj.browse(cr, uid, uid)
            context.update({'lang': user_id.context_lang})
        contract = self.browse(cr, uid, ids[0], context=context)
        self.pool.get('hr.employee').write(cr,uid,[contract.employee_id.id],{'code':'','active':False,'otherid':None}, context=context)
        return True

    def confirm_contract(self, cr, uid, ids, context=None):
        """ Confirms contracts whose ID is in ids param """
        contract = self.browse(cr, uid, ids[0], context=context)
        import netsvc
        wf_service = netsvc.LocalService("workflow")
        wf_service.trg_validate(uid, 'hr.contract', contract.id,'confirm', cr)
        return True

    def approve_contract(self, cr, uid, ids, context=None):
        """ Approves contracts whose ID is in ids param """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user_id = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user_id.context_lang})

        contract = self.browse(cr, uid, ids[0], context=context)
        job_state = contract.job_id.state

        if not contract.approved_by:
            raise osv.except_osv('Error', _("Select the employee who approved the contract."))

        if contract.approved_by.user_id and contract.approved_by.user_id.id != uid:
            raise osv.except_osv('Error', _("You are not the employee set in the field Approved By. Only this employee can approve this contract."))

        if job_state == 'occupied':
           raise osv.except_osv('Error', _("You can not approve this contract because there are not vacancies for the select job."))
        elif contract.generate_movement or contract.state == 'confirm':
           context.update({'contract_id': ids[0]})
           if not 'contract_op' in context:
               context.update({'contract_op': 'approve'})
           return self._show_payroll_movement(cr, uid, ids, '1', '1', context=context)
        return True

    def cancel_contract(self, cr, uid, ids, context=None):
        """ Cancels contracts whose ID is in ids param """
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user_id = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user_id.context_lang})

        context.update({'contract_id': ids[0]})
        context.update({'contract_op': 'cancel'})
        contract = self.browse(cr, uid, ids[0])
        return self._show_payroll_movement(cr, uid, ids, '2', '3', context=context)

    def on_change_job(self, cr, uid, ids, job_id, other_payment_ids, context=None):
        """ Updating some fields at view related to the job
        :param job_id: ID of the job (changed by user)
        :param other_payment_ids: Other payments of the employee
        :return: dict of values
        """
        if not job_id:
            return {}
        job = self.pool.get('hr.job').browse(cr, uid, job_id, context=context)
        wage = 0.0
        basic_salary = 0.0
        total_salary = 0.0
        if job.position_id:
            wage = job.position_id.salarial_group_id.salary
        basic_pays = 0.0
        other_pays = 0.0
        if other_payment_ids:
            payments = other_payment_ids[0][2]
            for pay in self.pool.get('df.hr.contract.other.payment').browse(cr, uid, payments):
                if pay.include_basic:
                    basic_pays += pay.amount
                other_pays += pay.amount
        total_salary = wage + other_pays

        return {'value':{
                         'position_id': job.position_id.id if job.position_id else False,
                         'department_id': job.department_id.id if job.department_id else False,
                         'wage': wage,
                         'basic_salary':wage + basic_pays,
                         'total_salary':total_salary,
                         'salarial_group_id': job.position_id.salarial_group_id.id if job.position_id and job.position_id.salarial_group_id else False,
                         'occupational_cat_id': job.occupational_cat_id.id if job.occupational_cat_id else False,
                         'is_by_resolution':job.position_id.is_by_resolution,
                         'resolution_ids':[],
                         'general_job_function_ids': [fun.id for fun in job.position_id.general_job_function_ids] if job.position_id.general_job_function_ids else False,
                         'specific_job_function_ids': str([fun.id for fun in job.specific_job_function_ids]) if job.specific_job_function_ids else '[]',
                         'specific_contract_function_ids': [fun.id for fun in job.specific_job_function_ids] if job.specific_job_function_ids else False,
                        }
               }

    def on_change_other_payments(self, cr, uid, ids, job_id, other_payment_ids, context=None):
        """ Updating some fields at view related to the salary
        :param job_id: ID of the job
        :param other_payment_ids: Other payments of the employee (changed by user)
        :return: dict of values
        """
        if job_id:
            job = self.pool.get('hr.job').browse(cr, uid, job_id, context=context)
            wage = job.position_id.salarial_group_id.salary
            total_salary = 0.0
            other_pays = 0.0
            basic_pays = 0.0
            concept_ids = []
            if other_payment_ids:
                payments = other_payment_ids[0][2]
                for pay in self.pool.get('df.hr.contract.other.payment').browse(cr, uid, payments):
                    if pay.include_basic:
                        basic_pays += pay.amount
                    other_pays += pay.amount
                    if pay.code and pay.code == '1': #MAESTRIA
                        concept_ids += self.pool.get('df.hr.contract.other.payment').search(cr,uid,[('code','=','2')]) # DOCTORADO
                    elif pay.code and pay.code == '2': #DOCTORADO
                        concept_ids += self.pool.get('df.hr.contract.other.payment').search(cr,uid,[('code','=','1')]) # MAESTRIA
            total_salary = wage + other_pays
            return {'value':{'wage': wage,'basic_salary': wage + basic_pays,'total_salary': total_salary,'selected_concept_ids':str(concept_ids)}}
        return {'value':{}}


    def onchange_contract_type(self, cr, uid, ids, type_id, context=None):
        """ Updating some fields when user changes the contract type
        :param type_id: contract type ID
        :return: dict of values
        """
        if not type:
            return {}
        res = {}
        contract_code = self.pool.get('hr.contract.type').read(cr, uid, type_id, ['code'])['code']
        training_jobs_ids = self.pool.get('hr.job').search(cr, uid, [('position_id.is_training', '=', True)],context = context)
        if contract_code == '1':
            job_ids =  self.pool.get('hr.job').search(cr,uid,[('id','not in',training_jobs_ids),('state','=','vacancy')],context = context)
            res['available_job_ids'] = str(job_ids)
        elif contract_code != '1':
            job_ids =  self.pool.get('hr.job').search(cr,uid,[('state','=','vacancy')],context = context)
            res['available_job_ids'] = str(job_ids)
        res['contract_code'] = contract_code
        res['job_id'] = context.get('default_job_id', False) if context and context.get('default_job_id', False) in eval(res['available_job_ids']) else False
        return {'value': res}

    def _check_contract_base(self, cr, uid, ids, context=None):
        """ Checks if the employee already has an approved or confirmed contract """
        for cont in self.browse(cr, uid, ids, context=context):
            if cont.state == 'approved' or cont.state == 'confirm':
                cont_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('state', 'in', ['approved','confirm'])],context = context)
                if cont_ids and cont.reference_contract:
                    return False
        return True

    def _check_contract_temporary_dates(self, cr, uid, ids, context=None):
         """ Checks dates of temporary contracts """
         contract_code = self.read(cr, uid, ids[0], ['contract_code'], context=context)['contract_code']
         if contract_code and contract_code != '1':
             date_start = self.read(cr, uid, ids[0], ['date_start'])['date_start']
             date_start = datetime.strptime(date_start, "%Y-%m-%d")
             date_end = self.read(cr, uid, ids[0], ['date_end'])['date_end']
             if date_end:
                 date_end = datetime.strptime(date_end, "%Y-%m-%d")
                 if date_start >= date_end:
                     return False
         return True

    def _check_contract_company_date_start_end(self, cr, uid, ids, context=None):
         """ Checks contracts dates concordancy with the company start and end date """
         reads = self.read(cr, uid, ids, ['date_start', 'date_end'], context=context)
         company_id = self.pool.get('res.users')._get_company(cr, uid)
         start_date_company = self.pool.get('res.company').read(cr, uid, company_id, ['start_date'], context=context)['start_date']
         start_date_company = datetime.strptime(start_date_company, "%Y-%m-%d").date()
         for read in reads:
             date_start = datetime.strptime(read['date_start'], "%Y-%m-%d").date()
             if date_start < start_date_company:
                 return False
             if read['date_end']:
                 date_end = datetime.strptime(read['date_end'], "%Y-%m-%d").date()
                 if date_end < start_date_company:
                     return False
         return True

    def _check_contract_working_schedule_start_date(self, cr, uid, ids, context=None):
        """ Checks contracts dates concordancy with the schedule start date """
        for cont in self.browse(cr, uid, ids, context=context):
            work_schedule_date = cont.working_hours.date_start
            if cont.date_start < work_schedule_date:
                return False
        return True

    def _check_schedule_pay(self, cr, uid, ids, context=None):
        """ Checks concordancy between contract and company schedules pay """
        for cont in self.browse(cr, uid, ids, context=context):
            company_id = self.pool.get('res.users')._get_company(cr, uid)
            read = self.pool.get('res.company').read(cr, uid, company_id, ['schedule_pay'], context=context)
            if read['schedule_pay'] !=  cont.schedule_pay:
                return False
        return True

    def _check_work_time_month(self, cr, uid, ids, context=None):
        """ Checks concordancy between contract method pay, the schedule pay and the working time in a month """
        reads = self.read(cr, uid, ids, ['work_time_month','schedule_pay','method_pay'], context=context)
        for record in reads:
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'monthly' and (record['work_time_month'] > 240 or record['work_time_month'] < 190.6):
              return False
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'biweekly' and (record['work_time_month'] > 120 or record['work_time_month'] < 95.3):
              return False
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'weekly' and (record['work_time_month'] > 56 or record['work_time_month'] < 47.6):
              return False
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'daily' and (record['work_time_month'] > 8 or record['work_time_month'] <= 0):
              return False
        return True

    def _check_work_day_month(self, cr, uid, ids, context=None):
        """ Checks concordancy between contract method pay, the schedule pay and the working days in a month """
        reads = self.read(cr, uid, ids, ['work_day_month','schedule_pay','method_pay'], context=context)
        for record in reads:
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'monthly' and (record['work_day_month'] > 31 or record['work_day_month'] < 24):
              return False
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'biweekly' and (record['work_day_month'] > 15 or record['work_day_month'] < 12):
              return False
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'weekly' and (record['work_day_month'] > 7 or record['work_day_month'] < 5):
              return False
          if record['method_pay']=='salaried' and record['schedule_pay'] == 'daily' and (record['work_day_month'] > 1 or record['work_day_month'] <= 0):
              return False
        return True

    def _check_positions(self, cr, uid, ids, context=None):
        """ Checks that position is valid for the contract """
        for cont in self.browse(cr, uid, ids, context=context):
            if cont.job_id.position_id and cont.job_id.position_id.is_by_resolution and not cont.resolution_ids:
                 return False
        return True

    def _check_additinal_pays(self, cr, uid, ids, context=None):
        """ Checks that master and doctor other payments are exclusionary """
        master_id = self.pool.get('df.hr.contract.other.payment').search(cr,uid,[('code','=','1')]) #Maestria
        if master_id:
            master_id = master_id[0]
        doctor_id = self.pool.get('df.hr.contract.other.payment').search(cr,uid,[('code','=','2')]) #Doctorado
        if doctor_id:
            doctor_id = doctor_id[0]
        for cont in self.browse(cr, uid, ids, context=context):
             pays = [pay.id for pay in cont.other_payment_ids if cont.other_payment_ids]
             if master_id in pays and doctor_id in pays:
                 return False
        return True

    def _check_contract_date_start(self, cr, uid, ids, context=None):
        """ Checks the contract start date """
        for cont in self.browse(cr, uid, ids):
            cr.execute("select max(m.id) from df_hr_payroll_movement m \
                        where m.date <= %s and m.contract_id != %s and m.employee_id = %s",(str(cont.date_start),str(cont.id),str(cont.employee_id.id),))
            mov_id = cr.fetchone()
            if mov_id[0] and self.pool.get('df.hr.payroll.movement').browse(cr,uid,mov_id[0]).type_id.code != '2':
                return False
            cr.execute("select m.id from df_hr_payroll_movement m \
                        where m.date > %s and m.contract_id != %s and m.employee_id = %s",(str(cont.date_start),str(cont.id),str(cont.employee_id.id),))
            mov_id = cr.fetchone()
            return False if mov_id and mov_id[0] else True

#   Constraints for more than one contract version
#   def _check_values(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids):
#            if cont.work_time_daily <=0 or cont.work_time_daily > 24:
#                return False
#            if cont.work_time_month <=0 or cont.work_time_month > 240:
#                return False
#            if cont.work_day_month <= 0 or cont.work_day_month > 31:
#                return False
#        return True
#
#    def _check_contract_unique(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids):
#            cont_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('type_id', '=', cont.type_id.id), ('state', '=', 'approved')])
#            if cont_ids:
#                return False
#        return True
#
#    def _check_contract_position(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids):
#            if cont.job_id:
#                cont_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('position_id', '=', cont.job_id.position_id.id), ('state', '=', 'approved')])
#                if cont_ids:
#                   return False
#        return True
#
#    def _check_contract_department(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids):
#            if cont.job_id:
#                cont_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('department_id', '=', cont.department_id.id), ('state', '=', 'approved')])
#                if cont_ids:
#                   return False
#        return True
#
#    def _check_contract_working_schedule(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids):
#            cont_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('working_hours', '=', cont.working_hours.id), ('state', '=', 'approved')])
#            if cont_ids:
#                return False
#        return True
#
#    def _check_contract_schedule_overlapped(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids):
#            contract_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('state', '=', 'approved')])
#            if not contract_ids:
#                return True
#            work_schedule_list = [cont.working_hours.id]
#            work_schedule_ids = [record['working_hours'][0] for record in self.read(cr, uid, contract_ids, ['working_hours'])]
#            work_schedule_list = work_schedule_list + work_schedule_ids
#            result = self.pool.get('resource.calendar')._check_overlapped(cr, uid, work_schedule_list)
#            if result:
#                return False
#        return True

#    def _check_contract_state(self, cr, uid, ids):
#        for cont in self.browse(cr, uid, ids):
#            cont_ids = self.search(cr, uid, [('id', '!=', cont.id), ('employee_id', '=', cont.employee_id.id), ('job_id', '=', cont.job_id.id), ('type_id', '=', cont.type_id.id), ('working_hours', '=', cont.working_hours.id), ('state', '=', 'draft')])
#            if cont_ids:
#                return False
#        return True

#    def _check_approved_by(self, cr, uid, ids, context=None):
#        for obj in self.browse(cr, uid, ids):
#            if obj.state == 'draft' and obj.approved_by.user_id and obj.approved_by.user_id.id == uid:
#                return False
#        return True

#    def _check_job_contract_type(self, cr, uid, ids, context=None):
#        for obj in self.browse(cr, uid, ids):
#            if obj.job_id.state == 'occupied' and obj.type_id.type == 'permanent':
#                return False
#        return True

#    def _check_job_training_position1(self, cr, uid, ids, context=None):
#        for cont in self.browse(cr, uid, ids, context=context):
#            if (cont.type_id.code == '1' and not cont.job_id.position_id.is_training):
#                return False
#        return True

    def _check_job_training_position2(self, cr, uid, ids, context=None):
        """ Checks that a position in training must have a contract for training """
        for cont in self.browse(cr, uid, ids, context=context):
            if (cont.job_id.position_id.is_training and cont.type_id.code != '2'):
                return False
        return True

    def _check_temporary_date(self, cr, uid, ids, context=None):
        """ Checks dates for temporary contracts """
        for contract in self.browse(cr, uid, ids, context=context):
            if contract.type_id.code != '1':
                if datetime.strptime(contract.date_end, "%Y-%m-%d").date() < datetime.today().date():
                    return False
        return True

    def _check_temporary_workable_days(self, cr, uid, ids, context=None):
        """ Checks workable days for temporary contracts """
        for contract in self.browse(cr, uid, ids, context=context):
            if contract.type_id.code != '1':
                workable_days = len(df_hr_job_schedule.get_shifts_rank_dates_no_free(self,cr, uid, contract.working_hours.id, contract.date_start, contract.date_end,context))
                if workable_days < contract.work_day_month:
                    return False
        return True

    _constraints = [
                     (_check_contract_base, 'The employee already has a contract approved or waiting for approval.', []),
                     (_check_contract_temporary_dates, 'Rank of dates incorrect. The start date must be lower than the end date.', ['Start Date', 'End Date']),
                     (_check_contract_company_date_start_end, 'The start or the end date must be lower than start date of the company.', ['Start Date', 'End Date']),
                     (_check_contract_working_schedule_start_date, 'The contract start date must be greater or equal than the working schedule start date.', []),
                     (_check_work_day_month, 'The value of the field Work Day Amount is not according to the schedule pay of the contract.', []),
                     (_check_work_time_month, 'The value of the field Work Time Month is not according to the schedule pay of the contract.', []),
                     #(_check_schedule_pay, 'The schedule pay of the contract must be equal to the schedule pay of your company.', []),
                     (_check_positions, 'The selected job requires you set the resolutions that hold you in the position.', []),
                     (_check_additinal_pays, 'The payments for mastership and doctorade are exclusive between themselves.', []),
                     #(_check_job_training_position1, "This contract's type requires the position would be under training.", []),
                     (_check_job_training_position2, "The contract's type must be temporary because the position that you selected is of training.", []),
                     (_check_contract_date_start, "The start date or the date end are incorrect. The employee already has a contract in this period.", []),
                     (_check_temporary_date, "The temporary contracts date end must be greater or equal than todays date.", []),
                     (_check_temporary_workable_days, "The quantity of workable days for that working schedule and contract duration can not be less than the field Worked Days Monthly on a temporary contract.", [])
#
#                    (_check_values, 'Value incorrect for one of the following fields', ['Worked Hours Daily', 'Worked Hours Monthly', 'Worked Days Monthly']),
#                     (_check_job_contract_type, "There are not vacancies for the job.", []),
#                     (_check_approved_by, "The employee who create contracts can't be the one who approved them.", []),
#                     Constraints for more than one contract version
#                     (_check_contract_unique, 'The type of contract must be unique per employee.', []),
#                     (_check_contract_position, 'The employee already has an approved contract with the select position.', []),
#                     (_check_contract_department, 'The employee already has an approved contract with the selected department.', []),
#                     (_check_contract_working_schedule, 'The employee already has an approved contract with the selected working schedule.', []),
#                     (_check_contract_schedule_overlapped, 'The employee has a working schedule overlapped with the selected working schedule.', []),
#                     (_check_contract_state, 'The employee already has this type of contract created.', []),
                 ]

    def _get_default_contract_responsible(self, cr, uid, context=None):
         """Returns the id of the employee who has to approve the contract"""
         list_employee_ids = self._get_employees_who_approved_contracts(cr, uid, context=context)
         return list_employee_ids[0] if list_employee_ids else None

    def _get_default_contract_type(self, cr, uid, context=None):
         """Returns the id of the contract type for showing as default"""
         contract = self.pool.get('hr.contract.type')
         ids = contract.search(cr, uid, [('code', '=', '1')],context = context)
         return ids[0] if ids else None

    def _get_default_schedule_pay(self, cr, uid, context=None):
         """Returns the id of the schedule pay for showing as default"""
         id = self.pool.get('res.users').browse(cr,uid,uid).company_id.id
         cr.execute("select c.schedule_pay from res_company c where c.id = %s" % (str(id),))
         return cr.fetchall()[0][0]

    def _get_default_available_job_ids(self, cr, uid, context=None):
        """Returns the ids of the available jobs"""
        training_jobs_ids = self.pool.get('hr.job').search(cr, uid, [('position_id.is_training', '=', True)],context = context)
        return str(self.pool.get('hr.job').search(cr,uid,[('id','not in',training_jobs_ids),('state','=','vacancy')],context = context))

    _defaults = {
                'work_time_daily':lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_time_daily'])['work_time_daily'],
                'work_time_month':lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_time_month'])['work_time_month'],
                'work_day_month': lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_day_amount'])['work_day_amount'],
                'schedule_pay':_get_default_schedule_pay,
                'reference_contract':True,
                'date_start': lambda *a: time.strftime("%Y-%m-01"),
                'trial_date_start': lambda *a: time.strftime("%Y-%m-01"),
                'fcnt_approved_by': lambda self, cr, uid, context: self._get_employees_ids(cr, uid, None, None, None, context),
                'approved_by':_get_default_contract_responsible,
                'type_id':_get_default_contract_type,
                'available_job_ids': _get_default_available_job_ids,
                'selected_concept_ids':'[]',
                'state':'draft',
                'method_pay': 'salaried',
                'specific_job_function_ids':'[]',
              }

    def print_contract(self, cr, uid, ids, context=None):
        """ Prints contracts by type.
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of Survey IDs
        @param context: A standard dictionary for contextual values
        @return : Dictionary value for print contract form by type.
        """
        if context is None:
            context = {}

        report = {}
        contract_type = self.browse(cr, uid, ids[0], context=context).type_id
        if contract_type.code == '1': #Indeterminado
            report = {
                'type': 'ir.actions.report.xml',
                'report_name': 'permanent.contract',
                'model': 'hr.contract',
                'report_rml': 'addons/df_hr/report/df_hr_permanent_contract.rml',
                #'context' : context,  # El context pasa otro active_id provocando un error la primera vez que se crea un contrato
                #'nodestroy':True,  # ?? Esta variable no es parte del modelo ir.actions.report.xml
            }
        if contract_type.code == '2' or contract_type.code == '3': #determinado o trabajo o obra
            report = {
                'type': 'ir.actions.report.xml',
                'report_name': 'contract.temporary',
                'model': 'hr.contract',
                'report_rml': 'addons/df_hr/report/df_hr_temporary_contract.rml',
                #'context' : context,
                #'nodestroy':True,
            }
        if contract_type.code == '5': #A Domicilio
            report = {
                'type': 'ir.actions.report.xml',
                'report_name': 'fromhome.contract',
                'model': 'hr.contract',
                'report_rml': 'addons/df_hr/report/df_hr_from_home_contract.rml',
                #'context' : context,
                #'nodestroy':True,
            }
        if contract_type.code == '4': #Aprendizaje
            report = {
                'type': 'ir.actions.report.xml',
                'report_name': 'training.contract',
                'model': 'hr.contract',
                'report_rml': 'addons/df_hr/report/df_hr_training_contract.rml',
                #'context' : context,
                #'nodestroy':True,
            }
        return report

hr_contract()


class df_hr_contract_resolution(osv.osv):
    """ Manages resolutions in a contract for the position """
    _name = 'df.hr.contract.resolution'
    _description = 'Resolutions in contract for the position'

    _columns = {
        'contract_id': fields.many2one("hr.contract", "Contract", ondelete="cascade"),
        'name':fields.char('Resolution',size=256),
    }

    _defaults = {
        'contract_id' : lambda self, cr, uid, context : context['contract_id'] if context and 'contract_id' in context else None,
    }

df_hr_contract_resolution()

def employee_contracts_rank_dates(self,cr,uid,employee_id, date_start,date_end,context=None):
        """ This function returns a dict where keys are the employees contracts IDs
        in the period and values are the start and end date per contract
        :param employee_id: ID of the employee that has the contract
        :param date_start: Start date of rank
        :param date_end: End date of rank
        :return: dict of values containing contract IDs=>tuple containing start and end date
        """
        res = {}
        #Searching for Altas
        cr.execute("select m.contract_id, m.date from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                    where m.type_id = t.id and t.code ='1' and m.date between %s and %s and \
                    m.employee_id = %s order by m.date",(str(date_start),str(date_end),str(employee_id),))
        altas = cr.fetchall()
        if altas:
           for values in altas:
               #Searching for Bajas
               cr.execute("select m.date from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                           where m.type_id = t.id and t.code ='2' and m.date between %s and %s and \
                           m.employee_id = %s and m.contract_id = %s",(str(date_start),str(date_end),str(employee_id),str(values[0]),))
               val = cr.fetchone()

               if not val:
                   res[values[0]] = (values[1],date_end)
               else:
                   date_f = datetime.strptime(val[0], "%Y-%m-%d").date()
                   date_f += timedelta(days = -1)
                   res[values[0]] = (values[1],str(date_f))

        else:
             #Searching for Bajas in the period
             cr.execute("select m.contract_id,m.date from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                         where m.type_id = t.id and t.code ='2' and m.date between %s and %s and \
                         m.employee_id = %s order by m.date limit 1",(str(date_start),str(date_end),str(employee_id),))
             bajas = cr.fetchone()
             if bajas:
                 date_f = datetime.strptime(bajas[1], "%Y-%m-%d").date()
                 date_f += timedelta(days = -1)
                 res[values[0]] = (date_start,str(date_f))
             else:
                 contract_id = self.pool.get('hr.employee').read(cr,uid,int(employee_id),['contract_id'])['contract_id'][0]
                 if contract_id:
                     res[contract_id] = (date_start,date_end)
        return res

def employee_days_per_contract(self,cr,uid,employee_id, date_start,date_end,context=None):
        """ This function returns a dict where the keys are the ids of contracts of the employees
        in the period and values are the days of contract duration.
        :param employee_id: ID of the employee that has the contract
        :param date_start: Start date of rank
        :param date_end: End date of rank
        :return: dict of values containing contract IDs=>quantity of days indicating the contract duration
        """
        result = employee_contracts_rank_dates(self,cr,uid,employee_id, date_start,date_end,context)
        res = {}
        for key in result.keys():
            date_i = datetime.strptime(result[key][0], "%Y-%m-%d").date()
            date_f = datetime.strptime(result[key][1], "%Y-%m-%d").date()
            res[key] = (date_f - date_i).days + 1
        return res

def contract_payroll_mov_rank_dates(self,cr,uid,contract_id, date_start,date_end,context=None):
        """ This function returns a dict where the keys are the ids of payroll movements that are not
        in the period and values are the start and end date per contract
        :param contract_id: ID of the contract that has the payroll movements
        :param date_start: Start date of rank
        :param date_end: End date of rank
        :return: dict of values
        """
        res = {}
        #Searching movements in the period not repeated per date
        cr.execute("select distinct m.date from df_hr_payroll_movement m \
                    where m.date between %s and %s and \
                    m.contract_id = %s order by m.date",(str(date_start),str(date_end),str(contract_id),))
        dates_mov = cr.fetchall()
        if dates_mov:
           date_tmp = None
           for values in dates_mov:
               #Searching the last movement per date
               cr.execute("select max(m.id) from df_hr_payroll_movement m \
                           where m.date = %s and m.contract_id = %s",(str(values[0]),str(contract_id),))
               mov_id = cr.fetchone()[0]
               if not res:
                   #Searching the last movement previous to values[0]
                   cr.execute("select max(m.date) from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                         where m.type_id = t.id and t.code != '2' and m.date < %s and \
                         m.contract_id = %s",(str(values[0]),str(contract_id),))
                   date_mov = cr.fetchone()[0]
                   if date_mov:
                       #Searching the id of movement previous to date_start
                       cr.execute("select max(m.id) from df_hr_payroll_movement m \
                                   where m.date = %s and m.contract_id = %s",(str(date_mov),str(contract_id),))
                       previous_mov_id = cr.fetchone()[0]
                       date_tmp = datetime.strptime(values[0], "%Y-%m-%d").date()
                       date_tmp += timedelta(days = -1)
                       res[previous_mov_id] = (date_start,str(date_tmp))
               else:
                   #Updating the date end of the previous record
                   last_key = res.keys()[-1]
                   val = res[last_key]
                   if val[1] == 0:
                       date_tmp = datetime.strptime(values[0], "%Y-%m-%d").date()
                       date_tmp += timedelta(days = -1)
                       res[last_key] = (val[0],str(date_tmp))

               #The last element in the list
               if dates_mov.index(values) == len(dates_mov) - 1:
                   res[mov_id] = (values[0],date_end)
               else:
                   res[mov_id] = (values[0],0)

           #Updating the last record in case date end equal 0
           last_key = res.keys()[-1]
           val = res[last_key]
           if val[1] == 0:
              res[last_key] = (val[0],str(date_end))

        #No movement in the period that be changes
        else:
             #Searching the last movement previous to date_start
             cr.execute("select max(m.date) from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                         where m.type_id = t.id and t.code != '2' and m.date < %s and \
                         m.contract_id = %s",(str(date_start),str(contract_id),))
             date_mov = cr.fetchone()[0]
             if date_mov:
                 #Searching the id of movement previous to date_start
                 cr.execute("select max(m.id) from df_hr_payroll_movement m \
                           where m.date = %s and m.contract_id = %s",(str(date_mov),str(contract_id),))
                 mov_id = cr.fetchone()[0]
                 res[mov_id] = (date_start,date_end)
        return res

def employee_hired_rank_dates(self,cr, dep_ids, date_start, date_end):
        """ This function returns a list of employee ids if they were or they are hired in the period
        :param dep_ids: IDs of deparments that contains employees
        :type dep_ids: list
        :param date_start: Start date of rank
        :param date_end: End date of rank
        :return: list of employee IDs
        """
        employee_ids = []
        #Searching altas movements in the period not repeated per employee
        cr.execute("select distinct m.employee_id from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                    where m.type_id = t.id and t.code ='1' and m.date between %s and %s \
                    and dep_id in %s order by m.employee_id",(str(date_start),str(date_end),tuple(dep_ids)))
        altas = cr.fetchall()
        if altas:
           for record in altas:
               employee_ids.append(record[0])

        #Searching baja movements in the period not repeated per employee
        bajas = []
        if employee_ids:
            cr.execute("select distinct m.employee_id from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                        where m.type_id = t.id and t.code ='2' and m.date between %s and %s and \
                        m.employee_id not in %s and dep_id in %s order by m.employee_id",(str(date_start),str(date_end),tuple(employee_ids),tuple(dep_ids)))
            bajas = cr.fetchall()
        else:
            cr.execute("select distinct m.employee_id from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                        where m.type_id = t.id and t.code ='2' and m.date between %s and %s \
                        and dep_id in %s order by m.employee_id",(str(date_start),str(date_end),tuple(dep_ids)))
            bajas = cr.fetchall()
        if bajas:
           for record in bajas:
               employee_ids.append(record[0])

        #Searching the last movements previous to the period not bajas per employee
        movs = []
        if employee_ids:
            cr.execute("select max(m.id), m.employee_id from df_hr_payroll_movement m, \
                        df_hr_classifier_payroll_movement_type t where m.type_id = t.id and \
                        t.code = '2' and m.date < %s and m.employee_id not in %s and dep_id in %s \
                        group by m.employee_id order by m.employee_id",(str(date_start),tuple(employee_ids),tuple(dep_ids)))
            movs = cr.fetchall()
        else:
            cr.execute("select max(m.id), m.employee_id from df_hr_payroll_movement m, \
                        df_hr_classifier_payroll_movement_type t where m.type_id = t.id and \
                        t.code = '2' and m.date < %s and dep_id in %s \
                        group by m.employee_id order by m.employee_id",(str(date_start),tuple(dep_ids)))
            movs = cr.fetchall()
        emp_ids = [m[1] for m in movs]
        result = []
        if emp_ids:
            cr.execute("select max(m.id), m.employee_id from df_hr_payroll_movement m \
                        where m.date < %s and m.employee_id not in %s and dep_id in %s group by m.employee_id \
                        order by m.employee_id",(str(date_start),tuple(emp_ids),tuple(dep_ids)))
            result = cr.fetchall()
        else:
            cr.execute("select max(m.id), m.employee_id from df_hr_payroll_movement m \
                        where m.date < %s and dep_id in %s group by m.employee_id \
                        order by m.employee_id",(str(date_start),tuple(dep_ids)))
            result = cr.fetchall()

        for m in result:
            if m[1] not in employee_ids:
                employee_ids.append(m[1])

        return employee_ids
