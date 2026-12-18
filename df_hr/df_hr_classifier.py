#-*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
from tools.translate import _
import datetime
import math
import time
import re
from df_hr_base.df_hr_utils import _check_unique

class df_hr_classifier_day_off_type(osv.osv):
    """ Classifier of days off types """
    _name = "df.hr.classifier.day.off.type"
    _description = "Day Off Type"
    _columns = {
        'name': fields.char('Off Day Type', size=32, required=True,),
    }
    _order = 'name'
    
    _constraints = [
        (_check_unique, 'The type must be unique!', ['name'])
    ]
    
    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'The type must be unique!'),
        ]
df_hr_classifier_day_off_type()


class df_hr_classifier_day_off(osv.osv):
    """ Classifier of days off """
    _name = "df.hr.classifier.day.off"
    _description = "Day Off"
    _columns = {
        'name': fields.date('Date', required=True,),
        'type':fields.many2one('df.hr.classifier.day.off.type', 'Type', required=True,),
        'description': fields.char('Description', size=64, required=True,),
    }
    _order = 'name'

    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'The date must be unique!'),
        ]

df_hr_classifier_day_off()

class df_hr_classifier_award(osv.osv):
    """ Classifier of awards """
    _name = "df.hr.classifier.award"
    _description = "Employee Award"
    _columns = {
        'name': fields.char('Award', size=64, required=True,),
        'description': fields.char("Description", size=128),
    }

    _constraints = [
        (_check_unique, _('The award must be unique !'), ['name'])
    ]

    _sql_constraints = [
        ('df_hr_classifier_award_name_uniq', 'unique (name)', _('The award must be unique !'))
    ]

df_hr_classifier_award()


class df_hr_classifier_political_affiliation(osv.osv):
    """ Classifier of political affiliations """
    _name = "df.hr.classifier.political.affiliation"
    _description = "Political Affiliation"
    _columns = {
        'name': fields.char('Name', size=128, required=True,),
        'description': fields.char("Description", size=128),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_political_affiliation()

class df_hr_classifier_employee_relative(osv.osv):
    """ Classifier of employee's relatives """
    _name = "df.hr.classifier.employee.relative"
    _description = "Employee's relatives"
    _columns = {
        'name': fields.char('Name', size=128, required=True, translate=True),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)','Name must be unique!'),
    ]

df_hr_classifier_employee_relative()

