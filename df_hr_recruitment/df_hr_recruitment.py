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
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
'''
@author: Desoft Hlg
'''
from osv import fields, osv
from tools.translate import _
import time
from datetime import datetime, timedelta
from crm import crm
import tools
import collections
import binascii
import tools
from tools.translate import _
from crm import wizard
from df_hr_base.df_hr_utils import _check_unique

wizard.mail_compose_message.SUPPORTED_MODELS.append('hr.applicant')

import re
CALL_STATES = [ ('draft', 'New'),
                ('open', 'In Progress'),
                ('cancel', 'Cancelled'),
                ('done', 'Closed'),
                ]
MSG_CALL_NEWen = _("You cannot delete a call which is not in New state!")
MSG_CALL_NEWes = _("Solo las convocatorias Nuevas pueden eliminarse.")

class df_hr_recruitment_source(osv.osv):
    """ Class that manages the recruitment sources """

    _name = "df.hr.recruitment.source"
    _description = 'Recruitment source'
    _columns = {
            'name':fields.char('source', size=64, required=True, readonly=False),
            'email':fields.char('Source e-mail', size=64, required=False, readonly=False),
            'type':fields.selection([
                        ('internal', 'Internal'),
                        ('external', 'External'),
                    ] , 'Type', select=True, readonly=False),
               }

    _constraints = [
        (_check_unique, _('Recruitment source name must be unique!'), ['name'])
    ]

    _sql_constraints = [('df_hr_recruitment_source_name_uniq', 'unique(name)', _('Recruitment source name must be unique!'))]


df_hr_recruitment_source()

class df_hr_recruitment_doc(osv.osv):
    """ Manages the list of documents to deliver """
    _name = "df.hr.recruitment.doc"
    _description = 'Documents'
    _columns = {
            'name':fields.char('Document', size=64, required=True, select=True),
            'call_ids':fields.many2many('df.hr.recruitment.call', 'df_hr_recruitment_call_doc_rel', 'doc_id', 'call_id', 'Label'),
                }
    
    _constraints = [
        (_check_unique, 'The Document must be unique!', ['name'])
    ]
    
    _sql_constraints = [
        ('df_hr_recruitment_doc_name_unique', 'unique(name)', 'The Document must be unique!'),
    ]
df_hr_recruitment_doc()


class df_hr_recruitment_call(osv.osv):
    ''' This class manages call for candidates '''
    _name = 'df.hr.recruitment.call'
    _description = 'Call for candidates'
