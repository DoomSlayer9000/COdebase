# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import datetime
import time
from tools.translate import _
import tools
import df_hr_contract
import pooler

STATUS_STORE = True
STATUS = [('not_hired', 'Not Hired'), ('in_hiring', 'In Hiring'), ('hired', 'Hired')]
EMP_CHANGED = {}
NEW_EMP = {}

class hr_employee(osv.osv):
    """ Inherits from original class of employees to add the behavior of our solution """
    _inherit = "hr.employee"

    def _get_base_profession(self, cr, uid, ids, field_name, args, context=None):
        """ Returns base profession of the employee.
        :return: dict of values
        """
        res = {}
        obj = self.pool.get('df.hr.employee.profession')
        for emp in self.browse(cr, uid, ids, context=context):
            ids = obj.search(cr, uid, [('employee_id', '=', emp.id), ('base_title', '=', True)], context=context)
            if ids:
                res[emp.id] = ids[-1:][0]
            else:
                res[emp.id] = False
        return res

    def _is_hired(self, cr, uid, ids, context=None):
        """ Checks if the employee is hired today """
        res = {}
        for id in ids:
            res[id] = False
            contracts = self.pool.get('hr.contract').search(cr, uid, [('employee_id', '=', id), ('state', '=', 'approved')], context=context)
            is_hired = False
            for obj in self.pool.get('hr.contract').browse(cr,uid,contracts):
                if obj.type_id.code == '1':
                     date_start = datetime.datetime.strptime(obj.date_start, '%Y-%m-%d').date()
                     today = datetime.date.today()
                     if date_start <= today:
                         is_hired = True
                         break
                else:
                     date_start = datetime.datetime.strptime(obj.date_start, '%Y-%m-%d').date()
                     if not obj.date_end:
                         is_hired = False
                         break
                     date_end = datetime.datetime.strptime(obj.date_end, '%Y-%m-%d').date()
                     today = datetime.date.today()
                     if date_start <= today and today <= date_end:
                         is_hired = True
                         break
            res[id] = is_hired
        return res

    def _get_status(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Returns the employee's status today """
        res = {}
        for id in ids:
            res[id] = False
            contracts = self.pool.get('hr.contract').search(cr, uid, [('employee_id', '=', id), ('state', 'in', ['approved', 'confirm'])], context=context)
            if not contracts:
                res[id] = 'not_hired'
            else:
                res[id] = 'hired' if self._is_hired(cr, uid, [id])[id] else 'in_hiring'
        return res

    def _get_antiquity(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Returns a dict where keys are ids of the employee and values are years of work in the company.\
           The values represent years,for example:
              0.3 years is 4 months,
              0.5 years is 6 months, an so on...
        """
        res = {}
        antiquity = 0.0
        for id in ids:
            res[id] = 0.0
            cr.execute("SELECT min(c.date_start) FROM public.hr_contract c,public.hr_contract_type t \
                        WHERE c.type_id = t.id AND c.employee_id = %s AND c.state = 'approved' \
                        AND t.code = '1'" % (id,))
            result = cr.fetchone()
            today = datetime.date.today()
            date_start_perm = None
            if result and result[0]:
                date_start_perm = result[0]
                date_start_perm = datetime.datetime.strptime(date_start_perm, tools.DEFAULT_SERVER_DATE_FORMAT).date()
                antiquity += float((today - date_start_perm).days) / 365
                cr.execute("SELECT c.id,c.date_start,c.date_end FROM public.hr_contract c,public.hr_contract_type t \
                            WHERE c.type_id = t.id AND c.employee_id = %s AND t.code != '1' AND \
                            c.date_start < (SELECT min(c.date_start) FROM public.hr_contract c,\
                                            public.hr_contract_type t WHERE c.type_id = t.id AND \
                                            c.employee_id = %s AND c.state = 'approved' AND \
                                            t.code = '1') ORDER BY c.date_start" % (id, id,))
                result = cr.fetchall()
            else:
                cr.execute("SELECT c.id,c.date_start,c.date_end FROM public.hr_contract c,public.hr_contract_type t \
                            WHERE c.type_id = t.id AND c.employee_id = %s AND \
                            t.code != '1' ORDER BY c.date_start " % (id,))
                result = cr.fetchall()
            date_start_tmp = date_end_tmp = None
            if result:
                for record in result:
                    date_start = datetime.datetime.strptime(record[1], tools.DEFAULT_SERVER_DATE_FORMAT).date()
                    date_end = datetime.datetime.strptime(record[2], tools.DEFAULT_SERVER_DATE_FORMAT).date()
                    if date_start > today:
                        date_start = today
                    if date_start_perm and date_end > date_start_perm:
                        date_end = date_start_perm
                    if date_end > today:
                        date_end = today
                    if date_start_tmp and date_end_tmp:
                        if date_start < date_end_tmp and date_end_tmp < date_end:
                            antiquity += float((date_end - date_end_tmp).days) / 365
                        elif date_start > date_end_tmp:
                            antiquity += float((date_end - date_start).days) / 365
                        date_end_tmp = date_end
                    else:
                        date_start_tmp = date_start
                        date_end_tmp = date_end
                        antiquity += float((date_end_tmp - date_start_tmp).days) / 365
            res[id] = round(antiquity, 1)
        return res

    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        """ Override original method read_group to add some expressions to the domain
        :see: For params see function ``read_group`` in orm.py
        """
        if (not context or (not "all" in context or not context['all'])):
            domain = domain if domain else []
            domain.append(('status', 'not in', ('not_hired','in_hiring')))
        if context and not 'first_contract' in context:
            domain.append(('name', 'not in', ('Administrator','Administrador','Admin')))
        return super(hr_employee, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)

    def search(self, cr, user, args, offset=0, limit=None, order=None, context=None, count=False):
        """ Override original method search to add a expression to the arguments
        :see: For params see function ``search`` in orm.py
        """
        if (not context or (not "all" in context or not context['all'])):
            args = args if args else []
            args.append(('status', 'not in', ('not_hired','in_hiring')))
        return super(hr_employee, self).search(cr, user, args, offset, limit, order, context, count)

    def name_search(self, cr, user, name='', args=None, operator='ilike', context=None, limit=100):
        """ Override original method name_search to add some expressions to the arguments
        :see: For params see function ``name_search`` in orm.py
        """
        if (not context or (not "all" in context or not context['all'])):
            args = args if args else []
            args.append(('status', 'not in', ('not_hired','in_hiring')))
        if context and not 'first_contract' in context:
            args.append(('name', 'not in', ('Administrator','Administrador','Admin')))
        return super(hr_employee, self).name_search(cr, user, name, args, operator, context, limit)

    def _get_available_job_ids(self, cr, uid, ids, field_name=None, args=None, context=None):
        """ Returns available jobs IDs
        :return: dict of values
        """
        res = {}.fromkeys(ids,'[]')
        training_jobs_ids = self.pool.get('hr.job').search(cr, uid, [('position_id.is_training', '=', True)],context = context)
        for obj in self.browse(cr,uid,ids, context=context):
            res[obj.id] = str(self.pool.get('hr.job').search(cr,uid,[('id','not in',training_jobs_ids),('state','=','vacancy')],context = context))
        return res

    def _get_selected_concept_ids(self, cr, uid, ids, field_name=None, args=None, context=None):
        """ Returns already selected pay concepts
        :return: Dictionary of values id=>string containing a list of selected concepts
        """
        res = {}.fromkeys(ids,'[]')
        concepts = []
        selected_pay_concept_ids = []
        other_payment_obj = self.pool.get('df.hr.contract.other.payment')
        for obj in self.browse(cr,uid,ids, context=context):
            if obj.contract_id:
                for concept in obj.contract_id.other_payment_ids:
                    if concept.code and concept.code == '1': #MAESTRIA
                        concepts += other_payment_obj.search(cr,uid,[('code','=','2')]) # DOCTORADO
                    elif concept.code and concept.code == '2': #DOCTORADO
                        concepts += other_payment_obj.search(cr,uid,[('code','=','1')]) # MAESTRIA
                    selected_pay_concept_ids.append(concept.concept_id.id)
                    if selected_pay_concept_ids:
                        p_ids = other_payment_obj.search(cr, uid, [])
                        for p in other_payment_obj.browse(cr, uid, p_ids):
                            if p.concept_id.id in selected_pay_concept_ids:
                                concepts.append(p.id)
            res[obj.id] = str(concepts)
        return res

    def _get_contract_data(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Obtains all fields related to the contract
        :return: dict of values
        """
        res = {}
        for id in ids:
            res[id] = {'contract_id':None, 'contract_type_id':None, 'contract_type_code':None,
                       'start_date':None, 'end_date':None,'scale_salary':None,'basic_salary':None ,'total_salary':None,
                       'department_id':None, 'position_id':None,'occupational_cat_id':None,
                       'scholarly_level_id':None,'salarial_group_id':None,}
            if self._is_hired(cr, uid, [id], context)[id]:
                contracts_ids = self.pool.get('hr.contract').search(cr, uid, [('employee_id', '=', id),('state', '=', 'approved'),('reference_contract', '=', True)], context=context)
                if not contracts_ids:
                    contracts_ids = self.pool.get('hr.contract').search(cr, uid, [('employee_id', '=', id),('state', '=', 'approved')], context=context)
                if contracts_ids:
                    contract = self.pool.get('hr.contract').browse(cr, uid, contracts_ids[0])
                    res[id] = {
                                 'contract_id':contract.id,
                                 'contract_type_id':contract.type_id.id,
                                 'contract_type_code':contract.type_id.code,
                                 'department_id':contract.department_id.id,
                                 'position_id':contract.job_id.position_id.id,
                                 'occupational_cat_id':contract.job_id.occupational_cat_id.id,
                                 'scholarly_level_id':contract.job_id.position_id.scholarly_level_id.id,
                                 'salarial_group_id':contract.job_id.position_id.salarial_group_id.id,
                                 'start_date':contract.date_start,
                                 'end_date':contract.date_end,
                                 'scale_salary': contract.wage,
                                 'basic_salary': contract.basic_salary,
                                 'total_salary': contract.total_salary,
                              }
        return res

    def _get_contract_employees(self, cr, uid, ids, context=None):
        """ Returns a list of employee IDs that are in contracts
        :param ids: list of contract IDs
        """
        emp_ids = []
        for read in self.pool.get('hr.contract').read(cr, uid, ids, ['employee_id']):
            emp_ids.append(read['employee_id'][0])
        return emp_ids

    def _get_job(self, cr, uid, ids, context=None):
        """ Returns a list of job IDs """
        return self.pool.get('hr.employee').search(cr, uid,[('job_id','in',ids)])

    def _get_position_employees(self, cr, uid, ids, context=None):
        """ Returns a list of employee IDs """
        job_ids = self.pool.get('hr.job').search(cr, uid,[('position_id','in',ids)])
        return self.pool.get('hr.employee').search(cr, uid,[('job_id','in',job_ids)])

    def _get_other_pay_changed(self, cr, uid, ids, context=None):
        con_ids = self.pool.get('hr.contract').search(cr, uid,[('other_payment_ids.id','in',ids)])
        return [r['employee_id'][0] for r in self.pool.get('hr.contract').read(cr,uid,con_ids,['employee_id'])]

    global STATUS_STORE
    STATUS_STORE = {
                'hr.contract': (_get_contract_employees, ['state', 'reference_contract'], 10),
                'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['status_changed', 'reference_contract_deleted'], 10),
               }

    _columns = {
        #Function Fields
        'contract_id': fields.function(_get_contract_data, string='Contract', type='many2one', relation="hr.contract", help='Reference contract of the employee',
                                       multi="contract_data", store={
                                              'hr.contract': (_get_contract_employees, ['state', 'reference_contract'], 10),
                                              'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted'], 10),
                                             }
                                      ),
        'contract_type_id': fields.function(_get_contract_data, string='Contract Type', type="many2one",relation="hr.contract.type", method=True, multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['state', 'type_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['contract_id', 'reference_contract_deleted'], 10),
                                                    }),
        'contract_type_code': fields.function(_get_contract_data, string='Contract Type Code', type="char", method=True, multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['state', 'type_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['contract_id', 'reference_contract_deleted'], 10),
                                                    }),
        'end_date': fields.function(_get_contract_data, string='Date End', type="date", method=True, multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['date_end', 'state', 'reference_contract'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted'], 10),
                                                    }),
        'start_date': fields.function(_get_contract_data, string='Date Start', type="date", method=True, multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['date_start', 'state', 'reference_contract'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted'], 10),
                                                    }),
        'department_id': fields.function(_get_contract_data, type='many2one', relation="hr.department", string="Department", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','department_id','state'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted'], 10),
                                                    }),
        'position_id': fields.function(_get_contract_data, type='many2one', relation="df.hr.position", string="Position", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','position_id','state'], 10),
                                                     'hr.job': (_get_job, ['position_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted'], 10),
                                                    }),
        'occupational_cat_id': fields.function(_get_contract_data, type='many2one', relation="df.hr.classifier.occupational.category", string="Occupational Category", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','state'], 10),
                                                     'hr.job': (_get_job, ['occupational_cat_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id','reference_contract_deleted'], 10),
                                                    }),
        'scholarly_level_id': fields.function(_get_contract_data, type='many2one', relation="df.hr.classifier.scholarly.level", string="Scholarly Level", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','state'], 10),
                                                     'hr.job': (_get_job, ['position_id'], 10),
                                                     'df.hr.position': (_get_position_employees, ['scholarly_level_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id','reference_contract_deleted'], 10),
                                                    }),
        'salarial_group_id': fields.function(_get_contract_data, type='many2one', relation="df.hr.salarial.group", string="Salary Group", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','state'], 10),
                                                     'hr.job': (_get_job, ['position_id'], 10),
                                                     'df.hr.position': (_get_position_employees, ['salarial_group_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id','reference_contract_deleted'], 10),
                                                    }),
        'scale_salary': fields.function(_get_contract_data, type='float', string="Scale Salary", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','state'], 10),
                                                     'hr.job': (_get_job, ['position_id'], 10),
                                                     'df.hr.position': (_get_position_employees, ['salarial_group_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id','reference_contract_deleted'], 10),
                                                    }),
        'basic_salary': fields.function(_get_contract_data, type='float', string="Basic Salary",help="Sum of the scale salary plus the additional pays included in basic.",multi="contract_data",
                                              store={
                                                     'df.hr.contract.other.payment': (_get_other_pay_changed, ['include_basic'], 10),
                                                     'hr.contract': (_get_contract_employees, ['job_id','other_payment_ids','state'], 10),
                                                     'hr.job': (_get_job, ['position_id'], 10),
                                                     'df.hr.position': (_get_position_employees, ['salarial_group_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id','reference_contract_deleted'], 10),
                                                    }),
        'total_salary': fields.function(_get_contract_data, type="float", string='Total Salary',help="Sum of the scale salary plus all the additional pays.", multi="contract_data",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['job_id','other_payment_ids','state'], 10),
                                                     'hr.job': (_get_job, ['position_id'], 10),
                                                     'df.hr.position': (_get_position_employees, ['salarial_group_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id','reference_contract_deleted'], 10),
                                                    }),

        'profession_id': fields.function(_get_base_profession, string='Profession', type='many2one', relation="df.hr.employee.profession", help='Base profession of the employee.'),
        'status': fields.function(_get_status, string='Status', type='selection', selection=STATUS, store=STATUS_STORE),
        'antiquity': fields.function(_get_antiquity, type='float', string="Antiquity", help="Years of work in the company.",
                                              store={
                                                     'hr.contract': (_get_contract_employees, ['state', 'date_start', 'date_end', 'type_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted', 'contract_id', 'contract_ids'], 10),
                                                    }),
        'available_job_ids': fields.function(_get_available_job_ids, type='char', method=True),
        'selected_concept_ids': fields.function(_get_selected_concept_ids, type='char', method=True),
         #Related Fields
        'job_id': fields.related('contract_id', 'job_id', type='many2one',relation="hr.job", string="Job", store=True),
        'working_schedule_id': fields.related('contract_id', 'working_hours', type='many2one', relation="resource.calendar", string="Working Schedule",store=True),
        'other_payment_ids': fields.related('contract_id','other_payment_ids', type="many2many", relation = 'df.hr.contract.other.payment', string = 'Other Payments'),
        'is_training': fields.related('position_id', 'is_training', type='boolean', string="Is Training"),
        'work_time_daily': fields.related('contract_id', 'work_time_daily', type='char', string="Worked Hours Daily", readonly=True),
        'work_time_month': fields.related('contract_id', 'work_time_month', type='char', string="Worked Hours Monthly(Average)", readonly=True),
        'work_day_month': fields.related('contract_id', 'work_day_month', type='char', string="Worked Days Monthly(Average)", readonly=True),
        'is_by_resolution': fields.related('contract_id','position_id', 'is_by_resolution', type='boolean', string="By Resolution", readonly=True),
        'struct_id': fields.related('contract_id','method_pay', string='Method Pay', type="selection", selection = df_hr_contract.METHOD_PAY),
        'schedule_pay': fields.related('contract_id','schedule_pay', string='Scheduled Pay', type="selection",selection= df_hr_contract.SCHEDULE_PAY),

        #New Fields Added
        'reference_contract_deleted': fields.boolean('Reference contract deleted'),
        'overpassed_medic_exam_date': fields.date('Overpassed Medic Exam Date'),
        'movement_ids':fields.one2many('df.hr.payroll.movement', 'employee_id', 'Payroll Movements'),
        'profession_ids': fields.one2many('df.hr.employee.profession', 'employee_id', 'Professions'),
        'family_ids': fields.one2many('df.hr.employee.kinship', 'employee_id', 'Family'),
        'award_ids': fields.one2many('df.hr.employee.award', 'employee_id', 'Award'),
        'outward_voyage_ids': fields.one2many('df.hr.employee.outward.voyage', 'employee_id', 'Outward Voyage'),
        'blood_type': fields.selection([('o+', 'O+'), ('a+', 'A+'), ('b+', 'B+'), ('ab+', 'AB+'), ('o-', 'O-'), ('a-', 'A-'), ('b-', 'B-'), ('ab-', 'AB-')], "Blood Type"),
        'chronic_disease': fields.many2many('df.hr.classifier.chronic.disease', 'df_hr_employee_chronic_disease', 'employee_id', 'chronic_disease_id', 'Chronic Disease'),
        'allergic': fields.many2many('df.hr.classifier.allergic', 'df_hr_employee_allergic', 'employee_id', 'allergic_id', 'Allergic To'),
        #Military Info
        'militar_mov_ids': fields.one2many('df.hr.employee.militar.movilization', 'employee_id', 'Military Movilizations'),
        'defense_location':fields.many2one('df.hr.classifier.military.location', 'Defense Location'),
        'last_update_location': fields.date('Last update of militar location'),
        'defense_situation': fields.char('Defense Situation', size=128),
        'defense_indispensable': fields.boolean('Indispensable'),

        'political_aff_ids':fields.many2many('df.hr.classifier.political.affiliation', 'df_hr_employee_political_affiliation', 'employee_id', 'political_aff_id', 'Political Affiliations'),
        'academic_category':fields.many2one('df.hr.classifier.academic.category', 'Academic Category'),
        'status_changed': fields.boolean('Status Changed'),
        'working_trajectory_ids': fields.one2many('df.hr.employee.working.trajectory', 'employee_id', 'Working Trajectory'),
        'language_ids': fields.one2many('df.hr.employee.language', 'employee_id', 'Languages'),
        'clothing_item_ids': fields.one2many('df.hr.employee.clothing.item', 'employee_id', 'Clothing Items'),
        'my_scholarly_level_id': fields.many2one('df.hr.classifier.scholarly.level', 'Scholarly Level'),
        #overwrite integer to float
        'vehicle_distance': fields.float('Home-Work Distance', help="In kilometers."),
        'type_workforce': fields.many2one('df.hr.classifier.workforce.type',"Workforce Type"),
        'direct_production':fields.boolean('Direct production'),
        #Penallizations
        'penalization_ids': fields.one2many('df.hr.employee.penalization', 'employee_id', 'Penalizations'),

        'social_service_start_date':fields.date('Social Service Start Date'),
        'social_service_end_date':fields.date('Social Service End Date'),
    }

    _defaults = {
                 'active':False,
                 'status':'not_hired',
                }

    def onchange_values(self, cr, uid, ids, job_id, other_payment_ids, context=None):
        """ Updates some fields at view when user changes the job or other payments
        :return: dict of values
        """
        if job_id:
            other_payment_obj = self.pool.get('df.hr.contract.other.payment')
            job = self.pool.get('hr.job').browse(cr, uid, job_id, context=context)
            scale_salary = job.position_id.salarial_group_id.salary
            basic_salary = scale_salary
            total_salary = 0.0
            other_pays = 0.0
            concept_ids = []
            if other_payment_ids:
                selected_pay_concept_ids = []
                payments = other_payment_ids[0][2]
                for pay in other_payment_obj.browse(cr, uid, payments):
                    if pay.include_basic:
                       basic_salary += pay.amount
                    other_pays += pay.amount
                    if pay.code and pay.code == '1': #MAESTRIA
                        concept_ids += other_payment_obj.search(cr,uid,[('code','=','2')]) # DOCTORADO
                    elif pay.code and pay.code == '2': #DOCTORADO
                        concept_ids += other_payment_obj.search(cr,uid,[('code','=','1')]) # MAESTRIA
                ### modified by irabaza
                    selected_pay_concept_ids.append(pay.concept_id.id)
                if selected_pay_concept_ids:
                    p_ids = other_payment_obj.search(cr, uid, [])
                    for p in other_payment_obj.browse(cr, uid, p_ids):
                        if p.concept_id.id in selected_pay_concept_ids:
                            concept_ids.append(p.id)

            total_salary = scale_salary + other_pays
            return {'value':{
                             'position_id': job.position_id.id if job.position_id else False,
                             'department_id': job.department_id.id if job.department_id else False,
                             'scale_salary': scale_salary,
                             'basic_salary':basic_salary,
                             'total_salary':total_salary,
                             'salarial_group_id': job.position_id.salarial_group_id.id if job.position_id and job.position_id.salarial_group_id else False,
                             'occupational_cat_id': job.occupational_cat_id.id if job.occupational_cat_id else False,
                             'scholarly_level_id': job.position_id.scholarly_level_id.id if job.position_id and job.position_id.scholarly_level_id else False,
                             'selected_concept_ids':str(concept_ids),
                            }
                   }
        return False

    def on_change_medical_exam_date(self, cr, uid, ids, medic_exam, context=None):
        """ Updates the field 'overpassed_medic_exam_date' at view when user changes medical exam date """
        date_medic_exam = datetime.datetime.strptime(medic_exam, '%Y-%m-%d')
        date_overpassed = date_medic_exam.replace(year=date_medic_exam.year + 1)
        date_overpassed = datetime.datetime.strptime(str(date_overpassed.date()), "%Y-%m-%d").strftime(tools.DEFAULT_SERVER_DATE_FORMAT)
        return {'value':{'overpassed_medic_exam_date':date_overpassed}}

    def fields_view_get(self, cr, uid, view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        """ Override original method for changing the string of field schedule_pay
        :see: For params see function ``fields_view_get`` in orm.py
        """
        if context is None:
            context = {}
        result = super(hr_employee, self).fields_view_get(cr, uid, view_id = view_id, view_type = view_type, context=context, toolbar=toolbar, submenu=submenu)
        if context and 'lang' in context and context['lang'].startswith('es_') and \
           'fields' in result and 'schedule_pay' in result['fields']:
            result['fields']['schedule_pay']['string'] = "Frecuencia de pago"
        return result

    def unlink(self, cr, uid, ids, context=None):
        """ Sets to false active field of the resource """
        self.write(cr,uid,ids,{'active':False},context)
        for id in ids:
            resource_id = self.read(cr,uid,id,['resource_id'])['resource_id']
            if resource_id:
                self.pool.get('resource.resource').write(cr,uid,resource_id[0],{'active':False},context)
        return False

    def create(self, cr, uid, vals, context=None):
        """ Adding a new key indicating that a new employee have been created """
        NEW_EMP['new_emp'] = True
        return super(hr_employee, self).create(cr, uid,vals,context)

    def write(self, cr, uid, ids,vals, context=None):
        """ Updating the dictionary with the employee changes """
        values = {}
        if 'job_id' in vals:
            values['job_id'] = vals.pop('job_id')
        if 'other_payment_ids' in vals:
            values['other_payment_ids'] = vals.pop('other_payment_ids')
        if values:
            values['id'] = ids[0]
            EMP_CHANGED[ids[0]] = values
        return super(hr_employee, self).write(cr, uid, ids, vals, context)

    def save_data_employee(self, cr, uid,ids,context=None):
        """ Save all the employee data and launch a wizard for contract or for a payroll movement """
        if NEW_EMP.keys():
           NEW_EMP.clear()
           if self.read(cr,uid,ids,['status'])['status'] != 'hired':
               if not context:
                   context = {}
               context['default_wzd_mode'] = True
               context['default_employee_id'] = ids
               context['default_show_name_wzd'] = False
               models_data = self.pool.get('ir.model.data')
               form_view = models_data.get_object_reference(cr, uid, 'df_hr', 'df_hr_contract_view_form')
               return {
                      'name':_("Employee's contract"),
                      'context':context,
                      'view_type': 'form',
                      'view_mode': 'form',
                      'res_model': 'hr.contract',
                      'view_id': form_view[1],
                      'type': 'ir.actions.act_window',
                      'target': 'new',
               }
        if EMP_CHANGED.keys():
            employee = {}
            for key in EMP_CHANGED.keys():
                employee = EMP_CHANGED.pop(key)
            if employee:
                if not context:
                    context = {}
                emp_id = employee['id']
                emp = self.pool.get('hr.employee').browse(cr,uid,emp_id)
                job = None
                job_change = False
                if 'job_id' in employee:
                    job_change = True
                    job = self.pool.get('hr.job').browse(cr,uid,employee['job_id'])
                else:
                    job = self.browse(cr,uid,emp_id).job_id
                #Storing data of movement
                job_name = self.pool.get('hr.job').name_get(cr,uid,[job.id])[0][1]
                context.update({'default_employee_id': ids})
                context.update({'default_contract_id': emp.contract_id.id})
                context.update({'default_job_id': job_name})
                context.update({'default_position_id':  job.position_id.name})
                context.update({'default_department_id': job.department_id.name})
                context.update({'default_dep_id': job.department_id.id})
                context.update({'default_occupational_cat_id': job.occupational_cat_id.name})
                context.update({'default_salarial_group_id': job.position_id.salarial_group_id.name})

                concept_ids = []
                other_payment_change = False
                basic_pays = 0.0
                total_pays = 0.0
                if 'other_payment_ids' in employee:
                    other_payment_change = True
                    c_ids = []
                    for record in employee['other_payment_ids']:
                        for conc_id in record[2]:
                            payment = self.pool.get('df.hr.contract.other.payment').browse(cr,uid,conc_id)
                            if payment.include_basic:
                                basic_pays += payment.amount
                            total_pays += payment.amount
                            # Validating that there are no repeated concepts for the same employee.
                            if payment.concept_id.id in c_ids:
                                raise osv.except_osv(_('Error'), _("You can not add equals pays concepts to an employee!"))
                            c_ids.append(payment.concept_id.id)
                            ###
                            concept_ids.append(conc_id)
                else:
                    for concept in emp.contract_id.other_payment_ids:
                        concept_ids.append(concept.id)

                scale_salary = job.position_id.salarial_group_id.salary
                context.update({'default_salary_scale': scale_salary})
                context.update({'default_basic_salary': emp.contract_id.basic_salary if not other_payment_change else scale_salary + basic_pays})
                context.update({'default_total_salary': emp.contract_id.total_salary if not other_payment_change else scale_salary + total_pays})

                context.update({'default_contract_type': emp.contract_id.type_id.name})
                movement_type_id = None
                movement_motive_id = None
                if other_payment_change:
                    movement_type_id = self.pool.get('df.hr.classifier.payroll.movement.type').search(cr, uid, [('code', '=', '7')])[0]
                    movement_motive_id = self.pool.get('df.hr.classifier.payroll.movement.motive').search(cr, uid, [('code', '=', '1')])[0]
                other_pays = []
                for o in self.pool.get('df.hr.contract.other.payment').browse(cr,uid,concept_ids):
                    payroll_mov_ids = self.pool.get('df.hr.payroll.movement.other.payment').search(cr,uid,[('concept_id','=',o.concept_id.id),('amount','=',o.amount)],context = context)
                    if not payroll_mov_ids:
                        other_pays.append(self.pool.get('df.hr.payroll.movement.other.payment').create(cr, uid, {'concept_id':o.concept_id.id, 'amount':o.amount}, context=context))
                    else:
                        other_pays += payroll_mov_ids
                context.update({'default_other_payment_ids': other_pays})

                if job_change:
                    if job.position_id.id != emp.job_id.position_id.id:
                        movement_type_id = self.pool.get('df.hr.classifier.payroll.movement.type').search(cr, uid, [('code', '=', '5')])[0]
                        movement_motive_id = self.pool.get('df.hr.classifier.payroll.movement.motive').search(cr, uid, [('code', '=', '1')])[0]
                    if job.department_id.id != emp.job_id.department_id.id:
                        movement_type_id = self.pool.get('df.hr.classifier.payroll.movement.type').search(cr, uid, [('code', '=', '6')])[0]
                        movement_motive_id = self.pool.get('df.hr.classifier.payroll.movement.motive').search(cr, uid, [('code', '=', '1')])[0]

                context.update({'default_type_id': movement_type_id})
                context.update({'default_motive_id': movement_motive_id})

                context.update({'default_date': time.strftime("%Y-%m-%d")})
                context.update({'default_show_btn': False})
                context.update({'default_working_hours_id': emp.working_schedule_id.name})
                context.update({'default_method_pay': emp.contract_id.method_pay})
                context.update({'default_schedule_pay': emp.contract_id.schedule_pay})
                context.update({'default_work_time_daily': emp.contract_id.work_time_daily})
                context.update({'default_work_time_month': emp.contract_id.work_time_month})
                context.update({'default_work_day_month': emp.contract_id.work_day_month})

                #Values through context
                context.update({'job':  job.id if job_change else None})
                context.update({'old_job': emp.job_id.id})
                context.update({'type_contract': emp.contract_id.type_id.id})
                context.update({'other_payment': concept_ids if other_payment_change else None})
                context.update({'salary_scale': job.position_id.salarial_group_id.salary if job_change else None})
                context.update({'employee_form': True})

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
        return  {'type': 'ir.actions.act_window_close'}

    def _check_base_title(self, cr, uid, ids, context = None):
        """ Checks that user must select only one profession as base """
        emp = self.browse(cr, uid, ids[0], context=None)
        if emp.profession_ids:
            return self.pool.get('df.hr.employee.profession').search(cr, uid, [('employee_id', '=', emp.id), ('base_title', '=', True)],context=context, count=True) == 1
        return True

    _constraints = [
                      (_check_base_title, 'Select one profession as base', []),
                   ]

    def _get_hired_employees(self, cr, uid, ids):
        """ This function returns all the employees hired
        :return: a list with hired employees
        :rtype: list
        """
        return self.search(cr, uid, [('status', 'not in', ['not_hired', 'in_hiring'])])

    def _is_hired_date(self, cr, uid, employee_id , date, context=None):
        """  This function returns if the employee has an active contract in a specific period of time
        :param employee_id: ID of the employee
        :param start_date: start date of the rank
        :param end_date: end date of the rank
        :return: True if the employee was hired
        :rtype: boolean
        """
        contracts = self.pool.get('hr.contract').search(cr, uid, [('employee_id', '=', employee_id), ('state', '=', 'approved')], context=context)
        date_ = datetime.datetime.strptime(str(date), '%Y-%m-%d').date()
        for obj in self.pool.get('hr.contract').browse(cr,uid,contracts):
            if obj.type_id.code == '1':
                date_start = datetime.datetime.strptime(obj.date_start, '%Y-%m-%d').date()
                if date_start <= date_:
                   return True
            else:
                date_start = datetime.datetime.strptime(obj.date_start, '%Y-%m-%d').date()
                date_end = datetime.datetime.strptime(obj.date_end, '%Y-%m-%d').date()
                if date_start <= date_ and date_ <= date_end:
                   return True

        list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', employee_id), ('date', '<=', date)], order="date desc, contract_id desc", limit=1, context = context)
        if list_ids:
            date = self.pool.get('df.hr.payroll.movement').read(cr, uid, list_ids[0], ['date'])['date']
            contract_id = self.pool.get('df.hr.payroll.movement').read(cr, uid, list_ids[0], ['contract_id'])['contract_id'][0]
            list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', employee_id), ('date', '=', date), ('contract_id', '=', contract_id)], context = context)
            for id in list_ids:
                type_id = self.pool.get('df.hr.payroll.movement').read(cr, uid, id, ['type_id'])['type_id'][0]
                code = self.pool.get('df.hr.classifier.payroll.movement.type').read(cr, uid, type_id, ['code'])['code']
                if code == '2':
                    return False
            return True
        return False

    def _is_hired_period(self,cr,uid,employee_id, start_date, end_date, context=None):
        ''' This function returns if the employee has an active contract in a specific period of time
           :param employee_id: ID of the employee
           :param start_date: start date of the rank
           :param end_date: end date of the rank
           :returns: True if the employee was hired
           :rtype: boolean
        '''
        list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', employee_id), ('date', '>', str(start_date)), ('date', '<=', str(end_date))], limit=1, context = context)
        if list_ids: return True
        hired = True
        list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', employee_id), ('date', '<=', str(start_date))], order="date desc, contract_id desc", limit=1, context = context)
        if list_ids:
            date = self.pool.get('df.hr.payroll.movement').read(cr, uid, list_ids[0], ['date'])['date']
            contract_id = self.pool.get('df.hr.payroll.movement').read(cr, uid, list_ids[0], ['contract_id'])['contract_id'][0]
            list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', employee_id), ('date', '=', date), ('contract_id', '=', contract_id)], context = context)
            for id in list_ids:
                type_id = self.pool.get('df.hr.payroll.movement').read(cr, uid, id, ['type_id'])['type_id'][0]
                code = self.pool.get('df.hr.classifier.payroll.movement.type').read(cr, uid, type_id, ['code'])['code']
                if code == '2':
                    return False
            return True
        return False

    def _all_contracts_in_period(self, cr, uid, employee_id , start_date, end_date, context=None):
        '''This function returns all the contracts for an employee in a specific period of time
           :param employee_id: ID of the employee
           :param start_date: start date of the rank
           :param end_date: end date of the rank
           :returns: a list of contracts id
           :rtype: list
        '''
        contracts = []
        cr.execute("select distinct movement.contract_id from df_hr_payroll_movement movement,df_hr_classifier_payroll_movement_type motive \
                    where movement.type_id = motive.id and (motive.code='1' or motive.code='2') and movement.employee_id = %s and \
                    movement.date > %s and movement.date <= %s",(str(employee_id),str(start_date),str(end_date)))
        fetchall = cr.fetchall()
        contracts = [value[0] for value in fetchall]
        if not contracts:
            cr.execute("select query.contract_id from (select movement.contract_id,movement.date,motive.code \
                        from df_hr_payroll_movement movement,df_hr_classifier_payroll_movement_type motive \
                        where movement.type_id = motive.id and (motive.code='1' or motive.code='2') and \
                        movement.employee_id = %s and movement.date <= %s \
                        order by movement.contract_id desc, movement.date desc, motive.code desc limit 1) as query \
                        where query.code = '1'",(str(employee_id),str(start_date)))
            contract_id = cr.fetchone()
            if contract_id:
                contracts.append(contract_id[0])
        return contracts

    def _get_subordinates_first_level(self, cr, uid, ids, context=None):
        """ Returns a list of employee ID
        :param ids: list of employee ID for knowing theirs subordinates
        :return: list of employee ID that have as parent one of the specified in ids param
        """
        subordinates = []
        for id in ids:
            subordinates += self.search(cr, uid, [('parent_id', '=', id)])
        return subordinates

    def _get_subordinate_employees(self, cr, uid, ids, context=None):
        """ Returns a list of employee ID subordinates at any level
        :param ids: list of employee ID for knowing theirs subordinates
        :return: list of employee ID that have as parent one of the specified in ids param
        """
        subordinates = []
        if not context:
            context = {}
        if 'level' not in context:
            context['level'] = 0
        for id in ids:
            if context['level'] != 0:
                subordinates.append(id)
            list_ids = self.search(cr, uid, [('parent_id', '=', id)])
            if list_ids:
                subordinates += list_ids
                context['level'] = 1
                for emp_id in list_ids:
                    subordinates += self._get_subordinate_employees(cr, uid, [emp_id], context) or []
        return subordinates

    def _get_subordinate_employees_current_user(self, cr, uid, ids=None, context=None):
        """ Returns a list of employee ID subordinates to the current user at any level """
        subordinates = []
        list_ids = self.search(cr, uid, [('user_id', '=', uid)])
        if list_ids:
            subordinates += list_ids
            subordinates += self._get_subordinate_employees(cr, uid, list_ids, context) or []
        return subordinates

    def _get_subordinates_first_level_current_user(self, cr, uid, ids=None, context=None):
        """ Returns a list of employee ID subordinates to the current user at first level """
        subordinates = []
        list_ids = self.search(cr, uid, [('user_id', '=', uid)])
        if list_ids:
            subordinates += list_ids
            subordinates += self._get_subordinates_first_level(cr, uid, list_ids, context) or []
        return subordinates

    def hire_employee(self, cr, uid, ids, context=None):
        """ Shows the contract form for hiring the employee """
        obj = self.browse(cr,uid,ids[0])
        if obj.identification_id and self.pool.get('hr.employee').search(cr,uid,[('id','not in',ids),('identification_id','=',obj.identification_id),('active','=',True)],context=context):
           raise osv.except_osv('Error', _("There is another employee with the same id number. The id number must be unique per employee."))
        if not context:
            context = {}
        context['default_wzd_mode'] = True
        context['default_employee_id'] = ids[0]
        context['default_show_name_wzd'] = False
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr', 'df_hr_contract_view_form')
        return {
                  'name':_("Employee's contract"),
                  'context':context,
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'hr.contract',
                  'view_id': form_view[1],
                  'type': 'ir.actions.act_window',
                  'target': 'new',
              }

    def confirm_current_contract(self, cr, uid, ids, context=None):
        """ Shows the contract form for approval """
        obj = self.browse(cr,uid,ids[0])
        if not context:
           context = {}
        cr.execute("select c.id from hr_contract c where c.state = 'confirm' and c.employee_id = %s", (str(ids[0]),))
        result = cr.fetchone()
        if result:
            contract_data = self.pool.get('hr.contract').read(cr,uid,result[0],[])
            for key in contract_data.keys():
                if isinstance(contract_data[key],tuple):
                    context['default_' + str(key)] = contract_data[key][0]
                else:
                    context['default_' + str(key)] = contract_data[key]
            models_data = self.pool.get('ir.model.data')
            model_data_ids = models_data.search(cr,uid,[('model','=','ir.ui.view'),('name','=','df_hr_contract_view_form')])
            resource_id = models_data.read(cr, uid, model_data_ids, fields=['res_id'])[0]['res_id']
            return {
                      'name':_("Employee's contract"),
                      'context':context,
                      'view_type': 'form',
                      'view_mode': 'form',
                      'res_model': 'hr.contract',
                      'views': [(resource_id,'form')],
                      'target': 'new',
                      'type': 'ir.actions.act_window',
                   }

    def remove_historial(self, cr, uid,*args):
        """ Deleting employees and resources """
        cr.execute("select e.id from hr_employee e where e.active = FALSE and e.resource_id not in \
                    (select r.id from resource_resource r where r.user_id='1')")
        employee_ids = cr.fetchall()
        for employee_id in employee_ids:
            resource_id = self.read(cr,uid,employee_id[0],['resource_id'])['resource_id'] if self.read(cr,uid,employee_id[0],['resource_id']) else False
            if resource_id:
                cr.execute("delete from resource_resource r where r.id = %s",(resource_id[0],))
        cr.execute("delete from hr_employee e where e.active = FALSE and e.resource_id not in \
                    (select r.id from resource_resource r where r.user_id='1')")
        return True

    def delete_employee(self, cr, uid,ids,context=None):
        """ Deleting employees and resources and show the employee historical wizard """
        for id in ids:
            resource_id = self.read(cr,uid,id,['resource_id'])['resource_id'] if self.read(cr,uid,id,['resource_id']) else False
            if resource_id:
                cr.execute("delete from resource_resource r where r.id = %s",(resource_id[0],))
            cr.execute("delete from hr_employee e where e.id = %s",(str(id),))
        action = self.pool.get('ir.actions.act_window').for_xml_id(cr, uid, "df_hr", "df_hr_employee_historial_action")
        action['name']=_('Employees Historial')
        return action

    def create_new_employee(self, cr, uid,*args):
        """ Launch a wizard to create a new employee """
        context = {}
        user = self.pool.get('res.users').browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        return  {
                    'name': _('New Employee Info'),
                    'context': {},
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'df.hr.employee.new.wzd',
                    'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr', 'df_hr_employee_new_wzd_view_form')[1],
                    'target':'new',
                }