class df_hr_classifier_clothing_item(osv.osv):
    """ Classifier of clothing item types """
    _name = "df.hr.classifier.clothing.item"
    _description = "Clothing Item Type"
    _columns = {
        'name': fields.char('Name', size=128, required=True,),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_clothing_item()


class df_hr_classifier_antiquity_rank(osv.osv):
    """ Classifier of antiquity rank """
    _name = "df.hr.classifier.antiquity.rank"
    _description = "Antiquity Rank"

    _columns = {
        'name': fields.char('Name', size=128, required=True,),
        'initial_value': fields.integer("Initial Value", required=True,),
        'end_value': fields.integer("End Value", required=True,),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

    _order = 'initial_value'

    def _check_rank(self, cr, uid, ids, context=None):
        """ Checks that initial value must be lower than end value """
        reads = self.read(cr, uid, ids, ['initial_value','end_value'], None)
        for record in reads:
            if record['initial_value'] >= record['end_value']:
                return False
        return True

    def _check_rank_duplicity(self, cr, uid, ids, context=None):
        """ Checks that antiquity rank must be unique """
        if ids:
            older_ids=self.search(cr,uid,[('id','!=',ids[0])])
            reads = self.read(cr, uid, ids[0], ['initial_value','end_value'], None)
            for rank in self.browse(cr,uid,older_ids):
                if reads['initial_value'] == rank.initial_value and reads['end_value']==rank.end_value:
                    return False
        return True

    _constraints = [
                     (_check_rank, 'Error: Rank Incorrect. The Initial Value must be lower than End Value.', ['initial_value']),
                     (_check_rank_duplicity, 'This rank is registered already.', ['initial_value','end_value']),
                   ]
    _defaults = {
            'initial_value': 0,
            'end_value': 0,
    }


df_hr_classifier_antiquity_rank()

class df_hr_classifier_age_rank(osv.osv):
    """ Classifier of age rank """
    _name = "df.hr.classifier.age.rank"
    _description = "Age Rank"

    _columns = {
        'name': fields.char('Name', size=128, required=True,),
        'initial_value': fields.integer("Initial Value", required=True,),
        'end_value': fields.integer("End Value", required=True,),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

    _order = 'initial_value'

    def _check_rank(self, cr, uid, ids, context=None):
        """ Checks that initial value must be lower than end value """
        reads = self.read(cr, uid, ids, ['initial_value','end_value'], None)
        for record in reads:
            if record['initial_value'] >= record['end_value']:
                return False
        return True

    def _check_rank_duplicity(self, cr, uid, ids, context=None):
        """ Checks that age rank must be unique """
        if ids:
            older_ids=self.search(cr,uid,[('id','!=',ids[0])])
            reads = self.read(cr, uid, ids[0], ['initial_value','end_value'], None)
            for rank in self.browse(cr,uid,older_ids):
                if reads['initial_value'] == rank.initial_value and reads['end_value']==rank.end_value:
                    return False
        return True

    _constraints = [
                     (_check_rank, 'Error: Rank Incorrect. The Initial Value must be lower than End Value.', ['initial_rank']),
                     (_check_rank_duplicity, 'This rank is registered already.', ['initial_value','end_value']),
                   ]
    _defaults = {
            'initial_value': 0,
            'end_value': 0,
    }

df_hr_classifier_age_rank()

class df_hr_classifier_penalization(osv.osv):
    """ Classifier of penalizations """
    _name = "df.hr.classifier.penalization"
    _description = "Penalization"
    _columns = {
        'name': fields.char('Name', size=128, required=True,),
        'description': fields.char("Description", size=128),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_penalization()

class df_hr_classifier_military_location(osv.osv):
    """ Classifier of military locations """
    _name = "df.hr.classifier.military.location"
    _description = "Military Location"
    _columns = {
        'name': fields.char('Name', size=128, required=True,),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_military_location()

class df_hr_classifier_academic_category(osv.osv):
    """ Classifier of academic categories """
    _name = "df.hr.classifier.academic.category"
    _description = "Academic Category"
    _columns = {
        'name': fields.char('Name', size=128, required=True,),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_academic_category()

class df_hr_classifier_allergic(osv.osv):
    """ Classifier of allergic diseases """
    _name = "df.hr.classifier.allergic"
    _description = "Allergic"
    _columns = {
        'name': fields.char('Name', size=254, required=True),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_allergic()

class df_hr_classifier_chronic_disease(osv.osv):
    """ Classifier of chronic diseases """
    _name = "df.hr.classifier.chronic.disease"
    _description = "Chronic Disease"
    _columns = {
        'name': fields.char('Name', size=254, required=True),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_chronic_disease()


class df_hr_classifier_payroll_movement_type(osv.osv):
    """ Classifier of payroll movement types """
    _name = "df.hr.classifier.payroll.movement.type"
    _description = "Types of Payroll Movements"
    _columns = {
        'code': fields.char('Code', size=2, invisible = True,),
        'name': fields.char('Type', size=128, required=True,),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Type must be unique!'),
    ]

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
        to the domain's application
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove concepts that belong to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code',], context=context)
        for record in reads:
            code = record['code']
            if code and code in '1234567':
               raise osv.except_osv(_('Error'), _("You can not delete this type of payroll movement because it belongs to the domain's application!"))
        return super(df_hr_classifier_payroll_movement_type, self).unlink(cr, uid, ids, context=context)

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
                if code in '1234567':
                    raise osv.except_osv(_('Error'), _("You can not modify this type of payroll movement because it belongs to the domain's application!"))
        return super(df_hr_classifier_payroll_movement_type, self).write(cr, uid, ids, vals,context=context)

df_hr_classifier_payroll_movement_type()


class df_hr_classifier_payroll_movement_motive(osv.osv):
    """ Classifier of payroll movement motives """
    _name = "df.hr.classifier.payroll.movement.motive"
    _description = "Motives of Payroll Movements"
    _columns = {
        'code': fields.char('Code', size=32),
        'name': fields.char('Motive', size=128, required=True),
        'fluctuation':fields.boolean('Fluctuation affects', required=False),
    }

    _constraints = [
        (_check_unique, 'Motive must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Motive must be unique!'),
    ]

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
                if code in '0102030405060708090101112131415':
                    raise osv.except_osv(_('Error'), _("You can not modify this motive of payroll movement because it belongs to the domain's application!"))
        return super(df_hr_classifier_payroll_movement_motive, self).write(cr, uid, ids, vals,context=context)

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
        to the domain's application
        :see: For params see function ``unlink`` in orm.py
        :raise ValidateError: if user try to remove concepts that belong to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code',], context=context)
        for record in reads:
            code = record['code']
            if code and code in '0102030405060708090101112131415':
                raise osv.except_osv(_('Error'), _("You can not delete this motive of payroll movement because it belongs to the domain's application!"))
        return super(df_hr_classifier_payroll_movement_motive, self).unlink(cr, uid, ids, context=context)

df_hr_classifier_payroll_movement_motive()

class df_hr_classifier_driving_license_type(osv.osv):
    """ Classifier of driving license types """
    _name = "df.hr.classifier.driving.license.type"
    _description = "Driving License Types"
    _columns = {
        'name': fields.char('Type', size=32, required=True,),
        'description': fields.char('Description', size=256),
    }

    _constraints = [
        (_check_unique, 'Type must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Type must be unique!'),
    ]

df_hr_classifier_driving_license_type()

class df_hr_classifier_article(osv.osv):
    """ Classifier of articles """
    _name = "df.hr.classifier.article"
    _description = "Resoluteness and articles"
    _columns = {
        'name': fields.char('Name', size=32, required=True,),
    }

    _constraints = [
        (_check_unique, 'Type must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Type must be unique!'),
    ]

df_hr_classifier_article()