#    _inherit = ['mail.thread']

    _columns = {
        'name':fields.char('Name', size=128, required=True, readonly=False),
        'job_id': fields.many2one('hr.job', 'Job offered', required=True, ondelete='cascade'),
        'number': fields.integer('Cuantity', help='Cuantity of offered jobs.'),
        #TODO : import time required to get currect datetime
        'start_date': fields.date('Start date'),
        #TODO : import time required to get currect datetime
        'end_date': fields.date('End date'),
        'general_functions': fields.text('General functions'),
        'specific_functions': fields.text('Specific functions'),
        'knowledge_requirements': fields.text('Knowledge Requirements'),
        'state':fields.selection(CALL_STATES, 'State', select=True, readonly=False),
        'doc_ids':fields.many2many('df.hr.recruitment.doc', 'df_hr_recruitment_call_doc_rel', 'call_id', 'doc_id', 'Documents', help='List of Documents to deliver.'),

        'position_id': fields.related('job_id', 'position_id', type='many2one', relation='df.hr.position', string='Position'),
        'department_id': fields.related('job_id', 'department_id', type='many2one', relation='hr.department', string='Department'),
        'physical_requirement_ids': fields.related('job_id', 'position_id','physical_requirement_ids', type='many2many', relation='df.hr.physical.requirement', string='Physical requirement'),
        'general_job_function_ids': fields.related('job_id', 'position_id', 'general_job_function_ids', type='many2many', relation='df.hr.general.job.function', string='General function'),
        'specific_job_function_ids': fields.related('job_id', 'specific_job_function_ids', type='many2many', relation='df.hr.specific.job.function', string='Specific function'),

        'salarial_group_id': fields.related('position_id', 'salarial_group_id', type='many2one', relation='df.hr.salarial.group', string='Salarial group'),
        'occupational_cat_id': fields.related('job_id', 'occupational_cat_id', type='many2one', relation='df.hr.classifier.occupational.category', string='Occupational category'),
        'salary': fields.related('salarial_group_id', 'salary', type='float', string='Salary'),

        'job_description': fields.related('job_id', 'description', type='text', string='Job description'),
        'profile_id': fields.related('job_id','position_id','profile_id', type='many2one', relation='df.hr.skill.profile', string='Profile'),

        'knowledge_ids': fields.related('job_id','position_id','profile_id','knowledge_ids', type='one2many', relation='df.hr.knowledge.profile', string='Knowledge'),
    }

    _defaults = {
                   'state':'draft' ,
                   'number':1,
                   'start_date':lambda * a: time.strftime('%Y-%m-%d'),
                }

    def unlink(self, cr, uid, ids, context=None):
        """ Override method unlink to deny removing calls in any state
        different to 'draft'
        """
        for call in self.browse(cr, uid, ids, context=context):
            if call.state <> 'draft':
                if context['lang'] == 'es_ES':
                    raise osv.except_osv(_('Error!'), MSG_CALL_NEWes)
                else:
                    raise osv.except_osv(_('Error!'), MSG_CALL_NEWen)
        return super(df_hr_recruitment_call, self).unlink(cr, uid, ids, context)

    def onchange_job(self, cr, uid, ids, job, context=None):
        """ Updates several fields depending of the job in the view when
        job field is changed
        @param job: Job selected in the view
        @return: Dictionary of values
        """
        result = {}
        if job:
            job_obj = self.pool.get('hr.job')
            job = job_obj.browse(cr, uid, job, context=context)
            if context['lang'] == 'es_ES':
                result['name'] = _('Se oferta: ') + job.position_id.name
            else:
                result['name'] = _('Offered: ') + self.pool.get('hr.job').name_get(cr,uid,[job.id])[0][1]
            result['position_id'] = job.position_id.id if job.position_id else None
            result['department_id'] = job.department_id.id if job.department_id else None
            result['job_description'] = job.description
            result['profile_id'] = job.position_id.profile_id.id if job.position_id.profile_id else None
            gen_fun = []
            for fun in job.position_id.general_job_function_ids:
                gen_fun.append(fun.id)

            result['general_job_function_ids'] = gen_fun
            spc_fun = []
            for fun in job.specific_job_function_ids:
                spc_fun.append(fun.id)
            result['specific_job_function_ids'] = spc_fun
            phy_req = []
            for fun in job.position_id.physical_requirement_ids:
                phy_req.append(fun.id)
            result['physical_requirement_ids'] = phy_req

            position = self.pool.get('df.hr.position').browse(cr, uid, result['position_id'], context=context)
            if position.salarial_group_id.id:
                result['salarial_group_id'] = position.salarial_group_id.id
                result['occupational_cat_id'] = job.occupational_cat_id.id
                result['salary'] = position.salarial_group_id.salary

            if result['profile_id']:
                profile = self.pool.get('df.hr.skill.profile').browse(cr, uid, result['profile_id'], context=context)
                prof_know = []
                for fun in profile.knowledge_ids:
                    prof_know.append(fun.id)
                result['knowledge_ids'] = prof_know

            return {'value': result}
        return {'value': {'name': False}}

    def case_in_progress(self, cr, uid, ids, context=None):
        """ Change state to 'open' to calls whose ID is in ids param """
        self.write(cr, uid, ids, {'state': 'open' }, context=context)
        for (id, name) in self.name_get(cr, uid, ids):
            message = _("The call '%s' has been set 'in progress'.") % name
#            self.log(cr, uid, id, message)
        return True

    def case_cancel(self, cr, uid, ids, context=None):
        """ Cancels calls whose ID is in ids param """
        self.write(cr, uid, ids, {'state': 'cancel', }, context=context)
        for (id, name) in self.name_get(cr, uid, ids):
            message = _("The call '%s' has been set 'Cancel'.") % name
#            self.log(cr, uid, id, message)
        return True

    def case_closed(self, cr, uid, ids, context=None):
        """ Sets state to 'done to calls whose ID is in ids param '"""
        self.write(cr, uid, ids, {'state': 'done', }, context=context)
        for (id, name) in self.name_get(cr, uid, ids):
            message = _("The call '%s' has been set 'Closed'.") % name
#            self.log(cr, uid, id, message)
        return True

    def _check_fecha(self, cr, uid, ids,context=None):
        """ Validates that start date must be lower than end date """
        call = self.read(cr, uid, ids[0], ['start_date', 'end_date'])
        if call['start_date']:
                if call['start_date'] < time.strftime('%Y-%m-%d'):
                    return False

        if call['end_date']:
            if call['start_date'] > call['end_date']:
                return False
        return True

    _constraints = [(_check_fecha, _('Error! The start-date must be lower than the call end-date.'), ['end_date'])]

df_hr_recruitment_call()

#===============================================================================
#     HR_APPLICANT
#===============================================================================

class hr_applicant(osv.osv):
    """ This class inherits from original applicants class of OpenERP.
    Redefines some fields and functions according to our solution.
    """
    _inherit = 'hr.applicant'
    # Do not touch _name it must be same as _inherit by default
    #_name = 'hr.applicant'

    def _get_department_info(self, cr, uid, ids, field_name = None, args = None, context=None):
        """ Returns a dictionary of values containing the department id of every
        applicant
        """
        res = {}
        for a in self.browse(cr, uid, ids, context=context):
            res[a.id] = a.job_id.department_id.id if a.job_id and a.job_id.department_id else None
        return res

    def _get_department(self, cr, uid, ids, context=None):
        """ Return a list of hr.applicant IDs whose department ID is in ids param"""
        job_ids = self.pool.get('hr.job').search(cr, uid, [('department_id', 'in', ids)],context = context)
        return self.pool.get('hr.applicant').search(cr, uid, [('job_id', 'in', job_ids)],context = context)

    _columns = {
            'call_id':fields.many2one('df.hr.recruitment.call', 'Call'),
            'id_number':fields.char('Identification No', size=11, required=True, readonly=False),
            'sex':fields.selection([('f', 'Female'),
                                   ('m', 'Male'), ], 'Sex', select=True),
            'applicant_address_id': fields.many2one('res.partner.address', 'Partner Contact'),
            'last_name':fields.char('Last name', size=64, required=True, readonly=False),
            'last_name2':fields.char('Second name', size=64, required=True, readonly=False),
            'age': fields.integer('Age'),
            'work_experience':fields.boolean('Work experience', required=False, help="Work experience in the position he has occupied interest."),
            'recl_source_id':fields.many2one('df.hr.recruitment.source', 'Source', required=False),
            'title_id':fields.many2one('df.hr.classifier.academic.title', 'Title', required=False),
            #DELIVERY DOCUMENTS
            'doc_ids':fields.one2many('df.hr.recruitment.doc.candidate', 'applicant_id', 'Docs', required=False),
#            'doc_state': fields.function(_doc_state, type='selection', selection=[('ok', 'Ok'), ('present', 'Present')], string='Document state'),
            #ADDRESS FIELDS
             'street': fields.related('partner_address_id', 'street', type='char', string='Street', store=True),
             'street2': fields.related('partner_address_id', 'street2', type='char', string='Street 2', store=True),
             'street3': fields.related('partner_address_id', 'street3', type='char', string='Street 3', store=True),
             'number': fields.related('partner_address_id', 'number', string='Number', type="char", store=True, size=128),
             'zip': fields.related('partner_address_id', 'zip', type='char', string='Zip', store=True),
             'fax': fields.related('partner_address_id', 'fax', type='char', string='Fax', store=True),
             'city': fields.related('partner_address_id', 'city', type='char', string='Location', store=True),
             'state_id': fields.related('partner_address_id', 'state_id', type='many2one',
                                        relation='res.country.state',
                                        domain="[('country_id','=',country_id)]",
                                        string='State', store=True),
            'municipality_id': fields.related('partner_address_id', 'municipality_id', type='many2one',
                                        relation='df.municipality',
                                        domain="[('state_id','=',state_id)]",
                                        string='Municipality', store=True),
            'country_id': fields.related('partner_address_id', 'country_id', type='many2one',
                                         relation='res.country',
                                         string='Country', store=True),
#            'job_id': fields.related('call_id', 'job_id', type='many2one',
#                                        relation='hr.job',
#                                        string='Applied Job', readonly=True,
#                                        store={
#                                                  'df.hr.recruitment.call': (lambda self, cr, uid, ids, c=None: self.pool.get('hr.applicant').search(cr, uid, [('call_id.id', 'in', ids)]), ['id'], 10),
#                                                  'hr.applicant': (lambda self, cr, uid, ids, c=None: ids, ['call_id', ], 10),
#                                               }),
            'department_id': fields.function(_get_department_info, string='Department', type='many2one', relation="hr.department",
                                  store={
                                           'hr.applicant': (lambda self, cr, uid, ids, c=None: ids, ['job_id',], 10),
                                           'hr.job': (_get_department, ['department_id'], 10),
                                        }),
            # For being used in multi-company environment
            'company_id': fields.related('job_id','company_id', type='many2one', relation="res.company", string="Company", store=True),
    }

    def onchange_call(self, cr, uid, ids, call, context=None):
        """ Returns a dictionary of values with the job_id field when the
        call is changed at view. This updates job_id field in the view """
        result = {}
        if call:
            call_obj = self.pool.get('df.hr.recruitment.call')
            result['job_id'] = call_obj.browse(cr, uid, call, context=context).job_id.id
            return {'value': result}
        return {'value': {'job_id': False}}

    def onchange_id_number(self, cr, uid, ids, id_number, context=None):
        """ Updates fields related to current applicant when identification number
        is changed at view. Returns a dictionary of values with 'sex' and
        'age' fields.
        @param id_number: Identification number
        @return: Dictionary of values
        """
        res = {}
        if(id_number and len(id_number) == 11):
            res['sex'] = 'm' if not int(id_number[len(id_number) - 2]) % 2  else 'f'
            res['age'] = self.pool.get('hr.employee')._get_age_from_ci(id_number)

        return {'value': res}

    def name_get(self, cr, uid, ids, context=None):
        """ Overrides method name_get to obtain a full name for applicant"""
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.partner_name + ' ' + obj.last_name + ' ' + obj.last_name2 or False))
        return res

