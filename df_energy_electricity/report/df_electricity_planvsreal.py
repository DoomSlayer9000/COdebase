# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime


class df_electricity_planvsreal(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_electricity_planvsreal, self).__init__(cr, uid, name, context=context)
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
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')

        sql = """ select number, year ,month,
                  (select monthly_plan
                   from df_energy_electricity_monthly_plan
                   where df_electricity_consume_view.meter_id = df_energy_electricity_monthly_plan.meter_id and
                         df_energy_electricity_monthly_plan.year = """ + str(year) + """ and df_energy_electricity_monthly_plan.month = """ + str(month) + """ )
                  as monthly_plan
                  from df_electricity_consume_view
                  Where company_id = """ + str(company_id) + """ and year = """ + str(year) + """ and month = """ + str(month) + """ group by number, meter_id, year ,month
                  order by number, year ,month"""
#                       WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))  
        
        return data

    def get_data2(self,form, pnumber):
        data = {}
        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')
        
        sql = """ select number, year, month, day, daily_plan,
                    coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0) as day_consume,
                    case when coalesce(daily_plan,0) = 0 
                         then null
                         else round(((coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0)) / daily_plan * 100)::numeric,2)
                    end  as porc,      
                    (select sum(daily_plan) 
                     from df_electricity_consume_view
                     where number = princ.number and year= princ.year and month= princ.month and day <= princ.day  
                     ) as sum_daily_plan, 
                     case when coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0) > 0
                          then (select sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0)) 
                                from df_electricity_consume_view
                               where number = princ.number and year= princ.year and month= princ.month and day <= princ.day)  
                          else  null
                    end as sum_day_consume,
                    case when coalesce((select sum(daily_plan) from df_electricity_consume_view where number = princ.number and year= princ.year and month= princ.month and day <= princ.day), 0) = 0 or
                              coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0) = 0
                         then null 
                         when not coalesce((select sum(daily_plan) from df_electricity_consume_view where number = princ.number and year= princ.year and month= princ.month and day <= princ.day), 0) = 0 and
                              not coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0) = 0
                         then round((((select sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0)) 
                                from df_electricity_consume_view
                               where number = princ.number and year= princ.year and month= princ.month and day <= princ.day)) 
                               /   (select sum(daily_plan) from df_electricity_consume_view where number = princ.number and year= princ.year and month= princ.month and day <= princ.day)  *100)::numeric,2) 
                    end  as porc_sum   
                  from df_electricity_consume_view princ
                  Where company_id = """ + str(company_id) + """ and  number = '""" + pnumber + "' and year = " + str(year) + " and month = " + str(month) + "  Order by number, year, month, day"
#                       WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data

    def get_data3(self,form, pnumber):
        data = {}
        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')


        sql = """ select number,  year, month, sum(daily_plan) as daily_plan,
                    sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0)) as day_consume
                  from df_electricity_consume_view 
                  Where company_id = """ + str(company_id) + """ and number = '""" + pnumber + "' and year = " + str(year) + " and month = " + str(month) +  " Group by number, year, month   Order by number, year, month "
                
#                WHERE number = 'day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data  
    
          
 
report_sxw.report_sxw('report.df.electricity.planvsreal', 'df.energy.electricity.readings', 'df_energy_electricity/report/electricity_planvsreal.rml', parser=df_electricity_planvsreal, header="external")


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: