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

SKIN_COLORS = [
   ('white', 'White'),
   ('black', 'Black'),
   ('mixed', 'Mixed'),
]

EYES_COLOR = [
   ('blue', 'Blue'),
   ('green', 'Green'),
   ('black', 'Black'),
   ('brown', 'Brown'),
]

class hr_employee(osv.osv):
    """
    Class that inherits from the original class of employees of OpenERP.
    Manages employees as the main concept of human resources.
    """
    _inherit = "hr.employee"
    _rec_name = 'full_name'

    def onchange_name(self, cr, uid, ids, name, context=None):
        """ Converts first letter of name to upper.
        @param name: employee's name
        @return: A dict that contains value for 'name' field.
        """
        res = {}
        if name:
            name = name[0].upper() + name[1:]
            res['value'] = {'name':name}
        return res

    def onchange_last_name1(self, cr, uid, ids, last_name1, context=None):
        """ Converts first letter of last_name1 to upper.
        @param last_name1: employee's last_name1
        @return: A dict that contains value for 'last_name1' field.
        """
        res = {}
        if last_name1:
            last_name1 = last_name1[0].upper() + last_name1[1:]
            res['value'] = {'last_name1':last_name1}
        return res

    def onchange_last_name2(self, cr, uid, ids, last_name2, context=None):
        """ Converts first letter of last_name2 to upper.
        @param last_name2: employee's last_name2
        @return: A dict that contains value for 'last_name2' field.
        """
        res = {}
        if last_name2:
            last_name2 = last_name2[0].upper() + last_name2[1:]
            res['value'] = {'last_name2':last_name2}
        return res

    def on_change_country(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        """ Executes method 'on_change_country' of 'res.partner.address' model """
        address = self.pool.get('res.partner.address')
        return address.on_change_country(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_state(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        """ Executes method 'on_change_state' of 'res.partner.address' """
        address = self.pool.get('res.partner.address')
        return address.on_change_state(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_municipality(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        """ Executes method 'on_change_municipality' of 'res.partner.address' model """
        address = self.pool.get('res.partner.address')
        return address.on_change_municipality(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_work_country(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        """ Executes method 'on_change_country' of 'res.partner.address' """
        address = self.pool.get('res.partner.address')
        return address.on_change_country(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_work_state(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        """ Executes method 'on_change_state' of 'res.partner.address' model """
        address = self.pool.get('res.partner.address')
        return address.on_change_state(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_work_municipality(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        """ Executes method 'on_change_municipality' of 'res.partner.address' model """
        address = self.pool.get('res.partner.address')
        return address.on_change_municipality(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def create(self, cr, uid, vals, context=None):
        """ Override function create to add some fields and
        modify employee address in 'res.partner.address' if necessary
        """
        if context == None:
            context = {}
        obj_address = self.pool.get('res.partner.address')
        res = {}
        for key in vals.keys():
            if key in ['email','phone','street','street2','street3','zip','fax','city','number','state_id','municipality_id','country_id'] and vals[key]:
                res[key] = vals[key]
        if res:
            res['type'] = 'default'
            vals['address_home_id'] = obj_address.create(cr, uid, res, context=context)
        res = {}
        for key in vals.keys():
            if key in ['work_street','work_street2','work_street3','work_zip','work_number','work_city','work_state_id','work_municipality_id','work_country_id'] and vals[key]:
                res[key[5:]] = vals[key]
        if res:
            res['type'] = 'default'
            vals['address_id'] = obj_address.create(cr, uid, res, context=context)
        if 'otherid' in vals and not vals['otherid']:
            vals['otherid'] = None
        return super(hr_employee, self).create(cr, uid, vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        """ Override function write to add/update some fields and
        modify employee address in 'res.partner.address' if necessary
        """
        obj_address = self.pool.get('res.partner.address')
        for employee in self.browse(cr, uid, ids, context=context):
            if 'otherid' in vals and not vals['otherid']:
                vals['otherid'] = None
            if 'company_id' in vals and employee.company_id.id != vals['company_id'] and (employee.job_id or ('job_id' in vals and vals['job_id'])):
                raise osv.except_osv(_('Error'), _("The Employee must be no hired in order to change the company"))
            if not employee.address_home_id:
                res = {}
                for key in vals.keys():
                    if key in ['email','phone','street','street2','street3','zip','fax','city','number','state_id','municipality_id','country_id'] and vals[key]:
                        res[key] = vals[key]
                if res:
                    res['type'] = 'default'
                    vals['address_home_id'] = obj_address.create(cr, uid, res, context=context)
            if not employee.address_id:
                res = {}
                for key in vals.keys():
                    if key in ['work_street','work_street2','work_street3','work_zip','work_number','work_city','work_state_id','work_municipality_id','work_country_id'] and vals[key]:
                        res[key[5:]] = vals[key]
                if res:
                    res['type'] = 'default'
                    vals['address_id'] = obj_address.create(cr, uid, res, context=context)
        return super(hr_employee, self).write(cr, uid, ids, vals, context=context)

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to update the employee's job if necessary """
        reads = self.read(cr, uid, ids, ['job_id'])
        super(hr_employee, self).unlink(cr, uid, ids, context=context)
        for read in reads:
            if read['job_id']:
                state_changed = self.pool.get('hr.job').read(cr, uid, read['job_id'][0], ['state_changed'])['state_changed']
                self.pool.get('hr.job').write(cr, uid, read['job_id'][0], {'state_changed': not state_changed}, context=context)
        return True

    def fields_view_get(self, cr, uid, view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        """ Changes the view type for the name and help of code field.
        @return: Returns a dict that contains definition for fields, views and toolbars.
        """
        if context is None:
            context = {}
        company_id = self.pool.get('res.users')._get_company(cr, uid)
        read = self.pool.get('res.company').read(cr, uid, company_id, ['use_id_card',])
        if view_type == 'search':
            context['use_id_card'] = read['use_id_card']
        result = super(hr_employee, self).fields_view_get(cr, uid, view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        if 'name' in result:
            if view_type == 'form':
                result['name'] = _('Employee')
            else:
                result['name'] = _('Employees')
        if 'fields' in result and 'code' in result['fields'] and 'help' in result['fields']['code']:
            result['fields']['code']['help'] = _("The number of digits of the code must be equal to the amount set for employee's code in the company.")
        return result

    def onchange_user(self, cr, uid, ids, user_id, context=None):
        """ Updates the company when user is changed.
        @param user_id: ID of the user selected in the view.
        @return: Returns a dict containing the value for company_id field.
        """
        if user_id:
            return {'value':{'company_id':self.pool.get('res.users').browse(cr, uid, user_id).company_id.id}}
        return False


    def onchange_identification_id(self, cr, uid, ids, identification_id, code, otherid, code_length, equal_code_id_card, code_from_id_number, context=None):
        """ Updates several fields in the view in accordance to identification_id.
        @return: Returns a dict containing the value for several fields to be updated at the view.
        """
        res = {}
        if(identification_id and len(identification_id) == 11):
            res['gender'] = 'male' if not int(identification_id[len(identification_id) - 2]) % 2  else 'female'
            res['birthday'] = self._get_date_from_ci(identification_id)
            res['age'] = self._get_age_from_ci(identification_id)
        if code_from_id_number:
            code = identification_id[-code_length:] if code_length and identification_id and len(identification_id) >= code_length else False
        if(code_length and code):
            dif = code_length - len(code)
            if(dif <= 0):
                code = code[-code_length:]
            else:
                code = dif * "0" + code

        otherid = code if equal_code_id_card else otherid
        res['code'] = code
        res['otherid'] = otherid if otherid and len(otherid) else False
        return {'value': res}

    def onchange_code(self, cr, uid, ids, code, id_card, code_length, equal_code_id_card, context=None):
        """ Updates 'otherid' field in the view in accordance to code. """
        res = {}
        id_card = code if equal_code_id_card else id_card
        res['otherid'] = id_card if id_card and len(id_card) else False
        return {'value': res}

    def onchange_other_id(self, cr, uid, ids, code, id_card, equal_code_id_card, context=None):
        """ Updates 'code' field when other_id field has been changed at view. """
        res = {}
        code = id_card if equal_code_id_card else code
        res['code'] = code
        return {'value': res}

    def onchange_value(self, cr, uid, ids, ssnid, sinid, passport_id, context=None):
        """ Converts to upper the value of 'ssnid', 'sinid' and  'passport_id' fields """
        res = {}
        ssnid = ssnid.upper() if ssnid else ssnid
        sinid = sinid.upper() if sinid else sinid
        passport_id = passport_id.upper() if passport_id else passport_id
        res['ssnid'] = ssnid
        res['sinid'] = sinid
        res['passport_id'] = passport_id
        return {'value': res}

    def onchange_birthday(self, cr, uid, ids, birthday , context=None):
        """ Computes the age of employee in accordance to the birthday """
        res = {}
        age = 0
        if birthday:
            date_birth = datetime.strptime(birthday, tools.DEFAULT_SERVER_DATE_FORMAT).date()
            current_date = date.today()
            age = current_date.year - date_birth.year
            if date_birth.replace(year=current_date.year) > current_date:
                age -= 1
        return {'value': {'age':age}}

    def _get_date_from_ci(self, identification_id):
        """ Computes the employee's birthday date
        @param identification_id: Employee's identification number.
        @return: employee's birthday date
        @rtype: datetime
        """
        if(identification_id and len(identification_id) == 11):
            strdate = identification_id[:6]
            return datetime.strptime("19" + strdate if int(strdate[:2]) > 25 else "20" + strdate, "%Y%m%d").strftime(tools.DEFAULT_SERVER_DATE_FORMAT)

    def _get_age_from_ci(self, identification_id):
        """ Computes the employee's age
        @param identification_id: Employee's identification number.
        @return: employee's age
        @rtype: int
        """
        age = None
        if(identification_id and len(identification_id) == 11):
            date_birth = datetime.strptime(self._get_date_from_ci(identification_id), tools.DEFAULT_SERVER_DATE_FORMAT).date()
            current_date = date.today()
            age = current_date.year - date_birth.year
            if date_birth.replace(year=current_date.year) > current_date:
                age -= 1
        return age

    def _get_lang(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Return a dict containing the language of the context for every id in ids """
        lang = None
        if 'lang' in context:
            if context['lang'].startswith('es_'):
                lang = 'es'
            elif context['lang'].startswith('en_'):
                lang = 'en'
            else:
                lang = context['lang']
        return {}.fromkeys(ids,lang)

    def _lang_get(self, cr, uid, context=None):
        """ Return all languages
        result format: [(code,name)...]
        @return: a list of tuples containing the code and name of language
        """
        obj = self.pool.get('res.lang')
        ids = obj.search(cr, uid, [], context=context)
        res = obj.read(cr, uid, ids, ['code', 'name'], context)
        return [(r['code'], r['name']) for r in res] + [('', '')]

    def _get_full_name(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Return full name of employees
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: a list of employee's id to get full name
        @return: dict containing {id: full_name,...}
        """
        res = {}
        for emp in self.browse(cr, uid, ids, context):
            res[emp.id] = '%s %s %s' % (emp.name , emp.last_name1 or "" , emp.last_name2 or "")
        return res

    def _get_age(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Return the age of employees
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: a list of employee's id to get age
        @return: dict containing {id: age,...}
        """
        res = {}
        age = None
        for emp in self.browse(cr, uid, ids, context):
            if emp.birthday:
                date_birth = datetime.strptime(emp.birthday, tools.DEFAULT_SERVER_DATE_FORMAT).date()
                current_date = date.today()
                age = current_date.year - date_birth.year
                if date_birth.replace(year=current_date.year) > current_date:
                    age -= 1
            res[emp.id] = age
        return res

    def _get_code_info(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Return information related to the code of employees
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: a list of employee's id to get information code
        @return: dict containing {id: {code_length: value, code_equal_id_card: value, ...},...}
        """
        res = {}
        for emp in self.browse(cr, uid, ids, context):
            res[emp.id] = {
                           'code_length': emp.company_id.code_length ,
                           'code_equal_id_card': emp.company_id.code_equal_id_card,
                           'code_from_id_number': emp.company_id.code_from_id_number,
                           'use_id_card': emp.company_id.use_id_card,
                           'id_card_length': emp.company_id.id_card_length
                           }
        return res

    def onchange_company(self, cr, uid, ids, company, identification_id, code, otherid, context=None):
        """ Adds several company fields to be showed in the view """
        res = super(hr_employee, self).onchange_company(cr, uid, ids, company, context)
        if company:
            company_id = self.pool.get('res.company').browse(cr, uid, company, context=context)
            res['value']['code_length'] = company_id.code_length
            res['value']['code_equal_id_card'] = company_id.code_equal_id_card
            res['value']['code_from_id_number'] = company_id.code_from_id_number
            res['value']['use_id_card'] = company_id.use_id_card
            res['value']['id_card_length'] = company_id.id_card_length
            codes = self.onchange_identification_id(cr, uid, ids, identification_id, code, otherid, company_id.code_length, company_id.code_equal_id_card, company_id.code_from_id_number, context=None)
            res['value'].update(codes['value'])
        return res

    def onchange_job(self, cr, uid, ids, job, context=None):
        """ Adds several fields related to employee's job in order to be showed in the view """
        res = {'value':{}}
        if job:
            job_id = self.pool.get('hr.job').browse(cr, uid, job, context=context)
            res['value'] = {
                           'position_id': job_id.position_id.id,
                           'department_id': job_id.department_id.id,
                           'type_workforce': job_id.type_workforce.id if job_id.type_workforce else False,
                           'occupational_cat_id': job_id.occupational_cat_id.id if job_id.occupational_cat_id else False,
                           'salarial_group_id': job_id.position_id.salarial_group_id.id if job_id.position_id else False,
                           'scholarly_level_id': job_id.position_id.scholarly_level_id.id if job_id.position_id.scholarly_level_id else False,
                           'scale_salary': job_id.position_id.salarial_group_id.salary if job_id.position_id.salarial_group_id else False,
                           }
        else:
             res['value'] = {
                           'position_id': False,
                           'department_id': False,
                           'occupational_cat_id': False,
                           'type_workforce':False,
                           'scholarly_level_id': False,
                           'scale_salary': False,
                           'salarial_group_id': False,
                           }
        return res

    def _get_job_data(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Method of a fucntion field that returns all fields related to the employee's job
        @return: dict containing {id: {position_id: value, department_id: value, ...},...}
        """
        res = {}.fromkeys(ids,{})
        for emp in self.browse(cr, uid, ids, context):
            res[emp.id] = {'position_id':None,'department_id':None,'scholarly_level_id':None,'occupational_cat_id':None,'salarial_group_id':None,'scale_salary':None}
            res[emp.id]['position_id'] =  emp.job_id.position_id.id if emp.job_id and emp.job_id.position_id else None
            res[emp.id]['type_workforce'] =  emp.job_id.type_workforce.id if emp.job_id and emp.job_id.type_workforce else None
            res[emp.id]['scholarly_level_id'] =  emp.job_id.position_id.scholarly_level_id.id if emp.job_id and emp.job_id.position_id else None
            res[emp.id]['occupational_cat_id'] =  emp.job_id.occupational_cat_id.id if emp.job_id else None
            res[emp.id]['salarial_group_id'] =  emp.job_id.position_id.salarial_group_id.id if emp.job_id and emp.job_id.position_id else None
            res[emp.id]['scale_salary'] =  emp.job_id.position_id.salarial_group_id.salary if emp.job_id and emp.job_id.position_id else None
            res[emp.id]['department_id'] =  emp.job_id.department_id.id if emp.job_id and emp.job_id.department_id else None
        return res

    def _get_emp_ids(self, cr, uid, ids, context=None):
        """ Returns a list of employee's ID whose job_id field is in ids param
        @param ids: list of job's ID
        @return: list of employee's ID
        """
        return self.pool.get('hr.employee').search(cr,uid,[('job_id','in',ids)],context = context)

    def _get_emp_list_ids(self, cr, uid, ids, context=None):
        """ Returns a list of employee's ID whose position of job is in ids param
        @param ids: list of position's ID
        @return: list of employee's ID
        """
        job_ids = self.pool.get('hr.job').search(cr,uid,[('position_id','in',ids)])
        return self.pool.get('hr.employee').search(cr,uid,[('job_id','in',job_ids)],context = context)

    _columns = {
        'active' : fields.boolean('Active', help="If the active field is set to False, it will allow you to hide the resource record without removing it."),
        'code_length': fields.function(_get_code_info, type='integer', string='Code Info', multi="code_length"),
        'code_equal_id_card': fields.function(_get_code_info, type='boolean', string='Code Info', multi="code_length"),
        'code_from_id_number': fields.function(_get_code_info, type='boolean', string='Code Info', multi="code_length"),
        'use_id_card': fields.function(_get_code_info, type='boolean', string='Code Info', multi="code_length"),
        'id_card_length': fields.function(_get_code_info, type='integer', string='Code Info', multi="code_length"),
        'skin_color': fields.selection(SKIN_COLORS, string="Skin Color"),
        'eyes_color': fields.selection(EYES_COLOR, string="Eyes Color"),
        'height': fields.float(string="Height", help="Employee's height in meters"),
        'birthday': fields.date(string='Birthday'),
        'age': fields.function(_get_age, type='integer', string='Age', readonly=True,
                              store={
                                      'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['birthday', 'identification_id'], 10),
                                      }),
        'last_name1':fields.char('First Last Name', size=64),
        'last_name2':fields.char('Second Last Name', size=64),
        'full_name': fields.function(_get_full_name, type='char', string='Full Name',
                              store={
                                      'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['name', 'last_name1', 'last_name2'], 10),
                       }),
        'identification_id': fields.char('Identification No', size=11, requiered=True, help="DNI"),
        'lang': fields.selection(_lang_get, 'Language'),
        'lang_install': fields.function(_get_lang, type='char', string='Lang'),
        'website': fields.char('Website', size=64, help="Website of Partner."),
        'partner_id': fields.related('address_home_id', 'partner_id',
                        type='many2one', relation='res.partner',
                        readonly=True, help="Partner that is related to the\
                         current employee. Accounting transaction will be\
                          written on this partner belongs to employee."),
        #########################################################################################
        'subname': fields.related('address_home_id', 'name', type='char',
                                  string='Contact Name', store=True),
#        adress related fields informations
#        colums associate to the place of the local
        'street':
                fields.related('address_home_id', 'street', type='char',
                            string='Street', store=True),
        'street2':
                fields.related('address_home_id', 'street2', type='char',
                            string='Street 2', store=True),
        'street3':
                fields.related('address_home_id', 'street3', type='char',
                            string='Street 3', store=True),
        'number':
                fields.related('address_home_id', 'number', string='Number',
                               type="char", store=True, size=128),
        'zip':
                fields.related('address_home_id', 'zip', type='char',
                            string='Zip', store=True),
        'fax':
                fields.related('address_home_id', 'fax', type='char',
                            string='Fax', store=True),
        'city':
                fields.related('address_home_id', 'city', type='char',
                            string='Location', store=True),
        'state_id':
                fields.related('address_home_id', 'state_id', type='many2one',
                       relation='res.country.state',
                       domain="[('country_id','=',country_id)]",
                       string='State', store=True),
        'municipality_id':
                fields.related('address_home_id', 'municipality_id',
                        type='many2one', relation='df.municipality',
                       domain="[('state_id','=',state_id)]",
                       string='Municipality', store=True),
        'country_id':
                fields.related('address_home_id', 'country_id', type='many2one',
                       relation='res.country', string='Country', store=True),

        'phone': fields.related('address_home_id', 'phone', type='char',
                                string='Phone'),
        'mobile_phone': fields.related('address_home_id', 'mobile',
                                       type='char', string='Mobile'),
        'email': fields.related('address_home_id', 'email', type='char',
                                     size=240, string='E-mail'),
        #Work address
        'work_street':
                fields.related('address_id', 'street', type='char',
                            string='Street'),
        'work_street2':
                fields.related('address_id', 'street2', type='char',
                            string='Street 2'),
        'work_street3':
                fields.related('address_id', 'street3', type='char',
                            string='Street 3'),
        'work_number':
                fields.related('address_id', 'number', string='Number',
                               type="char", size=128),
        'work_zip':
                fields.related('address_id', 'zip', type='char',
                            string='Zip'),
        'work_city':
                fields.related('address_id', 'city', type='char',
                            string='Location'),
        'work_municipality_id':
                fields.related('address_id', 'municipality_id',
                        type='many2one', relation='df.municipality',
                       domain="[('state_id','=',work_state_id)]",
                       string='Municipality'),
        'work_state_id':
                fields.related('address_id', 'state_id', type='many2one',
                       relation='res.country.state',
                       domain="[('country_id','=',work_country_id)]",
                       string='State'),
        'work_country_id':
                fields.related('address_id', 'country_id', type='many2one',
                       relation='res.country', string='Country'),
        'location': fields.many2one('df.local', 'Office', select=1),

        'department_id': fields.function(_get_job_data, type='many2one', relation="hr.department", string="Department", multi="job_data",
                                              store={
                                                     'hr.job': (_get_emp_ids, ['department_id',], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                                    }),
        'position_id': fields.function(_get_job_data, type='many2one', relation="df.hr.position", string="Position", multi="job_data",
                                              store={
                                                     'hr.job': (_get_emp_ids, ['position_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                                    }),
        'occupational_cat_id': fields.function(_get_job_data, type='many2one', relation="df.hr.classifier.occupational.category", string="Occupational Category", multi="job_data",
                                              store={
                                                     'hr.job': (_get_emp_ids, ['occupational_cat_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                                    }),
        'scholarly_level_id': fields.function(_get_job_data, type='many2one', relation="df.hr.classifier.scholarly.level", string="Scholarly Level", multi="job_data",
                                              store={
                                                     'df.hr.position': (_get_emp_list_ids, ['scholarly_level_id'], 10),
                                                     'hr.job': (_get_emp_ids, ['position_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                                    }),
        'salarial_group_id': fields.function(_get_job_data, type='many2one', relation="df.hr.salarial.group", string="Salary Group", multi="job_data",
                                              store={
                                                     'df.hr.position': (_get_emp_list_ids, ['salarial_group_id'], 10),
                                                     'hr.job': (_get_emp_ids, ['position_id'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                                    }),
        'type_workforce': fields.function(_get_job_data, type='many2one', relation="df.hr.classifier.workforce.type", string="Workforce Type", multi="job_data",
                                              store={
                                                     'hr.job': (_get_emp_ids, ['type_workforce'], 10),
                                                     'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['job_id'], 10),
                                                    }),
        'scale_salary': fields.function(_get_job_data, type='float', string="Scale Salary", multi="job_data"),

    }

    def _get_subordinates_first_level(self, cr, uid, ids, context=None):
        """ Returns subordinates employees at first level. Employees whose
        'parent_id' is in ids param.
        """
        subordinates = []
        for id in ids:
            subordinates += self.search(cr, uid, [('parent_id', '=', id)], context = context)
        return subordinates

    def _get_subordinate_employees(self, cr, uid, ids, context=None):
        """ Returns subordinates employees at any level. Employees whose
        'parent_id' is in ids param, or 'parent_id' of parent employee
        is in ids param and so on.
        """
        subordinates = []
        if not context:
            context = {}
        if 'level' not in context:
            context['level'] = 0
        for id in ids:
            if context['level'] != 0:
                subordinates.append(id)
            list_ids = self.search(cr, uid, [('parent_id', '=', id)], context = context)
            if list_ids:
                subordinates += list_ids
                context['level'] = 1
                for emp_id in list_ids:
                    subordinates += self._get_subordinate_employees(cr, uid, [emp_id], context = context) or []
        return subordinates

    def _get_subordinate_employees_current_user(self, cr, uid, ids=None, context=None):
        """ Returns subordinates employees at any level of current user """
        subordinates = []
        list_ids = self.search(cr, uid, [('user_id', '=', uid)], context = context)
        if list_ids:
            subordinates += list_ids
            subordinates += self._get_subordinate_employees(cr, uid, list_ids, context = context) or []
        return subordinates

    def _get_subordinates_first_level_current_user(self, cr, uid, ids=None, context=None):
        """ Returns subordinates employees at first level of current user """
        subordinates = []
        list_ids = self.search(cr, uid, [('user_id', '=', uid)],context =context)
        if list_ids:
            subordinates += list_ids
            subordinates += self._get_subordinates_first_level(cr, uid, list_ids, context = context) or []
        return subordinates

    def _get_employee_current_user(self, cr, uid, ids=None, context=None):
        """ Returns the employee record of the current user
        @return: a list containing the employee's ID of the current user
        """
        list_ids = self.search(cr, uid, [('user_id', '=', uid)],context = context)
        return  list_ids

    def onchange_department_id(self, cr, uid, ids, department_id, context=None):
        """ Updates parent_id field in the view when department has been changed """
        value = {'parent_id': False}
        if department_id:
            department = self.pool.get('hr.department').browse(cr, uid, department_id)
            value['parent_id'] = department.manager_id.id if department.manager_id else False
        return {'value': value}

    _sql_constraints = [
        ('identification_id_uniq', 'unique(identification_id)', 'The Id number must be unique!'),
        ('other_id_uniq', 'unique(otherid)', 'The otherid must be unique!'),
    ]

    def _contrains_birthday(self, cr, uid, ids, context=None):
        """ Checks that birthday field must be lower than today's date """
        obj = self.browse(cr, uid, ids[0])
        result = True
        if obj.birthday:
            birthday = datetime.strptime(obj.birthday, '%Y-%m-%d')
            date_today = datetime.today()
            result = (birthday < date_today)
        return result

    def _contrains_age(self, cr, uid, ids, context=None):
        """ Checks that age field must be greater or equal than 18 """
        obj = self.browse(cr, uid, ids[0])
        result = True
        if obj.birthday:
            age = self._get_age(cr, uid, ids)[ids[0]]
            return age >= 18
        return True

    def _contrains_height(self, cr, uid, ids, context=None):
        """ Checks that height field must be in the interval (0,2.5) """
        obj = self.browse(cr, uid, ids[0])
        if obj.height:
            return obj.height > 0 and obj.height < 2.50
        return True

    def _contrains_code(self, cr, uid, ids, context = None):
        """ Checks the code field. Returns True is code is right.
        :raise ValidateError: if code lenght is not equal to code lenght of the company,
        or if employee does not have code or code lenght
        """
        obj = self.browse(cr, uid, ids[0])
        code = obj.code
        code_length = obj.company_id.code_length
        if not ((not code or not code_length) or (len(code) == code_length)):
            if context is None:
                context = {}
            res_users_obj = self.pool.get('res.users')
            user_id = res_users_obj.browse(cr, uid, uid)
            context.update({'lang': user_id.context_lang})
            raise osv.except_osv(_("Error"),_("The employee's code must have %s digits.") % str(code_length))
        return True

    def _contrains_otherid(self, cr, uid, ids, context = None):
        """ Checks the otherid field. Returns False if otherid lenght is not
        equal to card lenght, or if employee does not have defined 'use_id_card'
        or 'otherid' or 'id_card_length' fields. Return True otherwise.
        """
        obj = self.browse(cr, uid, ids[0])
        return (not obj.use_id_card or not obj.otherid or not obj.id_card_length) or len(obj.otherid) == obj.id_card_length

    def _contrains_code_otherid(self, cr, uid, ids, context=None):
        """ Checks that otherid field must be equal to code field """
        obj = self.browse(cr, uid, ids[0])
        if obj.use_id_card and obj.code_equal_id_card and obj.code and obj.otherid:
            return obj.otherid == obj.code
        return True

    def _check_director_tutor(self, cr, uid, ids, context=None):
        """ Checks that parent_id field or coach_id field cannot be the
        same employee.
        """
        for obj in self.browse(cr, uid, ids):
            result = obj.id == obj.parent_id.id
            result1 = obj.id == obj.coach_id.id
            if result or result1:
                return False
        return True

    def _check_url(self, cr, uid, ids, context=None):
        """ Checks the website field """
        for obj in self.browse(cr, uid, ids):
            if obj.website:
                pattern = '^(http|https)\://([\da-z\.-_]+)\.([a-z\.]{2,6})([\/\w.-]*)$'
                return (re.search(pattern, obj.website) != None)
        return True

    def _check_company(self, cr, uid, ids, context=None):
        """ Checks that employee must have company_id and must be in
        companies of the user related to the current employee
        """
        obj = self.browse(cr, uid, ids[0])
        return (not obj.user_id or not obj.company_id) or obj.company_id in obj.user_id.company_ids

    _constraints = [
        (_contrains_birthday, "The employee's birthday must be less than today", ['birthday']),
        (_contrains_age, "The employee's age must be greater or equal than 18", ['age']),
        (_contrains_height, "The employee's height is incorrect", ['height']),
        (_contrains_code, "The employee's code length is incorrect", ['code']),
        (_contrains_otherid, "The employee's otherid length is incorrect", ['otherid']),
        (_contrains_code_otherid, "The employee's code and otherid must equals", ['otherid', 'code']),
        (_check_director_tutor, "The employee can't be his own director or tutor", ['director', 'tutor']),
        (_check_url, "Url incorrect", ['website']),
        (_check_company, 'The company of employee must be in the allowed company of the user', ['company_id']),
    ]

    _defaults = {
              'active': True,
    }


hr_employee()
