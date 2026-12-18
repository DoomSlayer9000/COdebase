'''
Created on 07/01/2013

@author: rrcruz
'''
import tools
from osv import fields, osv
from tools.translate import _


class df_hr_employee_per_gender_rpt(osv.osv):
    _inherit = "df.hr.employee.per.gender.rpt" 
    
    def _get_employees(self, cr, uid, ids, name=None, arg=None, context=None):
        res = {}
        for obj in self.browse(cr, uid, ids):             
            if obj.id == 1:
                cr.execute("SELECT e.id FROM public.hr_employee e\
                            WHERE e.gender = 'female' and e.status not in ('not_hired','in_hiring') and e.active = TRUE")
            if obj.id == 2:
                cr.execute("SELECT e.id FROM public.hr_employee e\
                            WHERE e.gender = 'male' and e.status not in ('not_hired','in_hiring') and e.active = TRUE")    
            records = cr.fetchall()
            emp_ids = [record[0] for record in records]
            res[obj.id] = emp_ids          
        return res
    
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
                                          e.gender = 'female' and e.status not in ('not_hired','in_hiring') and e.active = TRUE 
                                     ) 
                                ELSE 0
                          END) as quantity,
                          (CASE WHEN True 
                                THEN ( 
                                        SELECT 
                                          count(e.id)
                                        FROM 
                                          public.hr_employee e
                                        WHERE
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE  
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
                                          e.gender = 'male' and e.status not in ('not_hired','in_hiring') and e.active = TRUE 
                                     ) 
                                ELSE 0
                         END) as quantity,
                         (CASE WHEN True 
                                THEN ( 
                                        SELECT 
                                          count(e.id)
                                        FROM 
                                          public.hr_employee e
                                        WHERE
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE 
                                     ) 
                                ELSE 0
                          END) as total                   
                  )""")

df_hr_employee_per_gender_rpt()


class df_hr_employee_per_skin_color_rpt(osv.osv):
    _inherit = "df.hr.employee.per.skin.color.rpt" 
    
    def _get_employees(self, cr, uid, ids, name=None, arg=None, context=None):
        res = {}
        SKIN_COLOR = {1:'white',2:'mixed',3:'black'}
        for obj in self.browse(cr, uid, ids):             
            cr.execute("SELECT e.id FROM public.hr_employee e\
                        WHERE e.skin_color = %s and e.status not in ('not_hired','in_hiring') and e.active = TRUE",(SKIN_COLOR[obj.id],))
            records = cr.fetchall()
            emp_ids = [record[0] for record in records]
            res[obj.id] = emp_ids          
        return res
    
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
                                          e.skin_color = 'white' and 
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE 
                                     ) 
                                ELSE 0
                          END) as quantity,
                          (CASE WHEN True 
                                THEN ( 
                                        SELECT 
                                          count(e.id)
                                        FROM 
                                          public.hr_employee e
                                        WHERE
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE  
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
                                          e.skin_color = 'mixed' and 
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE 
                                     ) 
                                ELSE 0
                         END) as quantity,
                         (CASE WHEN True 
                                THEN ( 
                                        SELECT 
                                          count(e.id)
                                        FROM 
                                          public.hr_employee e
                                        WHERE
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE 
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
                                          e.skin_color = 'black' and 
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE  
                                     ) 
                                ELSE 0
                         END) as quantity,
                         (CASE WHEN True 
                                THEN ( 
                                        SELECT 
                                          count(e.id)
                                        FROM 
                                          public.hr_employee e
                                        WHERE
                                          e.status not in ('not_hired','in_hiring') and e.active = TRUE  
                                     ) 
                                ELSE 0
                          END) as total
                          ORDER BY
                          id                   
                  )""")           

df_hr_employee_per_skin_color_rpt()


class df_hr_employee_today_birthday_rpt(osv.osv):
    _inherit = "df.hr.employee.today.birthday.rpt" 
    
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
                          date_part('day',e.birthday) = date_part('day',now()) and 
                          e.status not in ('not_hired','in_hiring') and e.active = TRUE         
                  )""")                     

df_hr_employee_today_birthday_rpt()