#    def create(self, cr, uid, vals, context=None):
#        #Delete column 'create_date' because openerp model duplicate it and = column error :).
#        del vals['create_date']
#        res = super(df_hr_applicant, self).create(cr, uid, vals, context=context)
#        return res
#
    def hire_candidate(self, cr, uid, ids, context=None):
        """ Launch an wizard in order to hire the candidate """
        candidate = self.browse(cr, uid, ids[0], context)
        applicant_info = {}
        applicant_info['id'] = candidate.id
        applicant_info['active'] = False
        applicant_info['gender'] = 'male' if candidate.sex == 'm' else 'female'
        applicant_info['name'] = candidate.partner_name,
        applicant_info['last_name1'] = candidate.last_name,
        applicant_info['last_name2'] = candidate.last_name2,
        applicant_info['identification_id'] = candidate.id_number

        context['applicant_info'] = applicant_info
        context['default_wzd_mode'] = True
        context['default_show_name_wzd'] = True
        context['default_employee_full_name'] = candidate.partner_name + ' ' + candidate.last_name + ' ' + candidate.last_name2

        context.update({'default_job_id': candidate.job_id.id})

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

hr_applicant()

class df_hr_recruitment_doc_candidate(osv.osv):
    """ Stores all applicants that have been delivered their documents"""
    _name = 'df.hr.recruitment.doc.candidate'
    _columns = {
            'applicant_id':fields.many2one('hr.applicant', 'Applicant', required=False),
            'name':fields.many2one('df.hr.recruitment.doc', 'Document', required=True),
            'verified':fields.boolean('Verified', required=False),
             }
