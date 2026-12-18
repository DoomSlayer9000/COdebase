#!/usr/bin/env python
#-*- coding: utf-8 -*-
'''
Created on 18/05/2012

@author: reynaldo
'''
from tools.translate import _
from osv import fields, osv, orm
from osv.orm import browse_record
import re
import os
from datetime import datetime, timedelta, date
import time
import openerp.tools as tools
from df_hr_utils import _check_unique

class res_company(osv.osv):
    """ Class that inherits from the original 'res.company' of OpenERP to
        add some fields to control human resources operations.
    """
    _inherit = "res.company"

    def _members_list(self, cr, uid, ids, field=None, arg=None, context=None):
        """ Function to obtain all employees of the company.
        result format: {id1: [id_employee1,id_employee2,...], id2: [id_employee1,id_employee2,...], ...}
        @return: Returns a dict with a list of employees per id
        """
        res = {}
        for idd in ids:
            cr.execute("select e.id from hr_employee e,resource_resource r where \
                        e.resource_id = r.id and r.company_id = %s",(str(idd),))
            emp_ids = map(lambda x: x[0], cr.fetchall())
            res[idd] = emp_ids
        return res

    _columns = {
                   'department_ids': fields.one2many('hr.department', 'company_id', 'Departments'),
                   'members_id': fields.function(_members_list, string='Employees', type='many2many', relation='hr.employee'),
                   'use_id_card':fields.boolean('Use Id Card'),
                   'code_equal_id_card':fields.boolean('Code and Id Card are Equals'),
                   'code_from_id_number':fields.boolean('Code from Identification Number'),
                   'code_length':fields.integer('Employee\'s Code Length', help="Numbers of digits of the Employee's Code."),
                   'id_card_length':fields.integer('Employee\'s Id Card Length', help="Numbers of digits of the Employee's Id Card."),
                   'company_type':fields.selection([('productive', 'Productive'), ('non_productive', 'Non Productive')], 'Company Type'),
                   'formula_p2_calculation':fields.selection([('aprob_ant', 'Previous approved'), ('aprob_cub', 'Approved cover')], 'Formula for calculation of P2 difference'),
                   'start_date':fields.date('Start Date'),
                }

    _defaults = {
              'company_type':'productive',
              'formula_p2_calculation':'aprob_ant',
              'use_id_card':False,
              'code_equal_id_card':False,
              'code_from_id_number':False,
              'code_length':3,
              'id_card_length':3,
              'start_date':lambda *a: time.strftime('%Y-01-01')
    }

    def write(self, cr, uid, ids, vals, context=None):
        """ Override function write to update employees codes whether
            specific fields that manage codes have been modified.
        """
        # modified by irabaza
        reads_length = self.read(cr, uid, ids[0], ['code_length','id_card_length'])
        code_length_old = reads_length['code_length']
        id_card_length_old = reads_length['id_card_length']

        if 'use_id_card' in vals and not vals['use_id_card']:
            vals['code_equal_id_card'] = False
            if 'id_card_length' in vals:
                del vals['id_card_length']
        result = super(res_company, self).write(cr, uid, ids, vals, context=context)

        current = self.browse(cr, uid, ids[0])
        employee_obj = self.pool.get('hr.employee')
        emp_ids = employee_obj.search(cr, uid, [])
        if current.code_from_id_number:
            code_length = current.code_length
            if current.code_equal_id_card:
                for emp in employee_obj.browse(cr, uid, emp_ids):
                    if emp.identification_id and len(emp.identification_id) >= code_length:
                        new_code = emp.identification_id[code_length*(-1):] or ''
                        employee_obj.write(cr, uid, [emp.id], { 'code': new_code, 'otherid': new_code}, context=context)
            else:
                if 'id_card_length' in vals:
                    id_card_length_new = vals['id_card_length']
                    for emp in employee_obj.browse(cr, uid, emp_ids):
                        new_code = emp.identification_id[code_length*(-1):] or ''
                        if id_card_length_new > id_card_length_old:
                            new_other_id = "0"*(id_card_length_new-id_card_length_old) + emp.otherid
                        else:
                            new_other_id = emp.otherid[id_card_length_new*(-1):] if emp.otherid else ''
                        employee_obj.write(cr, uid, [emp.id], { 'code': new_code, 'otherid': new_other_id}, context=context)
        elif current.code_equal_id_card:
            if "code_length" in vals:
                code_length_new = vals['code_length']
                for emp in employee_obj.browse(cr, uid, emp_ids):
                    if code_length_new > code_length_old:
                        new_code = "0"*(code_length_new-code_length_old) + emp.code
                    else:
                        new_code = emp.code[code_length_new*(-1):] if emp.code else ''
                    employee_obj.write(cr, uid, [emp.id], { 'code': new_code, 'otherid': new_code}, context=context)
            else:
                if 'code_equal_id_card' in vals and vals['code_equal_id_card']:
                    for emp in employee_obj.browse(cr, uid, emp_ids):
                        employee_obj.write(cr, uid, [emp.id], {'otherid': emp.code or ''}, context=context)
        else:
            if "code_length" in vals and 'id_card_length' in vals:
                code_length_new = vals['code_length']
                id_card_length_new = vals['id_card_length']
                for emp in employee_obj.browse(cr, uid, emp_ids):
                    if code_length_new > code_length_old:
                        new_code = "0"*(code_length_new-code_length_old) + emp.code
                    else:
                        new_code = emp.code[code_length_new*(-1):] if emp.code else ''
                    if id_card_length_new > id_card_length_old:
                        new_other_id = "0"*(id_card_length_new-id_card_length_old) + emp.otherid
                    else:
                        new_other_id = emp.otherid[id_card_length_new*(-1):] if emp.otherid else ''
                    employee_obj.write(cr, uid, [emp.id], { 'code': new_code, 'otherid': new_other_id }, context=context)
            elif "code_length" in vals:
                code_length_new = vals['code_length']
                for emp in employee_obj.browse(cr, uid, emp_ids):
                    if code_length_new > code_length_old:
                        new_code = "0"*(code_length_new-code_length_old) + emp.code
                    else:
                        new_code = emp.code[code_length_new*(-1):] if emp.code else ''
                    employee_obj.write(cr, uid, [emp.id], { 'code': new_code}, context=context)
            elif 'id_card_length' in vals:
                id_card_length_new = vals['id_card_length']
                for emp in employee_obj.browse(cr, uid, emp_ids):
                    if id_card_length_new > id_card_length_old:
                        new_other_id = "0"*(id_card_length_new-id_card_length_old) + emp.otherid
                    else:
                        new_other_id = emp.otherid[id_card_length_new*(-1):] if emp.otherid else ''
                    employee_obj.write(cr, uid, [emp.id], { 'otherid': new_other_id}, context=context)

        return result

    def onchange_use_id_card(self, cr, uid, ids, use_id_card, context=None):
        """ Function to update the view if the company uses ID card
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param use_id_card: if the company uses ID card or not
        @param context: optional context arguments, like lang, time zone
        @return: Returns a dict that contains value for 'code_equal_id_card' field.
        """
        if not use_id_card:
            return {'value':{'code_equal_id_card':use_id_card}}
        else:
            return {'value':{}}

    def onchange_code_equal_id_card(self, cr, uid, ids, code_equal_id_card, code_length, use_id_card,context=None):
        """ Function to update the view's fields
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param code_equal_id_card: if the code and Id card are equals
        @param code_length: employee's code length
        @param use_id_card: if the company uses ID card or not
        @param context: optional context arguments, like lang, time zone
        @return: Returns a dict that contains values for the fields.
        """
        if code_equal_id_card:
            return {'value':{'id_card_length':code_length,'use_id_card':True}}
        else:
            return {'value':{}}

    def onchange_code_length(self, cr, uid, ids, code_equal_id_card, code_length, context=None):
        """ Function to update the view's fields
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param code_equal_id_card: if the code and Id card are equals
        @param code_length: employee's code length
        @param context: optional context arguments, like lang, time zone
        @return: Returns a dict that contains values for the fields.
        """
        if code_equal_id_card:
            return {'value':{'id_card_length':code_length}}
        else:
            return {'value':{}}

    def onchange_id_card_length(self, cr, uid, ids, code_equal_id_card, id_card_length, context=None):
        """ Function to update the view's fields
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param code_equal_id_card: if the code and Id card are equals
        @param id_card_length: Numbers of digits of the Employee's Id Card
        @param context: optional context arguments, like lang, time zone
        @return: Returns a dict that contains values for the fields.
        """
        if code_equal_id_card:
            return {'value':{'code_length':id_card_length}}
        else:
            return {'value':{}}

    def _check_code_length(self, cr, uid, ids, context=None):
        """ Checks that code_length number belongs to the interval (0,11] """
        reads = self.read(cr, uid, ids, ['code_length'], None)
        for record in reads:
          if record['code_length'] > 11 or record['code_length'] <= 0:
              return False
        return True

    def _check_id_card_length(self, cr, uid, ids, context=None):
        """ Checks that id_card_length number belongs to the interval (0,7] """
        reads = self.read(cr, uid, ids, ['id_card_length','use_id_card'], None)
        for record in reads:
          if record['use_id_card'] and ( record['id_card_length'] > 7 or record['id_card_length'] <= 0):
              return False
        return True

    def _check_start_date(self, cr, uid, ids, context=None):
        """ Checks that 'start_date' must be greater than '1950-01-01'
        and lower than today's date """
        obj = self.browse(cr, uid, ids[0])
        result = True
        if obj.start_date:
            start_date = datetime.strptime(obj.start_date, '%Y-%m-%d')
            end_date = datetime.strptime('1950-01-01', '%Y-%m-%d')
            date_today = datetime.today()
            result = (start_date < date_today and start_date > end_date)
        return result

    _constraints = [
                      (_check_code_length, 'Value incorrect for the field: Code Length', []),
                      (_check_id_card_length, 'Value incorrect for the field: Id Card Length', []),
                      (_check_start_date, 'Value incorrect for the field: Start Date', []),
                   ]


    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'The code must be unique!'),
        ]

