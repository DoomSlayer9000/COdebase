# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime


class df_electricity_part_diary(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_electricity_part_diary, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
 #           'get_data': self.get_data,
            'get_data2': self.get_data2,
            'get_data3': self.get_data3,
 
        })


    def get_data2(self, form, company):
        
        #=======================================================================
        # company.rml_footer1 ="""<blockTable colWidths="275.0,275.0" style="Tabla7">
        #    <tr>
        #      <td>
        #        <para style="P2">Certificamos que los datos contenidos en este modelo corresponden a las lecturas diarias registradas y de acuerdo a las instrucciones vigentes para la elaboración del mismo.</para>
        #      </td>
        #    </tr>
        #    <tr>
        #      <td>
        #        <para style="P5">
        #          <font color="white"> </font>
        #        </para>
        #      </td>
        #      <td>
        #        <para style="P5">
        #          <font color="white"> </font>
        #        </para>
        #      </td>
        #    </tr>
        #    <tr>
        #      <td>
        #        <para style="P4">VICEDIRECTOR ECONOMICO </para>
        #        <para style="P6">Nombres y Apellidos:</para>
        #      </td>
        #      <td>
        #        <para style="P4">DIRECTOR </para>
        #        <para style="P6">Nombres y Apellidos: </para>
        #      </td>
        #    </tr>
        #    <tr>
        #      <td>
        #        <para style="P5">
        #          <font color="white"> </font>
        #        </para>
        #      </td>
        #      <td>
        #        <para style="P5">
        #          <font color="white"> </font>
        #        </para>
        #      </td>
        #    </tr>
        #    <tr>
        #      <td>
        #        <para style="P6">Firma.____________________________ </para>
        #      </td>
        #      <td>
        #        <para style="P6">Firma.____________________________ </para>
        #      </td>
        #    </tr>
        #    <tr>
        #      <td>
        #        <para style="P6">Fecha:</para>
        #      </td>
        #      <td>
        #        <para style="P5">
        #          <font color="white"> </font>
        #        </para>
        #      </td>
        #    </tr>
        #  </blockTable>"""
        #=======================================================================
        data = {}

        month = form['month']
        year = form['year']
        day = form['day']

        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')
        
        sql = """ select number, meter_descrip, year, month, day, daily_plan,
                    coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0)  as day_consume,
                    (select sum(daily_plan) 
                     from df_electricity_consume_view
                     where number = princ.number and year= princ.year and month= princ.month and day <= princ.day  
                     ) as sum_daily_plan, 
                     case when coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0)  > 0
                          then (select sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) ) 
                                from df_electricity_consume_view
                               where number = princ.number and year= princ.year and month= princ.month and day <= princ.day)  
                          else  null
                    end as sum_day_consume,
                    (select monthly_plan
                     from df_energy_electricity_monthly_plan
                     where princ.meter_id = df_energy_electricity_monthly_plan.meter_id and
                         df_energy_electricity_monthly_plan.year = """ + str(year) + """ and df_energy_electricity_monthly_plan.month = """ + str(month) + """ )
                    as monthly_plan
                  from df_electricity_consume_view as princ
                  Where  company_id = """ + str(company_id) + """ and year = """ + str(year) + " and month = " + str(month) + " and day = " + str(day) + "  Order by number, year, month, day"
#                       WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))  

        return data

    def get_data3(self,form):
        data = {}
        
        month = form['month']
        year = form['year']
        day = form['day']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')
 
        sql = """ select day, sum(daily_plan) as daily_plan,
                    sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0))  as day_consume,
                    sum((select sum(daily_plan) 
                         from df_electricity_consume_view
                         where number = princ.number and year= princ.year and month= princ.month and day <= princ.day  
                    )) as sum_daily_plan, 
                   sum(case when coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0)  > 0
                            then (select sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) ) 
                                  from df_electricity_consume_view
                                 where number = princ.number and year= princ.year and month= princ.month and day <= princ.day)  
                            else  null
                        end) as sum_day_consume,
                  sum((select monthly_plan
                     from df_energy_electricity_monthly_plan
                     where princ.meter_id = df_energy_electricity_monthly_plan.meter_id and
                         df_energy_electricity_monthly_plan.year = """ + str(year) + """ and df_energy_electricity_monthly_plan.month = """ + str(month) + """ ))
                    as monthly_plan      
                  from df_electricity_consume_view as princ
                  Where company_id = """ + str(company_id) + """ and year = """ + str(year) + " and month = " + str(month) +  " and day = " + str(day) + " Group by day "
                
 #                WHERE number = 'day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)
 
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data  
    
          
 
report_sxw.report_sxw('report.df.electricity.part.diary', 'df.energy.electricity.readings', 'df_energy_electricity/report/electricity_part_diary.rml', parser=df_electricity_part_diary, header="external")


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: