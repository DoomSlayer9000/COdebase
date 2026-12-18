# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import datetime
import time
from tools.translate import _
import tools

class df_hr_employee_profession(osv.osv):
    """ Manages employee's profession """
    _name = 'df.hr.employee.profession'
    _description = "Employee Profession"
    _rec_name = "academic_title_id"

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", ondelete="cascade"),
        'academic_title_id': fields.many2one("df.hr.classifier.academic.title", "Academic Title", required=True),
        'academic_degree_id': fields.related('academic_title_id', 'academic_degree_id', type='many2one', relation='df.hr.classifier.academic.degree', string="Academic Degree", store = True),
        'place': fields.char('Place', size=128, required=True),
        'date_start': fields.date('Start Date', required=True),
        'date_end': fields.date('End Date', required=True),
        'date_record': fields.date('Record Date', required=True),
        'base_title': fields.boolean('Base Title'),
        'tome': fields.char('Tome', size=10),
        'folio': fields.char('Folio', size=10),
        'number': fields.char('Number', size=10),
    }



    def _check_date(self, cr, uid, ids, context=None):
        cr.execute("SELECT now()")
        today_date = cr.fetchone()[0]
        today_date = datetime.datetime(today_date.year, today_date.month, today_date.day, today_date.hour, today_date.minute, today_date.second)
        today = time.strftime("%Y-%m-%d", (today_date.year, today_date.month, today_date.day, 0, 0, 0, 0, 0, 0))

        obj = self.browse(cr, uid, ids[0], context=None)
        if obj.date_start and obj.date_end and obj.date_record:
            return obj.date_start <= today and obj.date_end <= today and obj.date_record <= today
        return True

    _constraints = [
            (_check_date, "In professions dates can't be greater than today's date", []),
                   ]

df_hr_employee_profession()

VALUES = [('well', 'Well'), ('normal', 'Normal'), ('bad', 'Bad')]

class df_hr_employee_language(osv.osv):
    """ Employee's languages """
    _name = 'df.hr.employee.language'
    _description = "Employee's Languages"
    _rec_name = "language_id"
    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", ondelete="cascade"),
        'language_id': fields.selection(tools.scan_languages(), 'Language', required=True),
        'speak':fields.selection(VALUES, 'Speak'),
        'write':fields.selection(VALUES, 'Write'),
        'read':fields.selection(VALUES, 'Read'),
    }

    _sql_constraints = [
         ('employee_language_uniq', 'unique(employee_id,language_id)', 'The language must be unique per employee!'),
        ]

    _defaults = {
                  'employee_id' : lambda self, cr, uid, context : context['employee_id'] if context and 'employee_id' in context else None,
    }

df_hr_employee_language()


class df_hr_employee_clothing_item(osv.osv):
    """ Manages employee's clothing items """
    _name = 'df.hr.employee.clothing.item'
    _description = "Employee's Clothing Item"
    _rec_name = "clothing_item_id"
    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", ondelete='cascade'),
        'clothing_item_id': fields.many2one("df.hr.classifier.clothing.item", "Clothing Item", required=True),
        'size':fields.char('Size', size=32),
    }

    _defaults = {
                  'employee_id' : lambda self, cr, uid, context : context['employee_id'] if context and 'employee_id' in context else None,
    }

df_hr_employee_clothing_item()


class df_hr_employee_kinship(osv.osv):
    """ Manages employee's kinship """
    _name = 'df.hr.employee.kinship'
    _description = "Employee Kinship"

    _columns = {
        'name':fields.char("Name", size=64, required=True),
        'employee_id': fields.many2one("hr.employee", "Employee", ondelete="cascade"),
        'birthday': fields.date('Birthday', required=True),
        'gender': fields.selection([('male', 'Male'), ('female', 'Female')], 'Gender', required=True),
        'relative_id': fields.many2one("df.hr.classifier.employee.relative", "Kinship", required=True),
        'connivance': fields.boolean('Connivance'),
    }

