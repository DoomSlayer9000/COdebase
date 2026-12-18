# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime

class df_electricity_view(osv.osv):
    _name = "df.electricity.view"
    _description = ""
    _auto = False
    _columns = {
        'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter'), 
        'number': fields.char('Meter number',  size=10),
        'reading_schedule_id': fields.many2one('df.energy.electricity.reading.schedule', 'Reading schedule'),
        'reading_schedule_descrip': fields.char('Description', size=100),
        'year': fields.integer('Year'),
        'month': fields.integer('Month'),
        'day': fields.integer('Month'),
        'reading': fields.float('Reading'), 
        'factor': fields.float('Factor'),
        'consume':  fields.float('Consume'),
        'invoiced': fields.float('Invoiced'),
        'power_loss': fields.float('Power loss'),
    }
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_electricity_consume_view')
        tools.drop_view_if_exists(cr, 'df_electricity_view')
        cr.execute("""
                create or replace view df_electricity_view as (
                   SELECT princ.company_id, princ.meter_id, df_energy_electricity_meter.number, 
                          princ.reading_schedule_id, df_energy_electricity_reading_schedule.description AS reading_schedule_descrip, 
                          date_part('year'::text, princ.date)::integer AS year, date_part('month'::text, princ.date)::integer AS month, 
                          date_part('day'::text, princ.date)::integer AS day, princ.reading, df_energy_electricity_meter.factor, 
                         (princ.reading - (( SELECT df_energy_electricity_readings.reading 
                                             FROM df_energy_electricity_readings 
                                             WHERE princ.meter_id = df_energy_electricity_readings.meter_id AND 
                                                   princ.reading_schedule_id = df_energy_electricity_readings.reading_schedule_id AND 
                                                   df_energy_electricity_readings.date < princ.date 
                                             ORDER BY df_energy_electricity_readings.date DESC 
                                             LIMIT 1))) * df_energy_electricity_meter.factor::numeric::double precision AS consume, 
                         df_energy_electricity_bills.invoiced, df_energy_electricity_bills.power_loss 
                    FROM df_energy_electricity_readings princ 
                    JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id 
                    JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id 
                    LEFT JOIN df_energy_electricity_bills ON princ.meter_id::text = df_energy_electricity_bills.meter_id::text AND 
                              date_part('year'::text, princ.date) = df_energy_electricity_bills.year::double precision AND 
                              date_part('month'::text, princ.date) = df_energy_electricity_bills.month::double precision 
                    WHERE df_energy_electricity_meter.meter_type::text = 'D'::text 
                    UNION ALL 
                    SELECT princ.company_id, princ.meter_id, df_energy_electricity_meter.number, princ.reading_schedule_id, df_energy_electricity_reading_schedule.description AS reading_schedule_descrip, 
                           date_part('year'::text, princ.date)::integer AS year, date_part('month'::text, princ.date)::integer AS month, 
                        date_part('day'::text, princ.date)::integer AS day, princ.reading, df_energy_electricity_meter.factor, 
                         ((( SELECT df_energy_electricity_readings.reading 
                           FROM df_energy_electricity_readings
                           JOIN df_energy_electricity_reading_schedule ON df_energy_electricity_readings.reading_schedule_id = df_energy_electricity_reading_schedule.id  
                           WHERE princ.meter_id = df_energy_electricity_readings.meter_id AND 
                                 to_timestamp(to_char(df_energy_electricity_readings.date, 'YYYY-mm-dd') || ' '  || hour || ':' || minute || ':' || second, 'YYYY-mm-dd HH:MI:SS')  > princ.date1 
                           ORDER BY df_energy_electricity_readings.date 
                           LIMIT 1)) - princ.reading) * df_energy_electricity_meter.factor::numeric::double precision AS consume, 
                        df_energy_electricity_bills.invoiced, df_energy_electricity_bills.power_loss 
                    FROM (select *, to_timestamp(to_char(date, 'YYYY-mm-dd') || ' '  || hour || ':' || minute || ':' || second, 'YYYY-mm-dd HH:MI:SS') as date1
                          from df_energy_electricity_readings
                          JOIN df_energy_electricity_reading_schedule ON df_energy_electricity_readings.reading_schedule_id = df_energy_electricity_reading_schedule.id) as princ 
                    JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id 
                    JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id 
                    LEFT JOIN df_energy_electricity_bills ON princ.meter_id = df_energy_electricity_bills.meter_id AND 
                              date_part('year'::text, princ.date) = df_energy_electricity_bills.year::double precision AND 
                              date_part('month'::text, princ.date) = df_energy_electricity_bills.month::double precision 
                    WHERE df_energy_electricity_meter.meter_type::text = 'A'::text 
                    ORDER BY 1, 2, 3, 6, 7, 8, 4
                  )  
                  """)
                
df_electricity_view()

class df_electricity_consume_view(osv.osv):
    _name = "df.electricity.consume.view"
    _description = ""
    _auto = False
    _columns = {
        'number': fields.char('Meter number', size=10),
        'meter_id':fields.many2one('df.energy.electricity.meter', 'meter id'),  
        'desc1': fields.char('Desc1', size=100),
        'year': fields.integer('Year'),
        'month': fields.integer('Month'),
        'day': fields.integer('Month'),
        'reading': fields.float('Reading'), 
        'factor': fields.float('Factor'),
        'power_loss': fields.float('Power loss'), 
        'cons1': fields.float(),
        'invoiced': fields.float('Invoiced'),
        'reading2': fields.float('Reading'),
        'desc2': fields.char('Desc2',size=100),
        'cons2': fields.float(),
        'reading3': fields.float(),
        'desc3': fields.char('Desc3',size=100),
        'cons3': fields.float(),
        'reading4': fields.float(),
        'desc4': fields.char('Desc4',size=100),
        'cons4': fields.float(),
        'reading_reactive': fields.float('Reading reactive'), 
        'consume_reactive': fields.float(),
        'factor_potencia': fields.float(), 
        't1': fields.integer('Work Time(T1)'), 
        'pcu': fields.float('Copper losses(pcu)'),
        'pfe': fields.float('Iron losses(pfe)'), 
        'kvar': fields.float('kvar'),
        'perdidas_transf': fields.float(), 
        'meter_descrip': fields.char('Meter', size=100),
        'daily_plan': fields.float('daily plan'),
        
    }
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_electricity_consume_view')
        cr.execute("""
            create or replace view df_electricity_consume_view as (
            select princ.company_id, princ."number", princ.meter_id,
                 (select df_energy_electricity_reading_schedule.description
                  from df_energy_electricity_reading_schedule
                  order by df_energy_electricity_reading_schedule."number"
                  limit 1) as desc1, princ.year, princ.month, princ.day, 
                  reading, factor, power_loss, cons1, invoiced, reading2,
                  (select description
                  from (select df_energy_electricity_reading_schedule."number", df_energy_electricity_reading_schedule.description
                        from df_energy_electricity_reading_schedule
                        where (select count(df_energy_electricity_reading_schedule."number")
                              from df_energy_electricity_reading_schedule) >= 2
                        order by df_energy_electricity_reading_schedule."number"
                        limit 2) as d2
                  order by "number" desc
                limit 1) as  desc2, cons2, reading3,
                (select description
                 from (select df_energy_electricity_reading_schedule."number", df_energy_electricity_reading_schedule.description
                       from df_energy_electricity_reading_schedule
                       where (select count(df_energy_electricity_reading_schedule."number")
                              from df_energy_electricity_reading_schedule) >= 3
                       order by df_energy_electricity_reading_schedule."number"
                       limit 3) as d3
                 order by "number" desc
                 limit 1) as desc3, cons3, reading4,
                (select description
                 from (select df_energy_electricity_reading_schedule."number", df_energy_electricity_reading_schedule.description
                       from df_energy_electricity_reading_schedule
                 where (select count(df_energy_electricity_reading_schedule."number")
                        from df_energy_electricity_reading_schedule) = 4
                        order by df_energy_electricity_reading_schedule."number"
                       limit 4) as d4
                 order by "number" desc
                 limit 1) as desc4, cons4,
                 reading_reactive, consume_reactive,
                 Case when (coalesce(cons1,0) + coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0)) = 0
                      then 0
                      else
                        cos( atan( consume_reactive/(coalesce(cons1,0) + coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0))))::numeric
                 end  as factor_potencia, t1, pcu, pfe,
                 Case when (coalesce(cons1,0) + coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0)) = 0
                      then 0
                       else  (coalesce(cons1,0) +coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0)) /
                             (round((t1 / (23.2))::numeric,1) * cos( atan( consume_reactive/(coalesce(cons1,0) + coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0))))::numeric)
                 end as kvar,
                 case when (select count("number") from df_energy_electricity_transformer where princ.meter_id = df_energy_electricity_transformer.meter_id) = 0
                      then round((power_loss  / date_part('day', to_date(princ.year::text ||  to_char((princ.month +1),'09') || '01' , 'YYYYMMDD') - interval '1 day'))::numeric,1)
                      else case when power_loss > 0
                                then round((power_loss  / date_part('day', to_date(princ.year::text ||  to_char((princ.month +1),'09') || '01' , 'YYYYMMDD') - interval '1 day'))::numeric,1)
                                else
                                   case when (coalesce(cons1,0) + coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0)) = 0
                                        then 0
                                        else coalesce(round(((pfe * 24::integer) +
                                           (pow(((coalesce(cons1,0) +coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0)) /
                                           (23.2 * cos( atan( consume_reactive/(coalesce(cons1,0) +coalesce(cons2,0) + coalesce(cons3,0) +coalesce(cons4,0))))::numeric)) / kvan,2)
                                            * pcu *  23.2))::numeric,1),0)
                                   end
                            end
                 end  as perdidas_transf, meter_descrip, daily_plan
            from (select company_id,  meter_id, "number", year, month, day, factor, invoiced, power_loss
                  from df_electricity_view
                 /*where idempresa = $1 and (ano = date_part('year'::text, $2)  and mes = date_part('month'::text, $2))*/
                  group by company_id, meter_id,  "number", year, month, day, factor, invoiced, power_loss) as princ
            left join ( select meter_id, year, month, day, reading, consume as cons1
                        from  df_electricity_view
                        inner join ( select  max(id) as id
                                     from  (select df_energy_electricity_reading_schedule.id
                                            from df_energy_electricity_reading_schedule
                                            order by df_energy_electricity_reading_schedule."hour"
                                            limit 1) as a1
                                            where (select count(df_energy_electricity_reading_schedule.id)
                                                   from df_energy_electricity_reading_schedule) >= 1  ) as a2 
                             on df_electricity_view.reading_schedule_id = a2.id
                      /*where idempresa = $1 and (ano = date_part('year'::text, $2)  and mes = date_part('month'::text, $2))*/
                      )  as pri 
                      on princ.day = pri.day and princ.meter_id = pri.meter_id
                         and princ.year = pri.year and princ.month = pri.month
            left join ( select meter_id, year, month, day, reading as reading2, consume as cons2
                        from  df_electricity_view
                        inner join ( select  max(id) as id
                                     from  (select df_energy_electricity_reading_schedule.id
                                            from df_energy_electricity_reading_schedule
                                            order by df_energy_electricity_reading_schedule."hour"
                                            limit 2) as b1
                                     where (select count(df_energy_electricity_reading_schedule.id)
                                            from df_energy_electricity_reading_schedule) >= 2  ) as b2 
                             on df_electricity_view.reading_schedule_id = b2.id
                         /*where idempresa = $1 and (ano = date_part('year'::text, $2)  and mes = date_part('month'::text, $2))*/
                      )  as sec 
                      on princ.day = sec.day and princ.meter_id = sec.meter_id
                         and princ.year = sec.year and princ.month = sec.month
            left join ( select meter_id, year, month, day, reading as reading3, consume as cons3
                        from  df_electricity_view
                        inner join ( select  max(id) as id
                                     from  (select df_energy_electricity_reading_schedule.id
                                            from df_energy_electricity_reading_schedule
                                     order by df_energy_electricity_reading_schedule."hour"
                                     limit 3) as c1
                                     where (select count(df_energy_electricity_reading_schedule.id)
                                            from df_energy_electricity_reading_schedule) >= 3 ) as c2 
                             on df_electricity_view.reading_schedule_id = c2.id
                       /* where idempresa = $1 and (ano = date_part('year'::text, $2)  and mes = date_part('month'::text, $2))*/
                      ) as ter 
                      on princ.day = ter.day and princ.meter_id = ter.meter_id
                         and princ.year = ter.year and princ.month = ter.month
            left join ( select meter_id, year, month, day, reading as reading4, consume as cons4
                        from  df_electricity_view
                        inner join ( select  max(id) as id
                                     from  (select df_energy_electricity_reading_schedule.id
                                            from df_energy_electricity_reading_schedule
                                     order by df_energy_electricity_reading_schedule."hour"
                                     limit 4) as d1
                                     where (select count(df_energy_electricity_reading_schedule.id)
                                            from df_energy_electricity_reading_schedule)  = 4 ) as d2 
                             on df_electricity_view.reading_schedule_id = d2.id
                        /*where idempresa = $1 and (ano = date_part('year'::text, $2)  and mes = date_part('month'::text, $2))*/
                      ) as cua 
                      on princ.day = cua.day and princ.meter_id = cua.meter_id
                         and princ.year = cua.year and princ.month = cua.month
            left join (select princ.meter_id, /*princ.idempresa,*/ date_part('year',princ.date) as year, date_part('month',princ.date) as month, date_part('day',princ.date) as day, princ.reading_reactive,
                              case when df_energy_electricity_meter.meter_type= 'A'
                                   then ((SELECT df_energy_electricity_reading_reactive.reading_reactive
                                          FROM df_energy_electricity_reading_reactive
                                          WHERE /*princ.idempresa = df_energy_electricity_reading_reactive.idempresa and */ 
                                                princ.meter_id = df_energy_electricity_reading_reactive.meter_id
                                                AND df_energy_electricity_reading_reactive.date > princ.date
                                          ORDER BY df_energy_electricity_reading_reactive.date
                                          LIMIT 1) - princ.reading_reactive) * factor
                                   when df_energy_electricity_meter.meter_type = 'D'
                                   then (princ.reading_reactive -
                                          (SELECT df_energy_electricity_reading_reactive.reading_reactive
                                           FROM df_energy_electricity_reading_reactive
                                           WHERE /*princ.idempresa = por_lectura_reactivo.idempresa AND */
                                                princ.meter_id = df_energy_electricity_reading_reactive.meter_id
                                                AND df_energy_electricity_reading_reactive.reading_reactive < princ.reading_reactive
                                           ORDER BY df_energy_electricity_reading_reactive.reading_reactive desc
                                           LIMIT 1)) * factor
                              end as consume_reactive
                       FROM df_energy_electricity_reading_reactive princ
                       inner join df_energy_electricity_meter on /*princ.idempresa = df_energy_electricity_meter.idempresa and */
                                  princ.meter_id = df_energy_electricity_meter.id
                       /*WHERE date_part('month',princ.fecha) = date_part('month',$2)  and
                               date_part('year',princ.fecha) = date_part('year',$2)*/
                      ) as react 
                      on  princ.day = react.day and princ.meter_id = react.meter_id
                          and princ.year = react.year and princ.month = react.month
            left join (select df_energy_electricity_meter.id as meter_id, description as meter_descrip,  sum(kva) as kvan,  sum(pfe) as pfe, sum(pcu) as pcu, min(work_time) as t1
                       from df_energy_electricity_meter
                       left join df_energy_electricity_transformer on /*df_energy_electricity_meter.idempresa = df_energy_electricity_transformer.idempresa and*/
                                 df_energy_electricity_meter."number"::text = df_energy_electricity_transformer.meter_id::text
                       /*where df_energy_electricity_meter.idempresa = $1*/
                        group by df_energy_electricity_meter.id, description
                      ) as transf on princ.meter_id = transf.meter_id
            left join df_energy_electricity_daily_plan on  princ.meter_id = df_energy_electricity_daily_plan.meter_id
                                             and princ.year = date_part('year'::text,df_energy_electricity_daily_plan.date)
                                             and princ.month =date_part('month'::text,df_energy_electricity_daily_plan.date)
                                             and princ.day = date_part('day'::text,df_energy_electricity_daily_plan.date)            
            order by princ.meter_id
         )
        """)
df_electricity_consume_view()

class df_electricity_consume(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_electricity_consume, self).__init__(cr, uid, name, context=context)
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
        
        sql = """ select number, year, month, day, reading, cons1, reading2, cons2, reading3, cons3, reading4, cons4, reading_reactive, perdidas_transf,
                       coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) as consume,
                       coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0) as day_consume
                  from df_electricity_consume_view
                  Where company_id = """ + str(company_id) + """ and number = '""" + pnumber + "' and year = " + str(year) + " and month = " + str(month) + "  Order by number, year, month, day"
#                       WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data

    def get_data3(self,form, pnumber):
        data = {}

        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.electricity.meter')
        
        sql = """ select number, year, month, sum(cons1) as cons1, sum(cons2) as cons2, sum(cons3) as cons3, sum(cons4) as cons4,
                       sum(perdidas_transf) as perdidas_transf,
                       sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0)) as consume,
                       sum(coalesce(cons1,0)  + coalesce(cons2,0) + coalesce(cons3,0) + coalesce(cons4,0) + coalesce(perdidas_transf,0)) as day_consume
                  from df_electricity_consume_view
                  Where company_id = """ + str(company_id) + """ and number = '""" + pnumber + "' and year = " + str(year) + " and month = " + str(month) +  " Group by number, year, month   Order by number, year, month "
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data  
    
          
 
report_sxw.report_sxw('report.df.electricity.consume', 'df.energy.electricity.readings', 'df_energy_electricity/report/electricity_consume.rml', parser=df_electricity_consume, header="external")
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: