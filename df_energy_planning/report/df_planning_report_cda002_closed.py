# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime

class df_planning_report_cda002_closed(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_planning_report_cda002_closed, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
            'get_data3': self.get_data3,
 
        })
 
 
 
    def get_data(self,form):
        data = {}
 
        year = form['year']
        month = form['month'] 
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
        sql = """  SELECT year, month, type_id, df_energy_type.name,  product_uom.name as desc_um,
                          case when month = 1 then 'Enero'
                               when month = 2 then 'Febrero'
                               when month = 3 then 'Marzo'
                               when month = 4 then 'Abril'
                               when month = 5 then 'Mayo'
                               when month = 6 then 'Junio'
                               when month = 7 then 'Julio'
                               when month = 8 then 'Agosto'
                               when month = 9 then 'Septiembre'
                               when month = 10 then 'Octubre'
                               when month = 11 then 'Noviembre'
                               when month = 12 then 'Diciembre'
                          end as desc_month 
                    FROM df_energy_planning_cda002
                    inner join df_energy_type on df_energy_planning_cda002.type_id = df_energy_type.id
                    JOIN product_uom ON df_energy_type.uom_id = product_uom.id
                    WHERE df_energy_planning_cda002.company_id = """ + str(company_id) + """ and  year = """ + str(year) + """ and month = """ + str(month) + """ 
                    group by  year, month, type_id, df_energy_type.name, product_uom.name
                    order by  year, month, type_id  """

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))
       
        return data
 
    def get_data2(self,form, type):
        data = {}
  
        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
  
        sql = """ SELECT year, month, princ.activity_id, /*princ.idempresa,*/ princ.type_id, df_energy_activities_company.name as desc_act, df_energy_type.name as desc_type, product_uom.name as desc_um, 
                       consume_real, activity_real, activity_plan, consume_plan,
                       (select round(coalesce(sum(consume_real),0) ,3)
                        from df_energy_planning_cda002
                        where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                               and /*his_cda002.idempresa = princ.idempresa  and*/ month between 1 and """ + str(month) + """
                               and year = """ + str(year) + """ ) as acum_realconsume,
                       (select round(coalesce(sum(activity_real),0) ,3)
                        from df_energy_planning_cda002
                        where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                               and /*his_cda002.idempresa = princ.idempresa  and*/ month between 1 and """ + str(month) + """
                               and year = """ + str(year) + """) as  acum_realact,
                       case when not (coalesce(activity_plan, 0) = 0)
                            then consume_plan / activity_plan
                            else 0
                       end as ind_plan, 
                       case when not (coalesce(activity_real,0) = 0)
                            then consume_real / activity_real
                            else 0
                       end as ind_real,
                       case when not (coalesce((select round(coalesce(sum(activity_real),0) ,3) 
                                                from df_energy_planning_cda002
                                                where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                                                  and /*his_cda002.idempresa = princ.idempresa  and*/ month between 1 and """ + str(month) + """
                                                  and year = """ + str(year) + """),0) =0)
                            then (select round(coalesce(sum(consume_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                                        and /*his_cda002.idempresa = princ.idempresa  and*/ month between 1 and """ + str(month) + """
                                        and year = """ + str(year) + """) / 
                                 (select round(coalesce(sum(activity_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                                        and /*his_cda002.idempresa = princ.idempresa  and*/ month between 1 and """ + str(month) + """
                                        and year = """ + str(year) + """ ) 
                            else 0
                       end as ind_acum,
                       case when not (coalesce(activity_real,0) = 0) and not (coalesce(activity_plan, 0) = 0) and not (coalesce(consume_plan, 0) = 0)
                            then (consume_real / activity_real) /(consume_plan / activity_plan)
                            else 0
                       end as ind         
                FROM df_energy_planning_cda002 as princ
                inner join df_energy_activities_company on princ.activity_id = df_energy_activities_company.id
                inner join df_energy_type on princ.type_id = df_energy_type.id
                JOIN product_uom ON df_energy_activities_company.um = product_uom.id
                WHERE princ.company_id = """ + str(company_id) + """ and  year = """ + str(year) + " and month = " + str(month) + " and princ.type_id = " + str(type) + """
                Order by  princ.type_id, princ.activity_id """
#                 
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data
    
    def get_data3(self,form, type):
        data = {}

        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
        sql = """ select year, month, type_id,  consume_real,  activity_real, activity_plan, consume_plan,
                       case when not (coalesce(activity_plan, 0) = 0)
                            then consume_plan / activity_plan
                            else 0
                       end as ind_plan, 
                       case when not (coalesce(activity_real,0) = 0)
                            then consume_real / activity_real
                            else 0
                       end as ind_real,
                       (select round(coalesce(sum(consume_real),0) ,3)
                         from df_energy_planning_cda002
                         where df_energy_planning_cda002.type_id = princ.type_id 
                               and his_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                               and year = """ + str(year) + """ ) as acum_realconsume,
                       (select round(coalesce(sum(activity_real),0) ,3)
                         from df_energy_planning_cda002
                         where df_energy_planning_cda002.type_id = princ.type_id 
                               and his_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                               and year = """ + str(year) + """) as  acum_realact,
                        case when not (coalesce((select round(coalesce(sum(activity_real),0) ,3) 
                                                  from df_energy_planning_cda002
                                                  where df_energy_planning_cda002.type_id = princ.type_id 
                                                  and his_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                                  and year = """ + str(year) + """),0) =0)
                            then (select round(coalesce(sum(consume_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id 
                                    and his_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                    and year = """ + str(year) + """ ) / 
                                 (select round(coalesce(sum(activity_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id 
                                    and his_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                    and year = """ + str(year) + """ ) 
                            else 0
                       end as ind_acum,
                       case when not (coalesce(activity_real,0) = 0) and not (coalesce(activity_plan, 0) = 0) and not (coalesce(consume_plan, 0) = 0)
                            then (consume_real / activity_real) /(consume_plan / activity_plan)
                            else 0
                       end as ind  
                   from (SELECT year, month, type_id, sum(consume_real) as consume_real, sum(activity_real) as activity_real, sum(activity_plan) as activity_plan, sum(consume_plan) as consume_plan
                        FROM df_energy_planning_cda002
                        inner join df_energy_type on df_energy_planning_cda002.type_id = df_energy_type.id
                        JOIN product_uom ON df_energy_type.uom_id = product_uom.id
                        WHERE princ.company_id = """ + str(company_id) + """ and  year = """ + str(year) + """ and month = """ + str(month) + " and type_id = " + str(type) + """ 
                        group by  year, month, type_id
                        order by  year, month, type_id) as princ"""
                  
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data  
    
          
 
report_sxw.report_sxw('report.df.planning.report.cda002.closed', 'df.energy.planning.cda002', 'df_energy_planning/report/df_planning_report_cda002_closed.rml', parser=df_planning_report_cda002_closed, header="external")
 
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: