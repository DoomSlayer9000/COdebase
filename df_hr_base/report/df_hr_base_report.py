# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
import tools
from osv import fields, osv
from tools.translate import _
from df_hr_base import df_hr_job

class df_hr_employee_per_gender_rpt(osv.osv):
    """ Report of employees by gender """
    _name = "df.hr.employee.per.gender.rpt"
    _description = "Employees per gender"
    _auto = False

    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        for id in ids:
            result = self._get_name(cr, uid, id, None, None, context=context)
            res.append((id, result[id]))
        return res

    def _get_name(self, cr, uid, ids, prop, unknow_none, context=None):
        """ Returns a dict of values containing ID=>name(gender) """
        if context is None:
            context = {}
        if not ids:
            return []
        LANG = {'Female':'Mujeres', 'Male':'Hombres'}
        res = {}
        for id in ids:
            cr.execute("SELECT e.name FROM public.df_hr_employee_per_gender_rpt e\
                        WHERE e.id = %s", (str(id),))
            records = cr.fetchone()
            name = records[0]
            if 'lang' in context and context['lang'].startswith('es_'):
                name = LANG[records[0]]
            res[id] = name
        return res

    def _get_employees(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Returns a dict of values containing ID=>employee IDs """
        res = {}
        for obj in self.browse(cr, uid, ids):
            if obj.id == 1:
                cr.execute("SELECT e.id FROM public.hr_employee e\
                            WHERE e.gender = 'female'")
            if obj.id == 2:
                cr.execute("SELECT e.id FROM public.hr_employee e\
                            WHERE e.gender = 'male'")
            records = cr.fetchall()
            emp_ids = [record[0] for record in records]
            res[obj.id] = emp_ids
        return res

    _columns = {
        'name': fields.function(_get_name, type='char', string='Gender'),
        'quantity': fields.integer('Qty of employees', readonly=True),
        'total': fields.integer('Total of employees', readonly=True),
        'employee_ids': fields.function(_get_employees, type='one2many', relation="hr.employee", string='Employees'),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_employee_per_gender_rpt')
        cr.execute("""create or replace view df_hr_employee_per_gender_rpt as (
                      SELECT
                           1 as id,
                          'Female' as name,
                          (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                        WHERE
                                          e.gender = 'female'
                                     )
                                ELSE 0
                          END) as quantity,
                          (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                     )
                                ELSE 0
                          END) as total
                       UNION
                       SELECT
                         2 as id,
                        'Male' as name,
                        (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                        WHERE
                                          e.gender = 'male'
                                     )
                                ELSE 0
                         END) as quantity,
                         (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                     )
                                ELSE 0
                          END) as total
                  )""")

df_hr_employee_per_gender_rpt()


class df_hr_employee_per_skin_color_rpt(osv.osv):
    """ Report of employees per skin color """
    _name = "df.hr.employee.per.skin.color.rpt"
    _description = "Employees per skin color"
    _auto = False

    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        for id in ids:
            result = self._get_name(cr, uid, id, None, None, context=context)
            res.append((id, result[id]))
        return res

    def _get_name(self, cr, uid, ids, prop, unknow_none, context=None):
        """ Returns a dict of values containing ID=>name(skin color) """
        if context is None:
            context = {}
        if not ids:
            return []
        SKIN = {'White':'Blanca', 'Black':'Negra', 'Mixed':'Mestiza'}
        res = {}
        for id in ids:
            cr.execute("SELECT e.name FROM public.df_hr_employee_per_skin_color_rpt e\
                        WHERE e.id = %s", (str(id),))
            records = cr.fetchone()
            name = records[0]
            if 'lang' in context and context['lang'].startswith('es_'):
                name = SKIN[records[0]]
            res[id] = name
        return res

    def _get_employees(self, cr, uid, ids, name=None, arg=None, context=None):
        """ Returns a dict of values containing ID=>employee IDs """
        res = {}
        SKIN_COLOR = {1:'white', 2:'mixed', 3:'black'}
        for obj in self.browse(cr, uid, ids):
            cr.execute("SELECT e.id FROM public.hr_employee e\
                        WHERE e.skin_color = %s", (SKIN_COLOR[obj.id],))
            records = cr.fetchall()
            emp_ids = [record[0] for record in records]
            res[obj.id] = emp_ids
        return res

    _columns = {
        'name': fields.function(_get_name, type='char', string='Skin Color'),
        'quantity': fields.integer('Qty of employees', readonly=True),
        'total': fields.integer('Total of employees', readonly=True),
        'employee_ids': fields.function(_get_employees, type='one2many', relation="hr.employee", string='Employees'),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_employee_per_skin_color_rpt')
        cr.execute("""create or replace view df_hr_employee_per_skin_color_rpt as (
                          SELECT
                           1 as id,
                          'White' as name,
                          (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                        WHERE
                                          e.skin_color = 'white'
                                     )
                                ELSE 0
                          END) as quantity,
                          (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                     )
                                ELSE 0
                          END) as total
                       UNION
                       SELECT
                         2 as id,
                        'Mixed' as name,
                        (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                        WHERE
                                          e.skin_color = 'mixed'
                                     )
                                ELSE 0
                         END) as quantity,
                         (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                     )
                                ELSE 0
                          END) as total
                          UNION
                          SELECT
                          3 as id,
                          'Black' as name,
                          (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                        WHERE
                                          e.skin_color = 'black'
                                     )
                                ELSE 0
                         END) as quantity,
                         (CASE WHEN True
                                THEN (
                                        SELECT
                                          count(e.id)
                                        FROM
                                          public.hr_employee e
                                     )
                                ELSE 0
                          END) as total
                          ORDER BY
                          id
                  )""")

df_hr_employee_per_skin_color_rpt()


class df_hr_employee_today_birthday_rpt(osv.osv):
    """ Report of employees that birthday date is today """
    _name = "df.hr.employee.today.birthday.rpt"
    _description = "Employees today birthday"
    _auto = False

    def _get_lang(self, cr, uid, ids, name=None, arg=None, context=None):
        lang = None
        if 'lang' in context:
            if context['lang'].startswith('es_'):
                lang = 'es'
            elif context['lang'].startswith('en_'):
                lang = 'en'
            else:
                lang = context['lang']
        return {}.fromkeys(ids, lang)

    _columns = {
        'name': fields.char('Full Name', size=256, readonly=True),
        'photo': fields.binary('Photo', readonly=True),
        'work_email': fields.char('Work email', size=256, readonly=True),
        'mobile': fields.char('Mobile', size=32, readonly=True),
        'position_id': fields.many2one('df.hr.position', 'Position', readonly=True),
        'department_id': fields.many2one('hr.department', 'Department', readonly=True),
        'lang': fields.function(_get_lang, type='char', string='Lang'),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_employee_today_birthday_rpt')
        cr.execute("""create or replace view df_hr_employee_today_birthday_rpt as (
                       select  e.id,
                               e.photo,
                               e.full_name as name,
                               e.position_id,
                               e.department_id,
                               e.work_email,
                               a.mobile
                       from
                           public.hr_employee e,
                           public.res_partner_address a
                       where
                          e.address_home_id = a.id and
                          date_part('month',e.birthday) = date_part('month',now()) and
                          date_part('day',e.birthday) = date_part('day',now())
                  )""")

    def view_employee_details(self, cr, uid, ids, context=None):
        """ Launch an wizard with the employee details """
        if context is None:
            context = {}
        employee_id = self.read(cr, uid, ids[0], ['id'])['id']
        models_data = self.pool.get('ir.model.data')
        # Get form and tree views
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_base', 'view_employee_form_inherit')
        return  {
                  'name':_('Employee'),
                  'context':context,
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'hr.employee',
                  'view_id': False,
                  'res_id': employee_id,
                  'views': [(form_view and form_view[1] or False, 'form')],
                  'type': 'ir.actions.act_window',

                }
        return res


df_hr_employee_today_birthday_rpt()

class df_hr_p1_model_rpt(osv.osv):
    """ P1 Model """
    _name = "df.hr.p1.model.rpt"
    _description = "P1 Model"
    _auto = False

    _columns = {
         'name': fields.char('Name', size=64, required=True,),
         'salarial_group_id': fields.many2one('df.hr.salarial.group', 'Salary Group'),
         'occupational_cat_id': fields.many2one("df.hr.classifier.occupational.category", 'Occupational Category'),
         'scholarly_level_id': fields.many2one('df.hr.classifier.scholarly.level', 'Scholarly Level'),
         'company_id':fields.many2one('res.company', 'Company'),
         'type_workforce': fields.many2one('df.hr.classifier.workforce.type', "Workforce Type"),
         'no_approved_job': fields.integer ('Approved'),
         'no_occupied_job': fields.integer('Occupied'),
         'no_vacancy_job': fields.integer("Vacancy"),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_p1_model_rpt')
        cr.execute("""create or replace view df_hr_p1_model_rpt as (
                      SELECT j.id, p.scholarly_level_id, j.no_approved_job, j.no_vacancy_job,
                             p.name, p.company_id, j.no_occupied_job,
                             p.salarial_group_id, j.occupational_cat_id,j.type_workforce
                      FROM hr_job j, df_hr_position p
                      WHERE j.position_id = p.id
                  )""")

df_hr_p1_model_rpt()

class df_hr_p2_model_rpt(osv.osv):
    """ P2 model """
    _name = "df.hr.p2.model.rpt"
    _description = "P2 Model"
    _auto = False

    _columns = {
         'name': fields.char('Name', size=64,),
         'position_id': fields.many2one('df.hr.position', 'Position'),
         'department_id': fields.many2one('hr.department', 'Department'),
         'salarial_group_id': fields.many2one('df.hr.salarial.group', 'Salary Group'),
         'occupational_cat_id': fields.many2one("df.hr.classifier.occupational.category", 'Occupational Category'),
         'scholarly_level_id': fields.many2one('df.hr.classifier.scholarly.level', 'Scholarly Level'),
         'state': fields.selection(df_hr_job.STATES, string='State'),
         'type_workforce': fields.many2one('df.hr.classifier.workforce.type', "Workforce Type"),
         'company_id':fields.many2one('res.company', 'Company'),
         'no_approved_job': fields.integer ('Approved'),
         'no_occupied_job': fields.integer('Occupied'),
         'no_vacancy_job': fields.integer("Vacancy"),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_p2_model_rpt')
        cr.execute("""create or replace view df_hr_p2_model_rpt as (
                      SELECT id, name, company_id, state, department_id, position_id, no_approved_job, no_vacancy_job,
                             scholarly_level_id, no_occupied_job, salarial_group_id,
                             occupational_cat_id,type_workforce
                      FROM hr_job
                  )""")

df_hr_p2_model_rpt()

