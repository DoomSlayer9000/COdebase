# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime


class df_electricity_realvsobe(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_electricity_realvsobe, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
#            'get_data3': self.get_data3,
 
        })


    def get_data(self,form):
        data = {}
        year_start = form['year_start']
        month_start = form['month_start']
        year_end = form['year_end']
        month_end = form['month_end']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')

        sql = """ select number, year ,month
                  from df_electricity_consume_view
                  Where company_id = """ + str(company_id) + """  and (to_date(year::text ||  to_char(month,'09')|| '01' , 'YYYYMMDD') >= to_date(""" + str(year_start) +  """ ||  to_char( """ + str(month_start) + """,'09')|| '01' , 'YYYYMMDD')) and
                        (to_date(year::text ||  to_char(month,'09')|| '01' , 'YYYYMMDD') <= to_date(""" + str(year_end) + """ ||  to_char(""" + str(month_end) + """,'09')|| '01' , 'YYYYMMDD'))  
                  group by number, year ,month
                  order by number, year ,month"""
#                       WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))  
        
        return data

    def get_data2(self,form, pnumber):
        data = {}
        year_start = form['year_start']
        month_start = form['month_start']
        year_end = form['year_end']
        month_end = form['month_end']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')
        
        sql = """ select number, princ.meter_id, princ.year, princ.month, month_consume,sum_daily_plan, monthly_plan, invoiced, coalesce(month_consume,0) - coalesce(invoiced,0) as dif
                  from (select number, meter_id, year, month, 
                       sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0)) as month_consume,
                       sum(daily_plan)  as sum_daily_plan
                       from df_electricity_consume_view 
                       Where company_id = """ + str(company_id) + """ and number = '""" + pnumber + """' and 
                        (to_date(year::text ||  to_char(month,'09')|| '01' , 'YYYYMMDD') >= to_date(""" + str(year_start) +  """ ||  to_char( """ + str(month_start) + """,'09')|| '01' , 'YYYYMMDD')) and
                        (to_date(year::text ||  to_char(month,'09')|| '01' , 'YYYYMMDD') <= to_date(""" + str(year_end) + """ ||  to_char(""" + str(month_end) + """,'09')|| '01' , 'YYYYMMDD'))  
                       group by number,meter_id, year ,month) as princ
                  left join  df_energy_electricity_monthly_plan  on princ.meter_id = df_energy_electricity_monthly_plan.meter_id and
                                    princ.year = df_energy_electricity_monthly_plan.year  and 
                                    princ.month = df_energy_electricity_monthly_plan.month
                  left join  df_energy_electricity_bills  on princ.meter_id = df_energy_electricity_bills.meter_id and
                                    princ.year = df_energy_electricity_bills.year  and 
                                    princ.month = df_energy_electricity_bills.month 
                  order by number, year ,month"""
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
    
          
 
report_sxw.report_sxw('report.df.electricity.realvsobe', 'df.energy.electricity.readings', 'df_energy_electricity/report/electricity_realvsobe.rml', parser=df_electricity_realvsobe, header="external")


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: