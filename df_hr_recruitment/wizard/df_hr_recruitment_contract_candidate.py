#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_recruitment module
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public Licensed
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
import base64
import os
import random
import time
import tools
import netsvc

from osv import osv, fields
from tools.translate import _
from datetime import datetime, timedelta


class df_hr_recruitment_contract_applicant_wzd(osv.osv_memory):
    """ Wizard to manage when an applicant is hired. """
    _name = 'df.hr.recruitment.contract.applicant.wzd'
    _description = 'Contract applicants wizard.'

    def _get_employees_ids(self, cr, uid, ids=None, field_name=None, args=None, context=None):
        """ Returns contracts employee IDs """
        return self.pool.get('hr.contract')._get_employees_ids(cr, uid, ids, field_name, args, context)

    def _get_has_trial_period(self, cr, uid, ids=None, field_name=None, args=None, context=None):
        """ Returns False by default indicating that have not trial period """
        return  dict.fromkeys(ids, False)

    def _set_has_trial_period(self, cr, uid, ids, name, value, arg, context=None):
        return  True

    def _get_image(self, cr, uid, context=None):
        """ Obtains an image """
        path = os.path.join('df_hr', 'images', 'contract.jpeg')
        image_file = file_data = tools.file_open(path, 'rb')
        try:
            file_data = image_file.read()
            return base64.encodestring(file_data)
        finally:
            image_file.close()

    def _get_image_fn(self, cr, uid, ids, name, args, context=None):
        """ Returns a dict of values containing ID=>image """
        image = self._get_image(cr, uid, context)
        return dict.fromkeys(ids, image)

    def _function_get_salary(self, cr, uid, ids, field_name=None, args=None, context=None):
        """ Obtains some fields related to the salary. Returns a dict of values """
        res = {}
        for contract in self.browse(cr, uid, ids, context=context):
            res[contract.id] = {'wage':None,'basic_salary':None, 'total_salary':None}
            wage = 0.0
            if contract.job_id and contract.job_id.position_id.salarial_group_id:
                wage = contract.job_id.position_id.salarial_group_id.salary
            basic_pays = 0.0
            other_pays = 0.0
            if contract.other_payment_ids:
                for pay in contract.other_payment_ids:
                    if pay.include_basic:
                        basic_pays += pay.amount
                    other_pays += pay.amount
            res[contract.id]['wage'] = wage
            res[contract.id]['basic_salary'] = wage + basic_pays
            res[contract.id]['total_salary'] = wage + other_pays
        return res

    def _get_job_info(self, cr, uid, ids, field_name, args, context=None):
        """ Obtains some fields related to the job. Returns a dict of values """
        res = {}
        for contract in self.browse(cr, uid, ids, context=context):
            res[contract.id] = {}
            res[contract.id]['position_id'] = contract.job_id.position_id.id  if contract.job_id and contract.job_id.position_id else None
            res[contract.id]['department_id'] = contract.department_id.id  if contract.department_id else None
            res[contract.id]['general_job_function_ids'] = [funtion.id for funtion in contract.job_id.position_id.general_job_function_ids] if contract.job_id and contract.job_id.position_id.general_job_function_ids else None
            res[contract.id]['specific_job_function_ids'] = str([funtion.id for funtion in contract.job_id.specific_job_function_ids]) if contract.job_id and contract.job_id.specific_job_function_ids else None
            res[contract.id]['specific_contract_function_ids'] = [funtion.id for funtion in contract.job_id.specific_job_function_ids] if contract.job_id and contract.job_id.specific_job_function_ids else None
        return res

    _columns = {
        'candidate_id': fields.many2one('hr.applicant', 'Applicant'),
        'employee_id': fields.many2one('hr.employee', 'Employee', ondelete='cascade'),
        'working_hour_id': fields.many2one('resource.calendar', 'Working Schedule'),
        'job_id': fields.many2one('hr.job', 'Job'),
        'workstation_id': fields.many2one('df.hr.workstation', 'Workstation'),
        'position_id': fields.function(_get_job_info, string='Position', type='many2one', relation="df.hr.position", readonly=True, multi="job_id"),
        'department_id': fields.related('employee_id', 'department_id', type='many2one', relation='hr.department', string="Department", readonly=True),
        'scholarly_level_id': fields.related('job_id', 'position_id', 'scholarly_level_id', type='many2one', relation='df.hr.classifier.scholarly.level', string="Scholarly Level", readonly=True),
        'occupational_cat_id': fields.related('job_id', 'position_id', 'salarial_group_id', 'occupational_cat_id', type='many2one', relation='df.hr.classifier.occupational.category', string="Occupational Category", readonly=True),
        'salarial_group': fields.related('job_id', 'position_id', 'salarial_group_id', 'name', type='char', string="Salary Group", readonly=True),
        'general_job_function_ids': fields.function(_get_job_info, string='General Functions', type='many2many', relation="df.hr.general.job.function", readonly=True, multi="job_id"),
        'specific_job_function_ids': fields.function(_get_job_info, string='Specific Functions', type='char', readonly=True, multi="job_id"),
        'specific_contract_function_ids': fields.many2many('df.hr.specific.job.function', 'df_hr_contract_specific_function', 'contract_id', 'function_id', 'Specific Functions', domain="[('id','in',eval(specific_job_function_ids))]"),
        'wage': fields.function(_function_get_salary, string='Scale Salary', type='float', help="Scale Salary of the employee", multi="_salary"),
        'basic_salary': fields.function(_function_get_salary, string='Basic Salary', type='float', help="Basic Salary of the employee", multi="_salary"),
        'total_salary': fields.function(_function_get_salary, string='Total Salary', type='float', help="Total Salary of the employee", multi="_salary"),

        'reference_contract': fields.boolean('Reference Contract', help="Determine if this contract is the reference contract for the employee."),
        'type_id': fields.many2one('hr.contract.type', 'Contract Type'),
        'contract_type': fields.related('type_id', 'code', type='char', string="Contract Type", readonly=True, store=True),
        'other_payment_ids': fields.many2many('df.hr.contract.other.payment', 'df_hr_employee_contract', 'relation_id', 'other_payment_id', 'Other Payments', help="Other payments or bounties of the employee"),
        'work_time_daily':fields.float('Worked Hours Daily'),
        'work_time_month':fields.float('Worked Hours Monthly'),
        'work_day_month':fields.integer('Worked Days Monthly'),
        'date_start': fields.date('Start Date'),
        'date_end': fields.date('End Date'),
        'trial_date_start': fields.date('Start Date Trial'),
        'trial_date_end': fields.date('End Date Trial'),
        'approved_by': fields.many2one('hr.employee', "Approved By"),
        'fcnt_approved_by': fields.function(_get_employees_ids, type='char', method=True),
        'has_trial_period': fields.function(_get_has_trial_period, fnct_inv=_set_has_trial_period, type='boolean', method=True, string='Has Trial Period'),
        'config_logo': fields.function(_get_image_fn, string='Image', type='binary'),
    }

    def _get_default_contract_type(self, cr, uid, context=None):
         """ Returns an 'hr.contract.type' ID with the default type """
         contract = self.pool.get('hr.contract.type')
         ids = contract.search(cr, uid, ['|', ('name', '=', 'Fijo'), ('code', '=', '1')])
         return ids[0] if ids else None

    def _get_default_employee(self, cr, uid, context=None):
         """ Returns default employee"""
         return  context['employee_id'] if context and 'employee_id' in context else None


    _defaults = {
        'employee_id' : _get_default_employee,
        'config_logo': _get_image,
        'fcnt_approved_by': lambda self, cr, uid, context: self._get_employees_ids(cr, uid, None, None, None, context),
        'approved_by':lambda self, cr, uid, context:self.pool.get('hr.contract')._get_default_contract_responsible(cr, uid, context),
        'reference_contract':True,
        'type_id':_get_default_contract_type,
        'trial_date_start': lambda * a: time.strftime("%Y-%m-%d"),
        'date_start': lambda * a: time.strftime("%Y-%m-%d"),
        'work_time_daily':lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_time_daily'])['work_time_daily'] ,
        'work_time_month':lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_time_month'])['work_time_month'] ,
        'work_day_month': lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_day_amount'])['work_day_amount'],

    }

    def on_change_job(self, cr, uid, ids, job_id, other_payment_ids, context=None):
        """ Executes on_change_job method of 'hr.contract' model """
        return self.pool.get('hr.contract').on_change_job(cr, uid, ids, job_id, other_payment_ids, context)

    def on_change_other_payments(self, cr, uid, ids, job_id, other_payment_ids, context=None):
        """ Executes on_change_other_payments method of 'hr.contract' model """
        return self.pool.get('hr.contract').on_change_other_payments(cr, uid, ids, job_id, other_payment_ids, context)

    def on_change_contract_type(self, cr, uid, ids, type, date_start, trial_date_start, job_id, context=None):
        """ Executes on_change_contract_type method of 'hr.contract' model """
        return self.pool.get('hr.contract').on_change_contract_type(cr, uid, ids, type, date_start, trial_date_start, job_id, context)

    def register_contract(self, cr, uid, ids, field_names, context=None):
        """ Creates and confirms the contract """
        candidate_pool = self.pool.get('hr.applicant')
        candidate_id = field_names["default_candidate_id"]
        candidate = candidate_pool.browse(cr, uid, candidate_id, context)
        employee_pool = self.pool.get('hr.employee')
        id=self.pool.get('res.users')._get_company(cr, uid, context)
        code_length = self.pool.get('res.company').read(cr, uid, id,['code_length'], context)['code_length']

        employee_id = employee_pool.create(cr, uid,
                    {'name': candidate.partner_name,
                     'last_name1':candidate.last_name,
                     'identification_id':candidate.id_number,
                     'code':candidate.id_number[-code_length:],
                     'gender': 'male' if candidate.sex == 'm' else 'female'}, context=context)

        fields = ['employee_id', 'type_id', 'job_id', 'working_hour_id', 'work_time_daily', 'work_time_month', 'work_day_month'
              'reference_contract', 'other_payment_ids', 'start_date', 'end_date', 'start_date_trial', 'end_date_trial',
              'approved_by','workstation_id','specific_contract_function_ids']

        vals = self.read(cr, uid, ids, fields)[0]
        vals.pop('id')
        vals['employee_id'] = employee_id
        vals['working_hours'] = vals.pop('working_hour_id')[0]
        vals['workstation_id'] = vals.pop('workstation_id')[0] if vals['workstation_id'] else False
        vals['type_id'] = vals.pop('type_id')[0]
        vals['job_id'] = vals.pop('job_id')[0]
        vals['approved_by'] = vals.pop('approved_by')[0]
        other_payment_ids = vals.pop('other_payment_ids')
        specific_contract_function_ids = vals.pop('specific_contract_function_ids')
        id = self.pool.get('hr.contract').create(cr, uid, vals, context)
        vals={}
        vals['other_payment_ids'] = [(4,other) for other in other_payment_ids]
        vals['specific_contract_function_ids'] = [(4,other) for other in specific_contract_function_ids]
        self.pool.get('hr.contract').write(cr, uid, [id],vals,context)

        candidate_pool.write(cr, uid, candidate_id, {'state': 'done', }, context=context)

        wf_service = netsvc.LocalService("workflow")
        return wf_service.trg_validate(uid, 'hr.contract', id, 'confirm', cr)

df_hr_recruitment_contract_applicant_wzd()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