df_hr_employee_kinship()

class df_hr_employee_award(osv.osv):
    """ Manages employee's awards """
    _name = 'df.hr.employee.award'
    _description = 'Employee Award'
    _rec_name = 'award_id'

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", ondelete="cascade"),
        'date': fields.date('Date', required=True),
        'award_id': fields.many2one("df.hr.classifier.award", "Award", required=True),
    }

df_hr_employee_award()

class df_hr_employee_outward_voyage(osv.osv):
    """ Employee outward voyage """
    _name = 'df.hr.employee.outward.voyage'
    _description = 'Employee Outward Voyage'
    _rec_name = 'country_id'

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", ondelete="cascade"),
        'date_start': fields.date('Start Date', required=True),
        'date_end': fields.date('End Date', required=True),
        'country_id': fields.many2one("res.country", "Country", required=True),
        'motive':fields.char("Motive", size=254, required=True),
    }

    def _check_voyages(self, cr, uid, ids, context=None):
        """ Checks that voyages data must be unique """
        obj = self.browse(cr, uid, ids[0], context=None)
        for voy in self.browse(cr, uid, self.search(cr, uid, [('id', '!=', ids[0])])):
            if voy.date_start == obj.date_start and voy.date_end == obj.date_end and voy.country_id == obj.country_id and voy.motive == obj.motive:
                return False
        return True

    _constraints = [
            (_check_voyages, "There is another voyage with the same data", []),
                   ]

df_hr_employee_outward_voyage()


class df_hr_employee_working_trajectory(osv.osv):
    """ Manages employee working trajectory """
    _name = 'df.hr.employee.working.trajectory'
    _description = 'Employee Working Trajectory'
    _rec_name = 'employee_id'

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", required=True, ondelete="cascade"),
        'date_start': fields.date('From', required=True),
        'date_end': fields.date('To'),
        'job':fields.char("Job", size=128, required=True),
        'entity':fields.char("Entity", size=128, required=True),
        'change':fields.char("Cause of the Change", size=254),
        'function':fields.char("Function", size=256),
    }

    def _check_data(self, cr, uid, ids, context=None):
        """ Checks that the data of employee working trajectory must be unique """
        obj = self.browse(cr, uid, ids[0], context=None)
        for voy in self.browse(cr, uid, self.search(cr, uid, [('id', '!=', ids[0]),('employee_id', '=', obj.employee_id.id)])):
            if voy.date_start == obj.date_start and voy.date_end == obj.date_end and voy.job == obj.job and voy.entity == obj.entity:
                return False
        return True

    _constraints = [
            (_check_data, "There is repeated data in working trajectory.", []),
                   ]

df_hr_employee_working_trajectory()

