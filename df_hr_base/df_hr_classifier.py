#!/usr/bin/env python
#-*- coding: utf-8 -*-
'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import datetime
import time
from df_hr_utils import _check_unique

class df_hr_classifier_scholarly_level(osv.osv):
    """ Classifier of human resources scholarly levels """
    _name = "df.hr.classifier.scholarly.level"
    _description = "Human Resource Scholarly Level"
    _columns = {
        'code': fields.char('Code', size=3, required=False),
        'name': fields.char('Scholarly Level', size=32, required=True,),
    }
    _order = 'id'

    _constraints = [
        (_check_unique, 'The Scholarly Level must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'The Scholarly Level must be unique!')
    ]

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
            to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code'], context=context)
        for record in reads:
            code = record['code']
            if code and code in 'sg,ng,dg,tm,un':
                raise osv.except_osv(_('Error'), _("You can not delete this scholarly level because it belongs to the domain's application"))
        return super(df_hr_classifier_scholarly_level, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, values, context=None):
        """ Override function write to deny modifying concepts that belong
            to the domain's application
        """
        if 'code' not in values and 'name' in values:
            reads = self.read(cr, uid, ids, ['code'], context=context)
            for record in reads:
                code = record['code']
                if code and code in 'sg,ng,dg,tm,un':
                    raise osv.except_osv(_('Error'), _("You can not modify this scholarly level because it belongs to the domain's application"))
        return super(df_hr_classifier_scholarly_level, self).write(cr, uid, ids,values, context=context)

df_hr_classifier_scholarly_level()

class df_hr_classifier_workforce_type(osv.osv):
    """ Classifier of Company's Workforce Type """
    _name = "df.hr.classifier.workforce.type"
    _description = 'Company Workforce Type'
    _columns = {
        'name':  fields.char('Name', size=128, required=True),
        'company_id': fields.many2one('res.company', 'Company', required=True, ondelete='cascade'),
    }

    _constraints = [
        (_check_unique, 'The name must be unique!', ['name'])
    ]
    
    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'The name must be unique!'),
    ]

    _defaults = {
                'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.hr.classifier.workforce.type', context=c),
    }

df_hr_classifier_workforce_type()

class df_hr_classifier_occupational_category(osv.osv):
    """ Classifier of Human Resources Occupational Categories """
    _name = "df.hr.classifier.occupational.category"
    _description = "Human Resource Occupational Categories"
    _columns = {
        'code': fields.char('Code', size=3,),
        'name': fields.char('Name', size=32, required=True,),
    }
    _order = 'name'
    
    def _check_code(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('code',))
    
    _constraints = [
        (_check_unique, 'The name must be unique!', ['name']),
        (_check_code, 'The code must be unique!', ['code'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'The name must be unique!'),
         ('code_uniq', 'unique(code)', 'The code must be unique!'),
        ]

    def unlink(self, cr, uid, ids, context=None):
        """ Override function unlink to deny removing concepts that belong
            to the domain's application
        """
        reads = self.read(cr, uid, ids, ['code'], context=context)
        for record in reads:
            code = record['code']
            if code and code in 'ADM,DIR,DIS,EJE,OPR,SER,TEC':
                raise osv.except_osv(_('Error'), _("You can not delete this occupational category because it belongs to the domain's application"))
        return super(df_hr_classifier_occupational_category, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids,values, context=None):
        """ Override function write to deny modifying concepts that belong
            to the domain's application
        """
        if 'code' not in values:
            reads = self.read(cr, uid, ids, ['code'], context=context)
            for record in reads:
                code = record['code']
                if code and code in 'ADM,DIR,DIS,EJE,OPR,SER,TEC':
                    raise osv.except_osv(_('Error'), _("You can not modify this occupational category because it belongs to the domain's application"))
        return super(df_hr_classifier_occupational_category, self).write(cr, uid, ids,values, context=context)

df_hr_classifier_occupational_category()

class df_hr_classifier_academic_degree(osv.osv):
    """ Classifier of Academic Degrees """
    _name = 'df.hr.classifier.academic.degree'
    _description = 'Academic Degree'
    _columns = {
         'name': fields.char('Academic Degree', size=128, required=True, translate=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'The academic degree must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'The academic degree must be unique!'),
    ]

df_hr_classifier_academic_degree()

class df_hr_classifier_academic_title(osv.osv):
    """ Classifier of Academic Titles """
    _name = "df.hr.classifier.academic.title"
    _description = "Academic Title"
    _columns = {
        'name': fields.char('Name', size=128, required=True),
        'description': fields.char("Description", size=128),
        'academic_degree_id': fields.many2one("df.hr.classifier.academic.degree", "Academic Degree"),
    }

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

df_hr_classifier_academic_title()