hr_employee()

class resource_resource(osv.osv):
    _inherit = "resource.resource"

    def _check_unique_code(self, cr, uid, ids, context=None):
        """ Checks code must be unique """
        resource = self.browse(cr, uid, ids[0], context=context)
        if resource.code:
            count = self.search(cr, uid, [('code', '=', resource.code), ('company_id', '=', resource.company_id.id), ('resource_type', '=', resource.resource_type), ('id', '!=', resource.id)], context=None, count=True)
            if count == 0:
                return True
            else:
                if resource.resource_type == 'user':
                    raise osv.except_osv('Error', _("There is another employee with the same code.The employee's code must be unique!"))
                return False
        return True

    _constraints = [
                        (_check_unique_code, 'The code must be unique per type for each company!',
                            ['code'])
       ]

resource_resource()

class res_users(osv.osv):
    _inherit = "res.users"

    def authenticate(self, db, login, password, user_agent_env):
        """ Checking the status of the employee """
        uid = super(res_users,self).authenticate(db,login,password,user_agent_env)
        if uid:
            cr = pooler.get_db(db).cursor()
            if self.pool.get('res.users').current_user_belong_to_group(cr, uid,['base.group_hr_user','base.group_hr_manager']):
                emp_ids = self.pool.get('hr.employee').search(cr,uid,[('status','not in',('not_hired','in_hiring'))],context = None)
                for id in emp_ids:
                   status_changed = self.pool.get('hr.employee').read(cr,uid,id,['status_changed'],context = None)['status_changed']
                   self.pool.get('hr.employee').write(cr,uid,[id],{'status_changed':not status_changed},context = None)
            cr.close()
        return uid

res_users()