class df_hr_employee_article_position(osv.osv):
    """ Employee in position by article """
    _name = 'df.hr.employee.article.position'
    _description = 'Employee in position by article'

    def write(self, cr, uid, ids, values, context=None):
        """ Updating position ID after modification of current records """
        id = super(df_hr_employee_article_position, self).write(cr, uid, ids, values, context=context)
        if 'employee_id' in values:
            employee_id = self.read(cr, uid, ids[0], ['employee_id'], context=context)['employee_id'][0]
            obj_contract = self.pool.get('hr.contract')
            contract_id = obj_contract.search(cr, uid, [('employee_id', '=', employee_id), ('reference_contract', '=', True)], context=context)
            if contract_id:
                contract = obj_contract.browse(cr, uid, contract_id[0])
                self.write(cr, uid, ids, {'position_id':contract.job_id.position_id.id}, context)
        return id

    def create(self, cr, uid, values, context=None):
        """ Sets position ID before saving """
        if 'position_id' not in values:
            employee_id = values['employee_id']
            obj_contract = self.pool.get('hr.contract')
            contract_id = obj_contract.search(cr, uid, [('employee_id', '=', employee_id), ('reference_contract', '=', True)], context=context)
            if contract_id:
                contract = obj_contract.browse(cr, uid, contract_id[0])
                values['position_id'] = contract.job_id.position_id.id
        return super(df_hr_employee_article_position, self).create(cr, uid, values, context=context)

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", required=True, domain="[('status','not in',['not_hired','in_hiring']),('is_by_resolution','=',True)]", ondelete="cascade"),
        'position_id':fields.many2one('df.hr.position', 'Position', readonly=True),
        'article_id':fields.many2one('df.hr.classifier.article', 'Resoluteness or articles', required=True),
        'date_start': fields.date('From', required=True),
        'date_end': fields.date('To'),
        'observations': fields.text('Observation'),
    }

    def _check_data(self, cr, uid, ids, context=None):
        """ Checks that data is unique """
        obj = self.browse(cr, uid, ids[0], context=None)
        for voy in self.browse(cr, uid, self.search(cr, uid, [('id', '!=', ids[0])])):
            if voy.date_start == obj.date_start and voy.date_end == obj.date_end and voy.employee_id == obj.employee_id and voy.position_id == obj.position_id and voy.article_id == obj.article_id:
                return False
        return True

    _constraints = [
            (_check_data, "There is repeated data", []), ]

    def onchange_position(self, cr, uid, ids, employee_id, context=None):
        """ Updates position field at view when user changes the employee """
        obj_contract = self.pool.get('hr.contract')
        contract_id = obj_contract.search(cr, uid, [('employee_id', '=', employee_id), ('reference_contract', '=', True)], context=context)
        if contract_id:
            contract = obj_contract.browse(cr, uid, contract_id[0])
            return {'value':{'position_id':contract.job_id.position_id.id}}

df_hr_employee_article_position()

class df_hr_employee_militar_movilization(osv.osv):
    """ Employee military movilization """
    _name = 'df.hr.employee.militar.movilization'
    _description = 'Employee Military Movilization'
    _rec_name = 'employee_id'

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", required=True, ondelete="cascade"),
        'date_start': fields.date('From', required=True),
        'date_end': fields.date('To',required=True),
        'location':fields.char("Location", size=256,required=True),
        'observations':fields.text("Observations"),
    }

    _defaults = {
                  'employee_id' : lambda self, cr, uid, context : context['employee_id'] if context and 'employee_id' in context else None,
    }

    def _check_data(self, cr, uid, ids, context=None):
        """ Checks that data is unique """
        obj = self.browse(cr, uid, ids[0], context=None)
        for voy in self.browse(cr, uid, self.search(cr, uid, [('id', '!=', ids[0]),('employee_id', '=', obj.employee_id.id)])):
            if voy.date_start == obj.date_start and voy.date_end == obj.date_end:
                return False
        return True

    _constraints = [
            (_check_data, "There is repeated data in the militar movilization.", []),
                   ]

df_hr_employee_militar_movilization()

class df_hr_employee_penalization(osv.osv):
    """ Employee penalizations """
    _name = 'df.hr.employee.penalization'
    _description = 'Employee Penalizations'
    _rec_name = 'employee_id'

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee", required=True, ondelete="cascade"),
        'date_start': fields.date('From', required=True),
        'date_end': fields.date('To',required=True),
        'type_id': fields.many2one("df.hr.classifier.penalization", "Type", required=True, ondelete="cascade"),
        'observations':fields.text("Observations"),
    }

    _defaults = {
        'employee_id' : lambda self, cr, uid, context : context['employee_id'] if context and 'employee_id' in context else None,
    }

    def _check_data(self, cr, uid, ids, context=None):
        """ Checks that data is unique """
        obj = self.browse(cr, uid, ids[0], context=None)
        for voy in self.browse(cr, uid, self.search(cr, uid, [('id', '!=', ids[0]),('employee_id', '=', obj.employee_id.id)])):
            if voy.date_start == obj.date_start and voy.date_end == obj.date_end:
                return False
        return True

    _constraints = [
            (_check_data, "There is repeated data in the penalizations.", []),
                   ]

df_hr_employee_penalization()
