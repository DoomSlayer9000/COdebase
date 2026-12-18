#-*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from tools.translate import _
from osv import fields, osv, orm
from datetime import datetime, timedelta, date
import time
import openerp.tools as tools
from df_hr_base import df_hr_employee
import addons

class df_hr_employee_new_wzd( osv.osv_memory):
    """ Wizard to create a new employee """
    _name = 'df.hr.employee.new.wzd'

    def _get_code_info(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Obtains several fields related to the code
        :return: dict of values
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

    def _get_age(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Computes and sets the employee age
        :return: dict of values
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

    _columns = {
        'name':fields.char('Name', size=64),
        'last_name1':fields.char('First Last Name', size=64),
        'last_name2':fields.char('Second Last Name', size=64),
        'identification_id': fields.char('Identification No', size=11, help="DNI."),
        'otherid': fields.char('Other Id', size=64),
        'code': fields.char('Code', size=16),
        'gender': fields.selection([('male', 'Male'),('female', 'Female')], 'Gender'),
        'photo': fields.binary('Photo'),
        'birthday': fields.date(string='Birthday'),
        'company_id' : fields.many2one('res.company', 'Company'),
        'user_id' : fields.many2one('res.users', 'User',),
        'age': fields.function(_get_age, type='integer', string='Age', readonly=True),
        'code_length': fields.function(_get_code_info, type='integer', string='Code Info', multi="code_length"),
        'code_equal_id_card': fields.function(_get_code_info, type='boolean', string='Code Info', multi="code_length"),
        'code_from_id_number': fields.function(_get_code_info, type='boolean', string='Code Info', multi="code_length"),
        'use_id_card': fields.function(_get_code_info, type='boolean', string='Code Info', multi="code_length"),
        'id_card_length': fields.function(_get_code_info, type='integer', string='Code Info', multi="code_length"),
    }

    def onchange_name(self, cr, uid, ids, name, context=None):
        """ Converts first letter of name to upper.
        :param name: employee's name
        :return: A dict that contains value for 'name' field.
        """
        res = {}
        if name:
            name = name[0].upper() + name[1:]
            res['value'] = {'name':name}
        return res

    def onchange_last_name1(self, cr, uid, ids, last_name1, context=None):
        """ Converts first letter of last_name1 to upper.
        :param last_name1: employee's last_name1
        :return: A dict that contains value for 'last_name1' field.
        """
        res = {}
        if last_name1:
            last_name1 = last_name1[0].upper() + last_name1[1:]
            res['value'] = {'last_name1':last_name1}
        return res

    def onchange_last_name2(self, cr, uid, ids, last_name2, context=None):
        """ Converts first letter of last_name2 to upper.
        :param last_name2: employee's last_name2
        :return: A dict that contains value for 'last_name2' field.
        """
        res = {}
        if last_name2:
            last_name2 = last_name2[0].upper() + last_name2[1:]
            res['value'] = {'last_name2':last_name2}
        return res

    def onchange_identification_id(self, cr, uid, ids, identification_id, context=None):
        """ Updates several fields in the view in accordance to identification_id.
        :raise ValidateError: if user specifies an identification number that is already been used.
        :return: Returns a dict containing the value for several fields to be updated at the view.
        """
        if identification_id:
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('id','not in',ids),('identification_id','=',identification_id),('active','=',True)],context = context)
            if emp_ids:
                raise osv.except_osv('Error', _("There is another employee with the same id number. The id number must be unique per employee."))
        res = {}
        if(identification_id and len(identification_id) == 11):
            res['gender'] = 'male' if not int(identification_id[len(identification_id) - 2]) % 2  else 'female'
            res['birthday'] = self._get_date_from_ci(identification_id,context=context)
            res['age'] = self._get_age_from_ci(identification_id,context=context)
        return {'value': res}

    def onchange_code(self, cr, uid, ids, code, id_card, code_length, equal_code_id_card, context=None):
        """ Updates somes fields at view in accordance to the code.
        :raise ValidateError: if user specifies a code that is already been used by other employee.
        """
        if code:
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('id','not in',ids),('code','=',code),('active','=',True)],context = context)
            if emp_ids:
                raise osv.except_osv('Error', _("There is another employee with the same code. The code must be unique per employee."))
        res = {}
        id_card = code if equal_code_id_card else id_card
        res['code'] = code
        res['otherid'] = id_card if id_card and len(id_card) else None
        return {'value': res}

    def onchange_other_id(self, cr, uid, ids, code, id_card, equal_code_id_card, context=None):
        """ Updates come fields when other_id field has been changed at view.
        :raise ValidateError: if user specifies an identification card that is already been used by other employee.
        """
        if id_card:
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('id','not in',ids),('otherid','=',id_card),('active','=',True)],context=context)
            if emp_ids and id_card:
                raise osv.except_osv('Error', _("There is another employee with the same id card. The id card must be unique per employee."))
        res = {}
        code = id_card if equal_code_id_card else code
        res['code'] = code
        res['otherid'] = id_card if id_card and len(id_card) else None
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

    def _get_date_from_ci(self, identification_id, context=None):
        """ Computes the employee's birthday date
        :param identification_id: Employee's identification number.
        :return: employee's birthday date
        :raise ValidateError: if identification number is not valid
        :rtype: datetime
        """
        if(identification_id and len(identification_id) == 11):
            strdate = identification_id[:6]
            try:
                return datetime.strptime("19" + strdate if int(strdate[:2]) > 25 else "20" + strdate, "%Y%m%d").strftime(tools.DEFAULT_SERVER_DATE_FORMAT)
            except Exception, e:
                raise osv.except_osv(_('Error'), _("There were errors on employee CI"))

    def _get_age_from_ci(self, identification_id, context=None):
        """ Computes the employee's age
        :param identification_id: Employee's identification number.
        :return: employee's age
        :rtype: int
        """
        age = None
        if(identification_id and len(identification_id) == 11):
            date_birth = datetime.strptime(self._get_date_from_ci(identification_id), tools.DEFAULT_SERVER_DATE_FORMAT).date()
            current_date = date.today()
            age = current_date.year - date_birth.year
            if date_birth.replace(year=current_date.year) > current_date:
                age -= 1
        return age

    def onchange_company(self, cr, uid, ids, company_id,context=None):
        """ Updates several fields of the company to be showed at view """
        res = {'value':{}}
        if company_id:
            company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            res['value']['code_length'] = company.code_length
            res['value']['code_equal_id_card'] = company.code_equal_id_card
            res['value']['code_from_id_number'] = company.code_from_id_number
            res['value']['use_id_card'] = company.use_id_card
            res['value']['id_card_length'] = company.id_card_length
        return res

    def _get_photo(self, cr, uid, context=None):
        """ Returns default photo for the employee """
        photo_path = addons.get_module_resource('hr','images','photo.png')
        return open(photo_path, 'rb').read().encode('base64')

    _defaults = {
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid, 'hr.employee.wzd', context=context),
        'photo': _get_photo
    }

    def default_get(self, cr, uid, fields, context=None):
        """ Override original method to modify some fields related to the company """
        res = super(df_hr_employee_new_wzd, self).default_get(cr, uid,
                                                       fields, context=context)
        company_id = self.pool.get('res.company')._company_default_get(cr, uid, 'hr.employee.wzd', context=context)
        if company_id:
            company_id = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            res.update({
                'code_length':company_id.code_length,
                'code_equal_id_card':company_id.code_equal_id_card,
                'code_from_id_number':company_id.code_from_id_number,
                'use_id_card':company_id.use_id_card,
                'id_card_length':company_id.id_card_length
            })
        return res

    def hire_employee( self, cr, uid, ids, context = None ):
        """ Returns a wizard in order to hire an employee
        :raise ValidateError: if user specifies an identification number that is already been used.
        :return: dict of values that represents a wizard
        """
        reads = self.read(cr,uid,ids[0])
        reads.pop('id')
        reads.pop('code_length')
        reads.pop('code_equal_id_card')
        reads.pop('code_from_id_number')
        reads.pop('use_id_card')
        reads.pop('id_card_length')
        for key in reads.keys():
            if isinstance(reads[key],tuple):
               reads[key] = reads[key][0]
        if not context:
            context = {}
        if reads['identification_id']:
           cr.execute("select e.id from hr_employee e where e.active = TRUE AND e.identification_id = %s",(reads['identification_id'],))
           employee_ids = cr.fetchall()
           if employee_ids:
               raise osv.except_osv('Error', _("There is another employee with the same id number. The id number must be unique per employee."))
        reads['active'] = False
        reads['code']=''
        emp_id = self.pool.get('hr.employee').create(cr,uid,reads, context=context)
        context['default_wzd_mode'] = True
        context['default_employee_id'] = emp_id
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

df_hr_employee_new_wzd()


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