df_hr_recruitment_doc_candidate()

class hr_contract(osv.osv):
    """ Inherits from original hr.contract to override some functions """
    _inherit = 'hr.contract'

    def _get_code_info(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Returns a dictionary of values containing the contract ID and a boolean field
        indicating if the company uses id card
        """
        res = {}
        use_id_card = self.pool.get('res.users').browse(cr,uid,uid).company_id.use_id_card
        for emp in self.browse(cr, uid, ids, context):
            res[emp.id] = use_id_card
        return res

    _columns = {
        'employee_code': fields.dummy(string="Employee's Code", type='char'),
        'employee_otherid': fields.dummy(string="Employee's Otherid", type='char'),
        'use_id_card': fields.function(_get_code_info, type='boolean', string='Code Info'),
    }

    def create(self, cr, uid, values, context=None):
        """ Overrides method create to validate when an applicant will be
        an employee. This happens when an applicant is hired.
        """
        if context and 'applicant_info' in context:
           applicant_info = context['applicant_info']
           cr.execute("select e.id from hr_employee e where e.active = True AND e.identification_id = %s",(applicant_info['identification_id'],))
           employee_ids = cr.fetchall()
           if employee_ids:
               raise osv.except_osv('Error', _("There is another employee with the same id number. The id number must be unique per employee."))
           code = values['employee_code']
           if code:
               applicant_info['code'] = code
               cr.execute("select e.id from hr_employee e,resource_resource r where e.resource_id = r.id AND e.active = True AND r.code = %s",(code,))
               employee_ids = cr.fetchall()
               if employee_ids:
                   raise osv.except_osv('Error', _("There is another employee with the same code. The code must be unique per employee."))
           otherid = values['employee_otherid']
           if otherid:
               applicant_info['otherid'] = otherid
               cr.execute("select e.id from hr_employee e where e.active = True AND e.otherid = %s",(otherid,))
               employee_ids = cr.fetchall()
               if employee_ids:
                   raise osv.except_osv('Error', _("There is another employee with the same id card. The id card must be unique per employee."))
           applicant_info.pop('id')
           applicant_info['name'] = applicant_info['name'][0]
           applicant_info['last_name1'] = applicant_info['last_name1'][0]
           applicant_info['last_name2'] = applicant_info['last_name2'][0]
           if 'employee_code' in values:
               values.pop('employee_code')
           if 'employee_otherid' in values:
               values.pop('employee_otherid')
           values['employee_id'] = self.pool.get('hr.employee').create(cr,uid,applicant_info,context = context)
           values['show_name_wzd'] = False
        return super(hr_contract, self).create(cr, uid, values, context)

hr_contract()

class df_hr_payroll_movement_wzd(osv.osv_memory):
    """ Inherits from wizard of payroll movements to redefine a function """
    _inherit = 'df.hr.payroll.movement.wzd'

    def approved_payroll_movement(self, cr, uid,ids, context=None):
        """ Changes state of applicant when payroll movement is executed
        by operations related to an applicant
        """
        result = super(df_hr_payroll_movement_wzd,self).approved_payroll_movement(cr,uid,ids,context = context)
        obj = self.browse(cr,uid,ids[0])
        if context and 'applicant_info' in context:
            applicant_id = context['applicant_info']['id']
            if obj.type_id.code == '1':
                self.pool.get('hr.applicant').write(cr, uid, [applicant_id], {'state': 'done'}, context=context)
                return result
        identification_id = obj.employee_id.identification_id
        applicant_ids = self.pool.get('hr.applicant').search(cr, uid, [('id_number','=',identification_id),(('state','!=','done'))],context = context)
        if applicant_ids and obj.type_id.code == '1':
            self.pool.get('hr.applicant').write(cr, uid,applicant_ids, {'state': 'done'}, context=context)
        return result

df_hr_payroll_movement_wzd()