res_company()


class hr_department(osv.osv):
    """ Class that inherits from original class of OpenERP to add some fields
        to control human resources operations.
    """
    _name = "hr.department"
    _inherit = "hr.department"

    _columns = {
        'category_id':
            fields.many2one('df.hr.classifier.workforce.type', 'Workforce Type'),
        'employee_ids':
            fields.one2many('hr.employee', 'department_id', 'Employees'),
        'local_ids':
            fields.many2many('df.local', 'df_deparment_local_rel',
                             'department_id', 'resource_id', 'Locals'),
        'resource_ids':
            fields.one2many('df.resource', 'department_id',
                            'Resources'),
         }

    def _check_name(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('name','company_id'))

    _constraints = [
        (_check_name, 'Name must be unique per company!', ['name'])
    ]

    _sql_constraints = [
        ('name_departmentname_uniq', 'unique(name,company_id)',
         'The name must be unique per company!'), ]

    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to validate removing departments that have
        been used
        """
        for id in ids:
            if self.pool.get('hr.employee').search(cr,uid,[('department_id','=',id)],context=context):
                raise osv.except_osv(_("Error"),_("The department %s can't be deleted because is used by other employees. Try deleting the employees first.") % str(self.browse(cr,uid,id).name))
            if self.pool.get('hr.job').search(cr,uid,[('department_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The department %s can't be deleted because is used by other jobs. Try deleting the jobs first.") % str(self.browse(cr,uid,id).name))
        return super(hr_department,self).unlink(cr, uid, ids, context = context)


hr_department()

class df_local(osv.osv):
    """ Adds a list of department and a responsible to a local. """
    _inherit = "df.local"

    _columns = {
        'department_ids':fields.many2many('hr.department', 'df_deparment_local_rel', 'resource_id', 'department_id', 'Departments'),
        'responsible_id':fields.many2one('res.users', 'Responsible'),
        }

    def _dept_name_get_fnc(self, cr, uid, ids, prop, unknow_none, context=None):
        """ Return a dict containing {id: name,..}"""
        res = self.name_get(cr, uid, ids, context=context)
        return dict(res)

df_local()

class df_resource(osv.osv):
    """ Adds a department and a responsible to a resource. """
    _inherit = "df.resource"

    _columns = {
        'department_id':fields.many2one('hr.department', 'Department', ondelete='cascade'),
        'responsible_id':fields.many2one('hr.employee', 'Responsible'),
    }

df_resource()

class Country(osv.osv):
    """ Adds a default definition for 'address_format' field of a country. """
    _inherit = 'res.country'
    _defaults = {
        'address_format': None,
    }
Country()

class CountryState(osv.osv):
    """ Adds a default definition for 'country_id' field of a country state. """
    _inherit = 'res.country.state'
    _defaults = {
                 'country_id' : lambda self, cr, uid, context : context['country_id'] if context and 'country_id' in context else None,
                }
CountryState()

class df_municipality(osv.osv):
    """ Adds a default definition for 'state_id' field of a municipality. """
    _inherit = 'df.municipality'
    _defaults = {
                 'state_id' : lambda self, cr, uid, context : context['state_id'] if context and 'state_id' in context else None,
                }

df_municipality()

class res_users(osv.osv):
    """ Class that inherits from original class of OpenERP to add some validation
        when creating and modifying records, also includes some functions.
    """
    _inherit = 'res.users'

    def create(self, cr, uid, vals, context=None):
        """ Override function create to add if the user to be created belongs to
        My Employee group.
        """
        category_ids = self.pool.get('ir.module.category').search(cr,uid,[('name','=','Human Resources')], context=context)
        ch_groups = self.pool.get('res.groups').search(cr,uid,[('category_id','in',category_ids)], context=context)
        me_group = self.pool.get('res.groups').search(cr,uid,[('category_id','in',category_ids),('name','=','My Employee')], context=context)
        if ch_groups and me_group:
            if me_group[0] in ch_groups:
                ch_groups.remove(me_group[0])
            for val in vals:
                if val.startswith('in_group_'):
                    group_id = int(val[9:])
                    if group_id in ch_groups and vals[val]:
                        vals['in_group_'+str(me_group[0])] = False
        return super(res_users, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context=None):
        """ Override function write to add/modify if the user to be modified belongs to
        My Employee group.
        """
        category_ids = self.pool.get('ir.module.category').search(cr,uid,[('name','=','Human Resources')], context=context)
        ch_groups = self.pool.get('res.groups').search(cr,uid,[('category_id','in',category_ids)], context=context)
        me_group = self.pool.get('res.groups').search(cr,uid,[('category_id','in',category_ids),('name','=','My Employee')], context=context)
        group_ids = []
        if isinstance(ids, list):
            group_ids = self.read(cr,uid,ids[0],['groups_id'])['groups_id']
        else:group_ids = self.read(cr,uid,ids,['groups_id'])['groups_id']
        if ch_groups and me_group:
            if me_group[0] in ch_groups:
                ch_groups.remove(me_group[0])
            for val in vals:
                if val.startswith('in_group_'):
                    group_id = int(val[9:])
                    if group_id in ch_groups and vals[val]:
                        vals['in_group_'+str(me_group[0])] = False
                        return super(res_users, self).write(cr, uid, ids, vals, context)
            for group_id in group_ids:
                key = 'in_group_'+str(group_id)
                if group_id in ch_groups and key not in vals:
                    vals['in_group_'+str(me_group[0])] = False
                    return super(res_users, self).write(cr, uid, ids, vals, context)
        return super(res_users, self).write(cr, uid, ids, vals, context)

    def users_belong_to_group(self, cr, uid, groups, context=None):
        """ Return a list of users that belong to a list of groups specified by parameters.
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param groups: A list of groups
        @param context: optional context arguments, like lang, time zone
        @return: Returns a list of users that belong to 'groups'.
        """
        data_obj = self.pool.get('ir.model.data')
        users = []
        if not isinstance(groups, list):
            groups = [groups]
        for g in groups:
            module, group = g.split('.')
            try:
                group_data_id = data_obj.get_object_reference(cr, uid, module, group)
                if group_data_id:
                    group_data_id = group_data_id[1]
                    user_ids = self.search(cr,uid,[])
                    for user_id in user_ids:
                        for group in self.browse(cr, uid, user_id).groups_id:
                            if group.id == group_data_id:
                                if user_id not in users:
                                    users.append(user_id)
                                break
            except ValueError:
                pass
        return users

    def current_user_belong_to_group(self, cr, uid, groups, context=None):
        """ Return True if the current user belongs to a list of groups specified by parameters.
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param groups: A list of groups
        @param context: optional context arguments, like lang, time zone
        @return: Returns True if the current user belongs to 'groups'.
        """
        data_obj = self.pool.get('ir.model.data')
        if not isinstance(groups, list):
            groups = [groups]
        for g in groups:
            module, group = g.split('.')
            try:
                group_data_id = data_obj._get_id(cr, uid, module, group)
                group_data_id = data_obj.browse(cr, uid, group_data_id, context=context).res_id
                for group in self.browse(cr, uid, uid).groups_id:
                    if group.id == group_data_id :
                        return True
            except ValueError:
                # If these groups does not exists anymore
                pass
        return False

    def _get_group(self, cr, uid, context=None):
        """ Deprecated. To be removed """
        dataobj = self.pool.get('ir.model.data')
        result = []
#        try:
#            dummy, group_id = dataobj.get_object_reference(cr, 1, 'df_hr_base', 'group_hr_my_user')
#            result.append(group_id)
#            dummy, group_id = dataobj.get_object_reference(cr, 1, 'base', 'group_partner_manager')
#            result.append(group_id)
#        except ValueError:
#            # If these groups does not exists anymore
#            pass
        return result

    def context_get(self, cr, uid, context=None):
        """ Adding to the context the key 'my_company' with the company ID
        of the current user.
        """
        result = super(res_users,self).context_get(cr, uid, context=context)
        user = self.browse(cr, uid, uid, context)
        result['my_company'] = user.company_id.id
        return result

    _defaults = {
        'groups_id': _get_group,
    }

res_users()
