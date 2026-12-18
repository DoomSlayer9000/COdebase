# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
from tools.translate import _
import re
from datetime import datetime
import time
from df_hr_base import df_hr_job

SALARY_GROUP_CHANGED = {}

class df_hr_salarial_group(osv.osv):
    """ Class that inherits from class of salarial groups to change normal behavior """
    _inherit = "df.hr.salarial.group"

    def write(self, cr, uid, ids, vals, context=None):
        """ Override original method to store at SALARY_GROUP_CHANGED dictionary some fields of salarial group
        :see: For params see function ``write`` in orm.py
        """
        if context and 'saving_group' not in context:
            pos_ids = self.pool.get('df.hr.position').search(cr, uid, [('salarial_group_id', '=', ids[0])], context = context)
            if pos_ids:
                job_ids = self.pool.get('hr.job').search(cr, uid, [('position_id', 'in', pos_ids)], context = context)
                if job_ids:
                    emp_ids = self.pool.get('hr.employee').search(cr, uid, [('job_id', 'in', job_ids)],context = context)
                    if emp_ids:
                        values = {}
                        if 'group' in vals:
                            values['group'] = vals.pop('group')
                        if 'salary' in vals:
                            values['salary'] = vals.pop('salary')
                        if 'occupational_cat_ids' in vals:
                            values['occupational_cat_ids'] = vals.pop('occupational_cat_ids')
                        if values:
                            values['id'] = ids[0]
                            values['emp_ids'] = emp_ids
                            SALARY_GROUP_CHANGED[ids[0]] = values
        return super(df_hr_salarial_group,self).write(cr,uid,ids,vals,context = context)

    def save_group(self, cr, uid, ids, context=None):
        ''' This function shows the wizard of the payroll movement if some changes have be made in salary group data
           :returns: a dictionary with an ir.actions.act_window for redirect
           :rtype: dict
        '''
        salary_group = {}
        for key in SALARY_GROUP_CHANGED.keys():
            salary_group = SALARY_GROUP_CHANGED.pop(key)
        if salary_group:
            if not context:
                context = {}
            emp_ids = salary_group.pop('emp_ids')
            context['salary_group_info'] = salary_group
            return show_payroll_movement(self,cr,uid,emp_ids, context = context)
        return {'type': 'ir.actions.act_window_close'}

df_hr_salarial_group()

POSITION_CHANGED = {}

class df_hr_position(osv.osv):
    """ Class that inherits from class of positions to change normal behavior """
    _inherit = "df.hr.position"
    
    def write(self, cr, uid, ids, vals, context=None):
        """ Override original method to store at POSITION_CHANGED dictionary some fields of positions that will be modified
        :see: For params see function ``write`` in orm.py
        """
        if context and 'saving_position' not in context:
            job_ids = self.pool.get('hr.job').search(cr, uid, [('position_id', 'in', ids)], context = context)
            if job_ids:
                emp_ids = self.pool.get('hr.employee').search(cr, uid, [('job_id', 'in', job_ids)],context = context)
                if emp_ids:
                    values = {}
                    if 'name' in vals:
                        values['name'] = vals.pop('name')
                    if 'salarial_group_id' in vals:
                        values['salarial_group_id'] = vals.pop('salarial_group_id')
                    if 'scholarly_level_id' in vals:
                        values['scholarly_level_id'] = vals.pop('scholarly_level_id')
                    if 'company_id' in vals:
                        values['company_id'] = vals.pop('company_id')
                    if values:
                        values['id'] = ids[0]
                        values['emp_ids'] = emp_ids
                        POSITION_CHANGED[ids[0]] = values
        return super(df_hr_position,self).write(cr,uid,ids,vals,context = context)

    def save_position(self, cr, uid, ids, context=None):
        ''' This function shows the wizard of the payroll movement if some changes have be made in job position data
           :returns: a dictionary with an ir.actions.act_window for redirect
           :rtype: dict
        '''
        position = {}
        for key in POSITION_CHANGED.keys():
            position = POSITION_CHANGED.pop(key)
        if position:
            if not context:
                context = {}
            emp_ids = position.pop('emp_ids')
            context['position_info'] = position
            return show_payroll_movement(self,cr,uid,emp_ids, context = context)
        return {'type': 'ir.actions.act_window_close'}

    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to deny removing positions that are been used
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove positions that are been used in other articles
        """
        for id in ids:
            if self.pool.get('df.hr.employee.article.position').search(cr,uid,[('position_id','=',id)],context=context):
                raise osv.except_osv(_("Error"),_("The position %s can't be deleted because is used in other articles. Try deleting the articles first.") % str(self.browse(cr,uid,id).name))
        return super(df_hr_position,self).unlink(cr, uid, ids, context = context)

df_hr_position()

JOB_CHANGED = {}

class hr_job(osv.osv):
    """Employee job"""

    _inherit = "hr.job"

    def _get_contract_data(self, cr, uid, ids, name=None, args=None, context=None):
        """ Returns a dictionary with all fields related to the contract
        :return: dict of values
        """
        res = {}
        contract_obj = self.pool.get('hr.contract')
        for job in self.browse(cr, uid, ids, context=context):
            res[job.id] = {'state':None, 'no_occupied_job':0,'no_vacancy_job':0, 'employee_ids':[]}
            #Searching for permanent contracts
            cont_permanent_ids = contract_obj.search(cr, uid, [('job_id', '=', job.id), ('state', '=', 'approved')])
            emp_permanent_ids = []
            if cont_permanent_ids:
                for record in contract_obj.read(cr, uid, cont_permanent_ids, ['employee_id']):
                    emp_permanent_ids.append(record['employee_id'][0])
            res[job.id]['employee_ids'] = emp_permanent_ids
            res[job.id]['no_occupied_job'] = len(emp_permanent_ids)
            if job.position_id.is_training:
                res[job.id]['no_vacancy_job'] = 0
                res[job.id]['state'] = 'vacancy'
            else:
                res[job.id]['no_vacancy_job'] = int(job.no_approved_job - len(emp_permanent_ids)) if (job.no_approved_job - len(emp_permanent_ids)) >= 0 else 0
                res[job.id]['state'] = 'occupied' if len(emp_permanent_ids) >= job.no_approved_job else 'vacancy'
        return res

    def _get_contract_changes(self, cr, uid, ids, context=None):
        """ Return a list of jobs """
        job_ids = []
        for record in self.read(cr, uid, ids, ['job_id']):
            if record['job_id']:
                job_ids.append(record['job_id'][0])
        return job_ids

    _columns = {
        'employee_ids':fields.function(_get_contract_data, string='Employees', type='one2many', relation="hr.employee", multi="_data"),
        'state': fields.function(_get_contract_data, string='State', type='selection', selection=df_hr_job.STATES,
                                  store={
                                           'hr.contract': (_get_contract_changes, ['employee_id', 'job_id', 'state', 'type'], 10),
                                           'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job', 'state_changed'], 10),
                                         }, multi="_data"),
        'no_occupied_job': fields.function(_get_contract_data, type='integer', string='Occupied', help='Number of occupied position in the company',
                                            store={
                                                   'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                                   'hr.contract': (_get_contract_changes, ['employee_id', 'job_id', 'state', 'type'], 10),
                                                   }, multi='_data'),
        'no_vacancy_job': fields.function(_get_contract_data, type='integer', string="Vacancy", help='Number of vacancy position in the company',
                                            store={
                                                   'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                                   'hr.contract': (_get_contract_changes, ['employee_id', 'job_id', 'state', 'type'], 10),
                                                  }, multi='_data'),
    }

    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to deny removing jobs that are being used
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove jobs that are being used by a contract
        """
        for id in ids:
            if self.pool.get('hr.contract').search(cr,uid,[('job_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The job can't be deleted because is used in a contract. Try deleting the contract first."))
        return super(hr_job,self).unlink(cr, uid, ids, context = context)

    def write(self, cr, uid, ids, vals, context=None):
        """ Override original method to store at JOB_CHANGED dictionary some fields of current row
        """
        if context and 'saving_job' not in context:
            emp_ids = self.pool.get('hr.employee').search(cr, uid, [('job_id', 'in', ids)],context = context)
            if emp_ids:
                values = {}
                if 'position_id' in vals:
                    values['position_id'] = vals.pop('position_id')
                if 'department_id' in vals:
                    values['department_id'] = vals.pop('department_id')
                if 'occupational_cat_id' in vals:
                    values['occupational_cat_id'] = vals.pop('occupational_cat_id')
                if 'company_id' in vals:
                    values['company_id'] = vals.pop('company_id')
                if values:
                    values['id'] = ids[0]
                    values['emp_ids'] = emp_ids
                    JOB_CHANGED[ids[0]] = values
        return super(hr_job,self).write(cr,uid,ids,vals,context = context)

    def save_job(self, cr, uid, ids, context=None):
        ''' This function shows the wizard of the payroll movement if some changes have be made in job data
           :returns: a dictionary with an ir.actions.act_window for redirect
           :rtype: dict
        '''
        job = {}
        for key in JOB_CHANGED.keys():
            job = JOB_CHANGED.pop(key)
        if job:
            if not context:
                context = {}
            emp_ids = job.pop('emp_ids')
            context['job_info'] = job
            return show_payroll_movement(self,cr,uid,emp_ids, context = context)
        return {'type': 'ir.actions.act_window_close'}

hr_job()

DEPARTMENT_CHANGED = {}
class hr_department(osv.osv):
    _inherit = "hr.department"

    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to deny removing departments that are being used by other employees
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove departments that are being used by other employees
        """
        if self.pool.get('hr.employee').search(cr,uid,[('department_id','in',ids)]):
            raise osv.except_osv(_("Error"),_("The department can't be deleted because is used by other employees."))
        return super(hr_department,self).unlink(cr, uid, ids, context = context)

    def write(self, cr, uid, ids, vals, context=None):
        """ Override original method to store at DEPARTMENT_CHANGED dictionary some fields of current row
        """
        if context and 'saving_dept' not in context:
            emp_ids = self.pool.get('hr.employee').search(cr, uid, [('department_id', 'in', ids)],context = context)
            if emp_ids:
                values = {}
                if 'name' in vals:
                    values['name'] = vals.pop('name')
                if 'parent_id' in vals:
                    values['parent_id'] = vals.pop('parent_id')
                if 'company_id' in vals:
                    values['company_id'] = vals.pop('company_id')
                if values:
                    values['id'] = ids[0]
                    values['emp_ids'] = emp_ids
                    DEPARTMENT_CHANGED[ids[0]] = values
        return super(hr_department,self).write(cr,uid,ids,vals,context = context)

    def save_department(self, cr, uid, ids, context=None):
        ''' This function shows the wizard of the payroll movement if some changes have be made in department data
           :returns: a dictionary with an ir.actions.act_window for redirect
           :rtype: dict
        '''
        department = {}
        for key in DEPARTMENT_CHANGED.keys():
            department = DEPARTMENT_CHANGED.pop(key)
        if department:
            if not context:
                context = {}
            emp_ids = department.pop('emp_ids')
            context['department_info'] = department
            return show_payroll_movement(self,cr,uid,emp_ids, context = context)
        return {'type': 'ir.actions.act_window_close'}

hr_department()

class df_hr_payroll_movement_emp_wzd(osv.osv_memory):
    """ Wizard for creation of the payroll movement """

    _name = 'df.hr.payroll.movement.emp.wzd'
    _columns = {
         'employee_ids': fields.dummy(string='Employees', relation='hr.employee', type='one2many', readonly="1"),
         'type_id': fields.many2one('df.hr.classifier.payroll.movement.type', 'Type'),
         'motive_id': fields.many2one('df.hr.classifier.payroll.movement.motive', 'Motive'),
         'date': fields.date('Date', required=True),
    }

    def get_default_type(self, cr, uid, context=None):
        """ Returns default payroll movement type ID"""
        ids = self.pool.get('df.hr.classifier.payroll.movement.type').search(cr, uid, [('code', '=', '5')])
        return ids[0] if ids else None

    def get_default_motive(self, cr, uid, context=None):
        """ Returns default payroll movement type ID """
        ids = self.pool.get('df.hr.classifier.payroll.movement.motive').search(cr, uid, [('code', '=', '1')])
        return ids[0] if ids else None

    _defaults = {
                 'date': time.strftime("%Y-%m-%d"),
                 'type_id': get_default_type,
                 'motive_id': get_default_motive,
                }

    def save_payroll_movement(self, cr, uid, ids, context=None):
        ''' This function saves data of the payroll movement
           :returns: a dictionary with an ir.actions.act_window for redirect
           :rtype: dict
        '''
        if not context:
            context = {}
        salary_group = False
        position = False
        job = False
        department = False
        if context and 'salary_group_info' in context:
            salary_group = True
            salary_group_info = context.pop('salary_group_info')
            salary_group_id = salary_group_info.pop('id')
            context['saving_group'] = True
            self.pool.get('df.hr.salarial.group').write(cr, uid, [salary_group_id],salary_group_info,context = context)
        if context and 'position_info' in context:
            position = True
            position_info = context.pop('position_info')
            position_id = position_info.pop('id')
            context['saving_position'] = True
            self.pool.get('df.hr.position').write(cr, uid, [position_id], position_info, context = context)
        if context and 'job_info' in context:
            job = True
            job_info = context.pop('job_info')
            job_id = job_info.pop('id')
            context['saving_job'] = True
            self.pool.get('hr.job').write(cr, uid, [job_id], job_info, context = context)
        if context and 'department_info' in context:
            department = True
            department_info = context.pop('department_info')
            department_id = department_info.pop('id')
            context['saving_dept'] = True
            self.pool.get('hr.department').write(cr, uid, [department_id], department_info, context = context)
        for obj in self.browse(cr, uid, ids):
            for emp_obj in context['emp_ids']:
                emp = self.pool.get('hr.employee').browse(cr, uid, emp_obj[1])
                vals = {}
                vals['employee_id'] = emp.id
                vals['contract_id'] = emp.contract_id.id
                vals['work_time_daily'] = emp.contract_id.work_time_daily
                vals['work_time_month'] = emp.contract_id.work_time_month
                vals['work_day_month'] = emp.contract_id.work_day_month
                vals['date'] = obj.date
                vals['type_id'] = obj.type_id.id
                vals['motive_id'] = obj.motive_id.id
                vals['job_id'] = self.pool.get('hr.job').name_get(cr,uid,[emp.contract_id.job_id.id])[0][1]
                vals['position_id'] = emp.position_id.name
                vals['department_id'] = emp.department_id.name
                vals['dep_id'] = emp.department_id.id
                vals['working_hours_id'] = emp.contract_id.working_hours.name
                vals['salary_scale'] = emp.contract_id.wage
                vals['basic_salary'] = emp.contract_id.basic_salary
                vals['total_salary'] = emp.contract_id.total_salary
                vals['salarial_group_id'] = emp.job_id.position_id.salarial_group_id.name
                vals['occupational_cat_id'] = emp.job_id.occupational_cat_id.name
                vals['method_pay'] = emp.contract_id.method_pay
                vals['schedule_pay'] = emp.contract_id.schedule_pay
                vals['contract_type'] = emp.contract_id.type_id.name
                movement_id = self.pool.get('df.hr.payroll.movement').create(cr, uid, vals, context=context)
        action = {'type': 'ir.actions.act_window_close'}
        if salary_group:
            action = {
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.hr.salarial.group',
                'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_salarial_group_view_tree')[1],
                'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_salarial_group_item_menu')[1]
            }
        elif position:
            action = {
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.hr.position',
                'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_position_view_tree')[1],
                'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_comp_position_item_menu')[1]
            }
        elif job:
            action = {
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'hr.job',
                'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_base_job_view_tree')[1],
                'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_company_job_item_menu')[1]
            }
        elif department:
            action = {
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'hr.department',
                'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'view_department_tree_inherit')[1],
                'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'menu_left_df_department')[1]
            }
        return action

df_hr_payroll_movement_emp_wzd()

def show_payroll_movement(self, cr,uid,emp_ids, context=None):
    ''' This function shows the wizard of the payroll movement
       :returns: a dictionary with an ir.actions.act_window for redirect
       :rtype: dict
    '''
    if not context:
        context = {}
    context.update({'default_employee_ids': emp_ids})
    models_data = self.pool.get('ir.model.data')
    # Get form view
    form_view = models_data.get_object_reference(cr, uid, 'df_hr', 'df_hr_payroll_movement_emp_wzd_form')
    return  {
                'name': _('Payroll Movement'),
                'context':context,
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.hr.payroll.movement.emp.wzd',
                'view_id': False,
                'views': [(form_view and form_view[1] or False, 'form')],
                'type': 'ir.actions.act_window',
                'target': 'new',
            }
