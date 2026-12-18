'''
Created on 10/06/2013

@author: hiram
'''
import time
import tools
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

from osv import fields, osv
from tools.translate import _
import netsvc

"""Nominatives"""
class df_hr_generals_report(osv.osv):
    _name = "df.hr.generals.report"
    _description = "Nominatives"
    _auto = False
    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'identification_id': fields.char('CI',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'code': fields.char('Employee Code', size = 30,readonly=True),
        'department': fields.char('Department', size = 30,readonly=True),
        'scholarly_level':fields.many2one('df.hr.classifier.scholarly.level', 'Scholarly Level', readonly=True),
        'academic_title_id':fields.many2one("df.hr.classifier.academic.title", "Academic Title", readonly=True),
        'occupational_category': fields.char('Occupational category', size = 30,readonly=True),
        'defense_location':fields.many2one('df.hr.classifier.military.location', 'Defense Location', readonly=True),
        'overpassed_medic_exam_date': fields.date('Overpassed Medic Exam Date', readonly=True),
        'blood_type':fields.char('Blood type', size=30, readonly=False),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_generals_report')
        cr.execute("""create or replace view df_hr_generals_report as (
           SELECT
              hr_employee.scholarly_level_id AS scholarly_level,
              hr_employee.defense_location AS defense_location,
              df_hr_employee_profession.academic_title_id AS academic_title_id,
              df_hr_classifier_occupational_category.name AS occupational_category,
              hr_employee.overpassed_medic_exam_date AS overpassed_medic_exam_date,
              hr_employee.blood_type AS blood_type,
              hr_employee.identification_id AS identification_id,
              hr_department.name AS department,
              resource_resource.code AS code,
              hr_employee.full_name AS emp_name,
              hr_employee.id AS id,
              'generals_report'::varchar(30) as name
           FROM public.hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
               inner join hr_department on (hr_employee.department_id = hr_department.id)
               inner join hr_contract on (hr_employee.contract_id = hr_contract.id)
               inner join hr_job on (hr_employee.job_id = hr_job.id)
               left outer join df_hr_position on (hr_contract.position_id = df_hr_position.id)
               left outer join df_hr_salarial_group on (df_hr_position.salarial_group_id = df_hr_salarial_group.id)
               left outer join df_hr_classifier_occupational_category on (hr_job.occupational_cat_id = df_hr_classifier_occupational_category.id)
               left outer join df_hr_employee_profession on (hr_employee.id = df_hr_employee_profession.employee_id AND df_hr_employee_profession.base_title = True)
        )""")

df_hr_generals_report()

class df_hr_professions_trades_report(osv.osv):
    _name = "df.hr.professions.trades.report"
    _description = "Nominatives Professions and trades"
    _auto = False

    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'identification_id': fields.char('CI',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'code':fields.char('Employee Code', size = 30,readonly=True),
        'department': fields.char('Department', size = 30,readonly=True),
        'profession':fields.char('Academic Title', size=128, readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_professions_trades_report')
        cr.execute("""create or replace view df_hr_professions_trades_report as (
           SELECT
              row_number() over (order by df_hr_classifier_academic_title.id asc) as id,
              hr_employee.identification_id AS identification_id,
              hr_department.name AS department,
              resource_resource.code AS code,
              hr_employee.full_name AS emp_name,
              df_hr_classifier_academic_title.name AS profession,
              'professions_trades_report'::varchar(30) as name
            FROM public.hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
               inner join hr_department on (hr_employee.department_id = hr_department.id)
               inner join hr_contract on (hr_employee.contract_id = hr_contract.id)
               left outer join df_hr_employee_profession on (hr_employee.id = df_hr_employee_profession.employee_id)
               left outer join df_hr_classifier_academic_title on (df_hr_employee_profession.academic_title_id = df_hr_classifier_academic_title.id)
        )""")
df_hr_professions_trades_report()



class df_hr_sizes_clothing_footwear_report(osv.osv):
    _name = "df.hr.sizes.clothing.footwear.report"
    _description = "Nominatives Sizes, clothing and footwear"
    _auto = False

    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'size':fields.char('Size', size=128, readonly=True),
        'clothing_item':fields.char('Clothing item', size=128, readonly=True),
        'code':fields.char('Employee Code', size = 30,readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_sizes_clothing_footwear_report')
        cr.execute("""create or replace view df_hr_sizes_clothing_footwear_report as (
           SELECT
              row_number() over (order by df_hr_classifier_clothing_item.id asc) as id,
              resource_resource.code AS code,
              hr_employee.full_name AS emp_name,
              df_hr_employee_clothing_item.size AS size,
              df_hr_classifier_clothing_item.name AS clothing_item,
              'sizes_clothing_footwear'::varchar(30) as name
            FROM public.hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
               inner join hr_department on (hr_employee.department_id = hr_department.id)
               inner join hr_contract on (hr_employee.contract_id = hr_contract.id)
               left outer join df_hr_employee_clothing_item on (hr_employee.id = df_hr_employee_clothing_item.employee_id)
               left outer join df_hr_classifier_clothing_item on (df_hr_employee_clothing_item.clothing_item_id = df_hr_classifier_clothing_item.id)
        )""")
df_hr_sizes_clothing_footwear_report()

class df_hr_diseases_report(osv.osv):
    _name = "df.hr.diseases.report"
    _description = "Nominatives Diseases"
    _auto = False

    _columns = {
        'code': fields.char('Employee Code', size = 30,readonly=True),
        'name': fields.char('Name',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'chronic_disease':fields.char('Chronic disease', size=128, readonly=True),
        'allergic':fields.char('Allergic', size=64, required=False, readonly=False),

    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_diseases_report')
        cr.execute("""create or replace view df_hr_diseases_report as (
           SELECT
              row_number() over (order by df_hr_classifier_chronic_disease.id asc) as id,
               resource_resource.code AS code,
              hr_employee.full_name AS emp_name,
              df_hr_classifier_chronic_disease.name AS chronic_disease,
              df_hr_classifier_allergic.name AS allergic,
              'diseases'::varchar(30) as name
            FROM public.hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
               inner join hr_department on (hr_employee.department_id = hr_department.id)
               inner join hr_contract on (hr_employee.contract_id = hr_contract.id)
               left outer join df_hr_employee_chronic_disease on (hr_employee.id = df_hr_employee_chronic_disease.employee_id)
               left outer join df_hr_classifier_chronic_disease on (df_hr_employee_chronic_disease.chronic_disease_id = df_hr_classifier_chronic_disease.id)
               left outer join df_hr_employee_allergic on (hr_employee.id = df_hr_employee_allergic.employee_id)
               left outer join df_hr_classifier_allergic on (df_hr_employee_allergic.allergic_id = df_hr_classifier_allergic.id)
        )""")
df_hr_diseases_report()

class df_hr_political_integration_report(osv.osv):
    _name = "df.hr.political.integration.report"
    _description = "Nominatives Political affiliation"
    _auto = False

    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'code': fields.char('Employee Code', size = 30,readonly=True),
        'department_name': fields.char('Department', size = 30,readonly=True),
        'political_affiliation':fields.char('Political affiliation', size=128, readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_political_integration_report')
        cr.execute("""create or replace view df_hr_political_integration_report as (
           SELECT
                row_number() over (order by df_hr_classifier_political_affiliation.id asc) as id,
                hr_employee.full_name AS emp_name,
                resource_resource.code AS code,
                hr_department.name AS department_name,
                df_hr_classifier_political_affiliation.name AS political_affiliation,
                'political_integration'::varchar(30) as name
            FROM public.hr_employee
                inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
                inner join hr_department on (hr_employee.department_id = hr_department.id)
                left outer join df_hr_employee_political_affiliation on (hr_employee.id = df_hr_employee_political_affiliation.employee_id)
                left outer join df_hr_classifier_political_affiliation on (df_hr_employee_political_affiliation.political_aff_id = df_hr_classifier_political_affiliation.id)
        )""")
df_hr_political_integration_report()

class df_hr_age_rank_report(osv.osv):
    _name = "df.hr.age.rank.report"
    _description = "Nominatives Age rank"
    _auto = False

    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'code': fields.char('Employee Code', size = 30,readonly=True),
        'department_name': fields.char('Department', size = 30,readonly=True),
        'age_rank':fields.char('Age rank', size=64, readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_age_rank_report')
        cr.execute("""create or replace view df_hr_age_rank_report as (
           SELECT
              row_number() over (order by df_hr_classifier_age_rank.id asc) as id,
              hr_employee.full_name AS emp_name,
              resource_resource.code AS code,
              hr_department.name AS department_name,
              df_hr_classifier_age_rank.name AS age_rank,
              'age_rank'::varchar(30) as name
            FROM public.hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
               inner join hr_department on (hr_employee.department_id = hr_department.id)
               left outer join df_hr_classifier_age_rank on (hr_employee.age between df_hr_classifier_age_rank.initial_value AND df_hr_classifier_age_rank.end_value)
        )""")
df_hr_age_rank_report()

class df_hr_antiquity_rank_report(osv.osv):
    _name = "df.hr.antiquity.rank.report"
    _description = "Nominatives Antiquity rank"
    _auto = False

    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'code': fields.char('Employee Code', size = 30,readonly=True),
        'department_name': fields.char('Department', size = 30,readonly=True),
        'antiquity_rank':fields.char('Antiquity rank', size=64, readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_antiquity_rank_report')
        cr.execute("""create or replace view df_hr_antiquity_rank_report as (
           SELECT
              row_number() over (order by df_hr_classifier_antiquity_rank.id asc) as id,
              hr_employee.full_name AS emp_name,
              resource_resource.code AS code,
              hr_department.name AS department_name,
              df_hr_classifier_antiquity_rank.name AS antiquity_rank,
              'antiquity_rank'::varchar(30) as name
            FROM public.hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
               inner join hr_department on (hr_employee.department_id = hr_department.id)
               left outer join df_hr_classifier_antiquity_rank on (hr_employee.antiquity between df_hr_classifier_antiquity_rank.initial_value AND df_hr_classifier_antiquity_rank.end_value)
        )""")
df_hr_antiquity_rank_report()

class df_hr_employee_article_position_report(osv.osv):
    _name = "df.hr.employee.article.position.report"
    _description = "Nominatives Employee in position by article"
    _auto = False

    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'code': fields.char('Employee Code', size = 30,readonly=True),
        'department_name': fields.char('Department', size = 30,readonly=True),
        'position_name': fields.char('Position', size = 30,readonly=True),
        'article_name': fields.char('Article', size = 30,readonly=True),
        'date_start': fields.date('From'),
        'date_end': fields.date('To'),
        'observations': fields.char('Department', size = 30,readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_employee_article_position_report')
        cr.execute("""create or replace view df_hr_employee_article_position_report as (
           SELECT
              row_number() over (order by df_hr_employee_article_position.id asc) as id,
              resource_resource.code AS code,
              hr_employee.full_name AS emp_name,
              hr_department.name AS department_name,
              df_hr_position.name AS position_name,
              df_hr_classifier_article.name AS article_name,
              df_hr_employee_article_position.date_end AS date_end,
              df_hr_employee_article_position.date_start AS date_start,
              df_hr_employee_article_position.observations AS observations,
              'employee_article_position'::varchar(30) as name
            FROM hr_employee
              inner join resource_resource on (hr_employee.resource_id = resource_resource.id)
              left outer join df_hr_employee_article_position on (hr_employee.id = df_hr_employee_article_position.employee_id)
              inner join hr_department on (hr_employee.department_id = hr_department.id)
              left outer join df_hr_position on (df_hr_employee_article_position.position_id = df_hr_position.id)
              left outer join df_hr_classifier_article on (df_hr_employee_article_position.article_id = df_hr_classifier_article.id)
        )""")
df_hr_employee_article_position_report()
"""End Nominatives"""

class df_hr_statistical_report(osv.osv):
    _name = "df.hr.statistical.report"
    _description = "Statistical Report"
    _auto = False
    _rec_name = 'department_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'scholarly_level_id':fields.many2one('df.hr.classifier.scholarly.level', 'Scholarly Level', readonly=True),
        'occupational_category': fields.char('Occupational category', size = 32,readonly=True),
        'salarial_group': fields.char('Salarial Group', size = 10,readonly=True),
        'skin_color': fields.selection([ ('white', 'White'),('black', 'Black'),('mixed', 'Mixed')],'Skin Color',readonly=True),
        'blood_type': fields.selection([('o+','O+'),('a+','A+'),('b+','B+'),('ab+','AB+'),('o-','O-'),('a-','A-'),('b-','B-'),('ab-','AB-')],"Blood type",readonly=True),
        'defense_location':fields.many2one('df.hr.classifier.military.location', 'Defense Location', readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_statistical_report')
        cr.execute("""create or replace view df_hr_statistical_report as (
             SELECT
                min(hr_employee.id) as id,
                hr_employee.department_id as department_id,
                sum(case when hr_employee.gender = 'male' then 1 end) as male,
                sum(case when hr_employee.gender = 'female' then 1 end) as female,
                sum(case when hr_employee.gender is null then 1 end) as undefined,
                count(*) as total,
                hr_employee.scholarly_level_id as scholarly_level_id,
                df_hr_classifier_occupational_category.name as occupational_category,
                df_hr_salarial_group.name as salarial_group,
                hr_employee.skin_color as skin_color,
                hr_employee.blood_type as blood_type,
                hr_employee.defense_location as defense_location
            FROM hr_employee
                left outer join hr_job on (hr_employee.job_id = hr_job.id)
                left outer join df_hr_position on (hr_employee.position_id = df_hr_position.id)
                left outer join df_hr_salarial_group on (df_hr_position.salarial_group_id = df_hr_salarial_group.id)
                left outer join df_hr_classifier_occupational_category on (hr_job.occupational_cat_id = df_hr_classifier_occupational_category.id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                df_hr_classifier_occupational_category.id,
                df_hr_salarial_group.id,
                hr_employee.scholarly_level_id,
                df_hr_salarial_group.name,
                df_hr_classifier_occupational_category.name,
                hr_employee.skin_color,
                hr_employee.blood_type,
                hr_employee.defense_location
        )""")

df_hr_statistical_report()

class df_hr_contract_statistical_report(osv.osv):
    _name = "df.hr.contract.statistical.report"
    _description = "Contract type"
    _auto = False
    _rec_name = 'department_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'contract_type': fields.char('Type', size=64,readonly=True)
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_contract_statistical_report')
        cr.execute("""create or replace view df_hr_contract_statistical_report as (
           SELECT
               row_number() over (order by hr_contract_type.id asc) as id,
               hr_employee.department_id as department_id,
               sum(case when hr_employee.gender = 'male' then 1 end) as male,
               sum(case when hr_employee.gender = 'female' then 1 end) as female,
               sum(case when hr_employee.gender is null then 1 end) as undefined,
               count(*) as total,
               hr_contract_type.name as contract_type
            FROM hr_employee
               inner join hr_contract on (hr_employee.id = hr_contract.employee_id)
               inner join hr_contract_type on (hr_contract.type_id = hr_contract_type.id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                hr_contract_type.id,
                hr_contract_type.name
        )""")
df_hr_contract_statistical_report()

class df_hr_age_rank_statistical_report(osv.osv):
    _name = "df.hr.age.rank.statistical.report"
    _description = "Age rank"
    _auto = False
    _rec_name = 'age_rank'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'age_rank':fields.many2one('df.hr.classifier.age.rank','Age rank', readonly=True),
        'occupational_category': fields.char('Occupational category', size = 32,readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_age_rank_statistical_report')
        cr.execute("""create or replace view df_hr_age_rank_statistical_report as (
           SELECT
               row_number() over (order by df_hr_classifier_age_rank.id asc) as id,
               hr_employee.department_id as department_id,
               sum(case when hr_employee.gender = 'male' then 1 end) as male,
               sum(case when hr_employee.gender = 'female' then 1 end) as female,
               sum(case when hr_employee.gender is null then 1 end) as undefined,
               count(*) as total,
               df_hr_classifier_age_rank.id AS age_rank,
               df_hr_classifier_occupational_category.name as occupational_category
            FROM hr_employee
               left outer join df_hr_classifier_age_rank on (hr_employee.age between df_hr_classifier_age_rank.initial_value AND df_hr_classifier_age_rank.end_value)
               left outer join hr_job on (hr_employee.job_id = hr_job.id)
               left outer join df_hr_position on (hr_employee.position_id = df_hr_position.id)
               left outer join df_hr_salarial_group on (df_hr_position.salarial_group_id = df_hr_salarial_group.id)
               left outer join df_hr_classifier_occupational_category on (hr_job.occupational_cat_id = df_hr_classifier_occupational_category.id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                df_hr_classifier_age_rank.id,
                df_hr_classifier_occupational_category.name
        )""")
df_hr_age_rank_statistical_report()

class df_hr_antiquity_rank_statistical_report(osv.osv):
    _name = "df.hr.antiquity.rank.statistical.report"
    _description = "Antiquity rank"
    _auto = False
    _rec_name = 'antiquity_rank'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'antiquity_rank':fields.many2one('df.hr.classifier.antiquity.rank','Antiquity rank', readonly=True),
        'occupational_category': fields.char('Occupational category', size = 32,readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_antiquity_rank_statistical_report')
        cr.execute("""create or replace view df_hr_antiquity_rank_statistical_report as (
           SELECT
               row_number() over (order by df_hr_classifier_antiquity_rank.id asc) as id,
               hr_employee.department_id as department_id,
               sum(case when hr_employee.gender = 'male' then 1 end) as male,
               sum(case when hr_employee.gender = 'female' then 1 end) as female,
               sum(case when hr_employee.gender is null then 1 end) as undefined,
               count(*) as total,
               df_hr_classifier_antiquity_rank.id AS antiquity_rank,
               df_hr_classifier_occupational_category.name as occupational_category
            FROM hr_employee
               left outer join hr_job on (hr_employee.job_id = hr_job.id)
               left outer join df_hr_classifier_antiquity_rank on (hr_employee.antiquity between df_hr_classifier_antiquity_rank.initial_value AND df_hr_classifier_antiquity_rank.end_value)
               left outer join df_hr_position on (hr_employee.position_id = df_hr_position.id)
               left outer join df_hr_salarial_group on (df_hr_position.salarial_group_id = df_hr_salarial_group.id)
               left outer join df_hr_classifier_occupational_category on (hr_job.occupational_cat_id = df_hr_classifier_occupational_category.id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                df_hr_classifier_antiquity_rank.id,
                df_hr_classifier_occupational_category.name
        )""")
df_hr_antiquity_rank_statistical_report()

class df_hr_professions_statistical_report(osv.osv):
    _name = "df.hr.professions.statistical.report"
    _description = "Professions"
    _auto = False
    _rec_name = 'academic_title_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'academic_title_id':fields.many2one("df.hr.classifier.academic.title", "Profession", readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_professions_statistical_report')
        cr.execute("""create or replace view df_hr_professions_statistical_report as (
           SELECT
              row_number() over (order by df_hr_employee_profession.id asc) as id,
              hr_employee.department_id as department_id,
              sum(case when hr_employee.gender = 'male' then 1 end) as male,
              sum(case when hr_employee.gender = 'female' then 1 end) as female,
              sum(case when hr_employee.gender is null then 1 end) as undefined,
              count(*) as total,
              df_hr_employee_profession.academic_title_id as academic_title_id
            FROM hr_employee
               left outer join df_hr_employee_profession on (hr_employee.id = df_hr_employee_profession.employee_id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                df_hr_employee_profession.id,
                df_hr_employee_profession.academic_title_id
        )""")
df_hr_professions_statistical_report()

class df_hr_disease_statistical_report(osv.osv):
    _name = "df.hr.disease.statistical.report"
    _description = "Diseases"
    _auto = False
    _rec_name = 'department_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'chronic_disease':fields.many2one('df.hr.classifier.chronic.disease','Disease',readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_disease_statistical_report')
        cr.execute("""create or replace view df_hr_disease_statistical_report as (
        SELECT
            row_number() over (order by df_hr_classifier_chronic_disease.id asc) as id,
            hr_employee.department_id as department_id,
            sum(case when hr_employee.gender = 'male' then 1 end) as male,
            sum(case when hr_employee.gender = 'female' then 1 end) as female,
            sum(case when hr_employee.gender is null then 1 end) as undefined,
            count(*) as total,
            df_hr_classifier_chronic_disease.id as chronic_disease
        FROM hr_employee
            inner join df_hr_employee_chronic_disease on (hr_employee.id = df_hr_employee_chronic_disease.employee_id)
            inner join df_hr_classifier_chronic_disease on (df_hr_employee_chronic_disease.chronic_disease_id = df_hr_classifier_chronic_disease.id)
        WHERE not hr_employee.status in ('not_hired','in_hiring')
        GROUP BY
            hr_employee.department_id,
            df_hr_classifier_chronic_disease.id
        )""")
df_hr_disease_statistical_report()

class df_hr_allergic_statistical_report(osv.osv):
    _name = "df.hr.allergic.statistical.report"
    _description = "Allergies"
    _auto = False
    _rec_name = 'department_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'allergic':fields.many2one('df.hr.classifier.allergic','Allergie',readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_allergic_statistical_report')
        cr.execute("""create or replace view df_hr_allergic_statistical_report as (
        SELECT
            row_number() over (order by df_hr_classifier_allergic.id asc) as id,
            hr_employee.department_id as department_id,
            sum(case when hr_employee.gender = 'male' then 1 end) as male,
            sum(case when hr_employee.gender = 'female' then 1 end) as female,
            sum(case when hr_employee.gender is null then 1 end) as undefined,
            count(*) as total,
            df_hr_classifier_allergic.id as allergic
        FROM hr_employee
            inner join df_hr_employee_allergic on (hr_employee.id = df_hr_employee_allergic.employee_id)
            inner join df_hr_classifier_allergic on (df_hr_employee_allergic.allergic_id = df_hr_classifier_allergic.id)
        WHERE not hr_employee.status in ('not_hired','in_hiring')
        GROUP BY
            hr_employee.department_id,
            df_hr_classifier_allergic.id
        )""")
df_hr_allergic_statistical_report()

class df_hr_political_affiliation_statistical_report(osv.osv):
    _name = "df.hr.political.affiliation.statistical.report"
    _description = "Political affiliation"
    _auto = False
    _rec_name = 'department_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'political_affiliation':fields.many2one('df.hr.classifier.political.affiliation','Political affiliation',readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_political_affiliation_statistical_report')
        cr.execute("""create or replace view df_hr_political_affiliation_statistical_report as (
           SELECT
                row_number() over (order by df_hr_classifier_political_affiliation.id asc) as id,
                hr_employee.department_id as department_id,
                sum(case when hr_employee.gender = 'male' then 1 end) as male,
                sum(case when hr_employee.gender = 'female' then 1 end) as female,
                sum(case when hr_employee.gender is null then 1 end) as undefined,
                count(*) as total,
                df_hr_classifier_political_affiliation.id as political_affiliation
            FROM hr_employee
                inner join df_hr_employee_political_affiliation on (hr_employee.id = df_hr_employee_political_affiliation.employee_id)
                left outer join df_hr_classifier_political_affiliation on (df_hr_employee_political_affiliation.political_aff_id = df_hr_classifier_political_affiliation.id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                df_hr_classifier_political_affiliation.id
        )""")
df_hr_political_affiliation_statistical_report()

class df_hr_clothing_statistical_report(osv.osv):
    _name = "df.hr.clothing.statistical.report"
    _description = "Clothing and shoe sizes"
    _auto = False
    _rec_name='department_id'

    _columns = {
        'male': fields.integer('Male Gender', readonly=True),
        'female': fields.integer('Female Gender', readonly=True),
        'undefined': fields.integer('Undefined Gender', readonly=True),
        'total': fields.integer('Total', readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'size':fields.char('Size', size=128, readonly=True),
        'clothing_item':fields.many2one('df.hr.classifier.clothing.item','Clothing item', readonly=True)
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_clothing_statistical_report')
        cr.execute("""create or replace view df_hr_clothing_statistical_report as (
            SELECT
                row_number() over (order by df_hr_employee_clothing_item.id asc) as id,
                hr_employee.department_id as department_id,
                sum(case when hr_employee.gender = 'male' then 1 end) as male,
                sum(case when hr_employee.gender = 'female' then 1 end) as female,
                sum(case when hr_employee.gender is null then 1 end) as undefined,
                count(*) as total,
                df_hr_employee_clothing_item.size as size,
                df_hr_classifier_clothing_item.id as clothing_item
            FROM hr_employee
               inner join df_hr_employee_clothing_item on (hr_employee.id = df_hr_employee_clothing_item.employee_id)
               inner join df_hr_classifier_clothing_item on (df_hr_employee_clothing_item.clothing_item_id = df_hr_classifier_clothing_item.id)
            WHERE not hr_employee.status in ('not_hired','in_hiring')
            GROUP BY
                hr_employee.department_id,
                df_hr_employee_clothing_item.id,
                df_hr_classifier_clothing_item.id,
                df_hr_employee_clothing_item.size
        )""")
df_hr_clothing_statistical_report()


class df_hr_salary_report(osv.osv):
    _name = "df.hr.salary.report"
    _description = "Wage fund approved and executed"
    _auto = False
    _rec_name='salary_group_id'

    def _get_executed(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for salary_id in ids:
            executed = 0
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved')],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                salary_group_id = self.read(cr,uid,salary_id,['salary_group_id'])['salary_group_id'][0]
                if contract.salarial_group_id.id == salary_group_id:
                    executed+=1
            res.update({salary_id:executed})
        return res

    def _get_total_executed(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for salary_id in ids:
            executed = self.read(cr,uid,salary_id,['executed'])['executed']
            salary = self.read(cr,uid,salary_id,['salary'])['salary']
            res.update({salary_id:executed*salary})
        return res

    def _get_approved(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for salary_id in ids:
            approved = 0
            salary_group_id = self.read(cr,uid,salary_id,['salary_group_id'])['salary_group_id'][0]
            job_ids = self.pool.get('hr.job').search(cr,uid,[('position_id.salarial_group_id.id','=',salary_group_id)],context=context)
            for job in self.pool.get('hr.job').browse(cr,uid,job_ids,context=context):
                approved+=job.no_approved_job
            res.update({salary_id:approved})
        return res

    def _get_total_approved(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for salary_id in ids:
            approved = self.read(cr,uid,salary_id,['approved'])['approved']
            salary = self.read(cr,uid,salary_id,['salary'])['salary']
            res.update({salary_id:approved*salary})
        return res

    def _get_not_executed(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for salary_id in ids:
            total_approved = self.read(cr,uid,salary_id,['total_approved'])['total_approved']
            total_executed = self.read(cr,uid,salary_id,['total_executed'])['total_executed']
            res.update({salary_id:total_approved-total_executed})
        return res

    _columns = {
        'category_id': fields.many2one('df.hr.classifier.occupational.category','Occupational category',readonly=True),
        'salary_group_id': fields.many2one('df.hr.salarial.group','Salary group',readonly=True),
        'salary': fields.float('Basic salary', readonly=True),
        'approved': fields.function(_get_approved,type='integer',string='Approved', readonly=True),
        'total_approved': fields.function(_get_total_approved,type='float',string='Total approved', readonly=True),
        'executed': fields.function(_get_executed,type='integer',string='Executed', readonly=True),
        'total_executed': fields.function(_get_total_executed,type='float',string='Total executed', readonly=True),
        'not_executed': fields.function(_get_not_executed,type='float',string='Not executed', readonly=True)
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_salary_report')
        cr.execute("""create or replace view df_hr_salary_report as (
            SELECT DISTINCT ON (df_hr_salarial_group.id, df_hr_salary_group_occup_cat_relation.occup_cat_id)
                df_hr_salarial_group.id as salary_group_id,
                df_hr_salary_group_occup_cat_relation.occup_cat_id as category_id,
                df_hr_salarial_group.salary as salary,
                row_number() over (order by df_hr_salarial_group.id asc) as id
            FROM
                public.df_hr_salarial_group,
                df_hr_salary_group_occup_cat_relation
            WHERE df_hr_salarial_group.id = df_hr_salary_group_occup_cat_relation.salary_id
            ORDER BY
                df_hr_salarial_group.id,
                df_hr_salary_group_occup_cat_relation.occup_cat_id
        )""")

    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        res = super(df_hr_salary_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        for x in res:
            group_ids = self.search(cr,uid,x['__domain'],context=context)
            vals = {'approved':0,'total_approved':0.0,'executed':0,'total_executed': 0.0,'not_executed':0.0}
            for this in group_ids:
                read = self.read(cr,uid,this,['approved','total_approved','executed','total_executed','not_executed'],context=context)
                vals['approved']+=read['approved']
                vals['total_approved']+=read['total_approved']
                vals['executed']+=read['executed']
                vals['total_executed']+=read['total_executed']
                vals['not_executed']+=read['not_executed']
            x.update(vals)
        return res
df_hr_salary_report()

class df_hr_qualified_workforce_report(osv.osv):
    _name = "df.hr.qualified.workforce.report"
    _description = "Qualified workforce"
    _auto = False
    _rec_name='salary_group_id'

    def _get_cover(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            executed = 0
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved')],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
                if contract.job_id.occupational_cat_id.id == category_id:
                    executed+=1
            res.update({id:executed})
        return res

    def _get_approved(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            approved = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            job_ids = self.pool.get('hr.job').search(cr,uid,[('occupational_cat_id.id','=',category_id)],context=context)
            for job in self.pool.get('hr.job').browse(cr,uid,job_ids,context=context):
                approved+=job.no_approved_job
            res.update({id:approved})
        return res

    def _get_percent_cover(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            total_approved = self.read(cr,uid,id,['approved'])['approved']
            total_executed = self.read(cr,uid,id,['cover'])['cover']
            res.update({id:float(total_executed)*100/float(total_approved) if total_executed>0 else 0.0})
        return res

    def _get_sixth(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            sixth = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('job_id.occupational_cat_id.id','=',category_id)],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                if contract.employee_id.scholarly_level_id and contract.employee_id.scholarly_level_id.code == 'sg':
                    sixth+=1
            res.update({id:sixth})
        return res

    def _get_ninth(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            ninth = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('job_id.occupational_cat_id.id','=',category_id)],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                if contract.employee_id.scholarly_level_id and contract.employee_id.scholarly_level_id.code == 'ng':
                    ninth+=1
            res.update({id:ninth})
        return res

    def _get_twelfth(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            twelfth = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('job_id.occupational_cat_id.id','=',category_id)],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                if contract.employee_id.scholarly_level_id and contract.employee_id.scholarly_level_id.code == 'dg':
                    twelfth+=1
            res.update({id:twelfth})
        return res

    def _get_technician(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            technician = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('job_id.occupational_cat_id.id','=',category_id)],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                if contract.employee_id.scholarly_level_id and contract.employee_id.scholarly_level_id.code == 'tm':
                    technician+=1
            res.update({id:technician})
        return res

    def _get_university(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            university = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('job_id.occupational_cat_id.id','=',category_id)],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                if contract.employee_id.scholarly_level_id and contract.employee_id.scholarly_level_id.code == 'un':
                    university+=1
            res.update({id:university})
        return res

    def _get_others(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            others = 0
            category_id = self.read(cr,uid,id,['category_id'])['category_id'][0]
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('state','=','approved'),('job_id.occupational_cat_id.id','=',category_id)],context=context)
            for contract in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context=context):
                if contract.employee_id.scholarly_level_id and contract.employee_id.scholarly_level_id.code not in 'un,tm,dg,ng,sg':
                    others+=1
            res.update({id:others})
        return res

    _columns = {
        'category_id': fields.many2one('df.hr.classifier.occupational.category','Occupational category',readonly=True),
        'approved': fields.function(_get_approved,type='integer',string='Approved', readonly=True),
        'cover': fields.function(_get_cover,type='integer',string='Cover', readonly=True),
        'sixth': fields.function(_get_sixth,type='integer',string='Sixth grade', readonly=True),
        'ninth': fields.function(_get_ninth,type='integer',string='Ninth grade', readonly=True),
        'twelfth': fields.function(_get_twelfth,type='integer',string='Twelfth grade', readonly=True),
        'technician': fields.function(_get_technician,type='integer',string='Technician', readonly=True),
        'university': fields.function(_get_university,type='integer',string='University', readonly=True),
        'others': fields.function(_get_others,type='integer',string='Others', readonly=True),
        'percent_cover': fields.function(_get_percent_cover,type='float',string='Percent cover', readonly=True)
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_qualified_workforce_report')
        cr.execute("""create or replace view df_hr_qualified_workforce_report as (
            SELECT
                df_hr_classifier_occupational_category.id as category_id,
                row_number() over (order by df_hr_classifier_occupational_category.id asc) as id
            FROM
                public.df_hr_classifier_occupational_category
            ORDER BY
                df_hr_classifier_occupational_category.id
        )""")

df_hr_qualified_workforce_report()
