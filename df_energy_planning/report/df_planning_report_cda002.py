# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime

class df_planning_cda002_view(osv.osv):
    _name = "df.planning.cda002.view"
    _description = ""
    _auto = False
    _columns = {
        'company_id': fields.many2one('res.company', 'Company'), 
        'year': fields.integer('Year'),
        'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month'),
        'activity_id':fields.many2one('df.energy.activities.company', 'Activity'),
        'consume_plan': fields.float('Consume plan',digits=(9,3)),
        'activity_plan': fields.float('Activity plan',digits=(9,3)),
        'consume_real': fields.float('Consume real',digits=(9,3)),
        'activity_real': fields.float('Activity real',digits=(9,3)),
        'type_id': fields.many2one('df.energy.type', 'Energy source type'),
    }
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_planning_cda002_view')
        cr.execute("""
           create or replace view df_planning_cda002_view as (
            select quin.company_id, quin.year, quin.month, /*quin.fecha,*/ quin.activity_id, quin.consume_plan, quin.activity_plan, quin.consume_real, 
                coalesce(sex.activity_real,0) as activity_real, quin.type_id/*, $3*/
            from (select /*to_date(date_part('year'::text, $2)::text ||  to_char(date_part('month'::text, $2),'09')|| '01' , 'YYYYMMDD') as fecha,*/
                       company_id, coalesce(ter.year,0/* cua.year*/)  as year, coalesce(ter.month, 0/*cua.month*/) as month,     
                       coalesce(ter.activity_id, 0 /*cua.activity_id*/) as activity_id, /*$1 as idempresa,*/
                       coalesce(ter.consume_plan,0) as consume_plan, coalesce(ter.activity_plan,0) as activity_plan,
                       coalesce(ter.consume_real,0) as consume_real,  coalesce(ter.type_id, 0/*cua.type_id*/)as type_id
                  from (select coalesce(uno.company_id, dos.company_id) as company_id, coalesce(uno.year, dos.year1)  as year, coalesce(uno.month, dos.month) as month,
                              coalesce(uno.activity_id, dos.activity_id) as activity_id,
                              coalesce(consume_plan,0) as consume_plan, coalesce(activity_plan,0) as activity_plan, coalesce(consume_real,0) as consume_real,
                              coalesce(uno.type_id,dos.type_id) as type_id
                        from(select  company_id, year, month, type_id, activity_id, round((coalesce(sum(lts),0)/1000)::numeric ,3) as consume_real
                              from(select df_magnetic_card.company_id, date_part('year', df_magnetic_card_consume.date) as year, date_part('Month', df_magnetic_card_consume.date) as month, 
                                        type_id, activity_id, round((sum (amount) / price)::numeric,2) as lts
                                   from df_magnetic_card_consume_line
                                   inner join df_magnetic_card_consume on df_magnetic_card_consume_line.consume_id = df_magnetic_card_consume.id
                                   JOIN df_energy_magnetic_card ON df_magnetic_card_consume.magnetic_card_id = df_energy_magnetic_card.id
                                   JOIN df_magnetic_card ON df_magnetic_card_consume.magnetic_card_id = df_energy_magnetic_card.id
                                   JOIN df_energy_card_change_energy ON df_magnetic_card_consume.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id AND 
                                            df_energy_card_change_energy.date = 
                                               (( SELECT max(df_energy_card_change_energy.date) AS max
                                                  FROM df_energy_card_change_energy
                                                  WHERE df_magnetic_card_consume.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id AND 
                                                         df_magnetic_card_consume.date >= df_energy_card_change_energy.date))
                                   JOIN df_energy_source ON df_energy_card_change_energy.energy_source_id = df_energy_source.id
                                   WHERE df_magnetic_card_consume.close_date is null /*df_magnetic_card_consume_line.company_id = $1 and */
                                   group by df_magnetic_card.company_id, date_part('year', df_magnetic_card_consume.date), date_part('Month', df_magnetic_card_consume.date), 
                                           type_id, activity_id, price
                                   UNION ALL
                                   select company_id, date_part('year', df_energy_stock_consume.date) as year, date_part('Month', df_energy_stock_consume.date) as month, type_id, activity_id, sum(amount) as lts
                                   from df_energy_stock_consume_lines
                                   inner join df_energy_stock_consume on df_energy_stock_consume.id = df_energy_stock_consume_lines.consume_id
                                   JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id
                                   WHERE df_energy_stock_consume.close_date is null /*df_magnetic_card_consume_line.company_id = $1 and */
                                   group by company_id, date_part('year', df_energy_stock_consume.date), date_part('Month', df_energy_stock_consume.date), type_id, activity_id, price
                                   UNION ALL 
                                   select company_id,  year,  month,
                                            (select df_energy_type.id from df_energy_type 
                                             join df_energy_generic on df_energy_type.generic_id = df_energy_generic.id 
                                             where df_energy_generic.name::text = 'Electricidad'::text) as type_id,  
                                             df_energy_activities_company.id as activity_id, 
                                            coalesce((
                                                SELECT sum((princ.reading - 
                                                    (( SELECT df_energy_electricity_readings.reading
                                                       FROM df_energy_electricity_readings
                                                       WHERE princ.meter_id = df_energy_electricity_readings.meter_id AND 
                                                           princ.reading_schedule_id = df_energy_electricity_readings.reading_schedule_id 
                                                            AND princ.date > df_energy_electricity_readings.date /*AND por_lectura.idcierre =  $3*/
                                                        ORDER BY df_energy_electricity_readings.date DESC
                                                        LIMIT 1))) * df_energy_electricity_meter.factor::numeric) /*+ coalesce(por_datos_obe.perdida,0) AS colum6*/
                                                FROM df_energy_electricity_readings princ
                                                JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id
                                                JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id
                                                LEFT JOIN df_energy_electricity_bills ON princ.meter_id = df_energy_electricity_bills.meter_id AND date_part('year'::text, princ.date) = df_energy_electricity_bills.year::double precision 
                                                        AND date_part('Month'::text, princ.date) = df_energy_electricity_bills.month::double precision
                                                JOIN df_energy_generic ON df_energy_generic.name::text = 'Electricidad'::text
                                                JOIN df_energy_type ON df_energy_type.generic_id = df_energy_generic.id
                                                WHERE df_energy_electricity_meter.meter_type::text = 'D'::text and date_part('year', princ.date) =  may.year and date_part('Month', princ.date) = may.month
                                                    /*AND princ.idempresa = $1 AND (princ.idcierre =$3)*/
                                                /*group by princ.idempresa, princ.idcierre, descripcion, fila, precio, um, por_datos_obe.perdida*/
                                            ),0) +     
                                            coalesce((
                                                SELECT  sum(( (( SELECT df_energy_electricity_readings.reading
                                                        FROM df_energy_electricity_readings
                                                        WHERE princ.meter_id = df_energy_electricity_readings.meter_id AND 
                                                            princ.date > df_energy_electricity_readings.date /*AND por_lectura.idcierre = ' ||cierre|| '*/
                                                        ORDER BY df_energy_electricity_readings.date DESC
                                                        LIMIT 1)) - princ.reading) * df_energy_electricity_meter.factor::numeric::double precision) /*+ 
                                                        coalesce(por_datos_obe.perdida,0)*/ 
                                                FROM df_energy_electricity_readings princ
                                                JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id
                                                JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id
                                                LEFT JOIN df_energy_electricity_bills ON princ.meter_id = df_energy_electricity_bills.meter_id AND 
                                                        date_part('year'::text, princ.date) = df_energy_electricity_bills.year::double precision 
                                                        AND date_part('Month'::text, princ.date) = df_energy_electricity_bills.month::double precision
                                                JOIN df_energy_generic ON df_energy_generic.name::text = 'Electricidad'::text
                                                JOIN df_energy_type ON df_energy_type.generic_id = df_energy_generic.id
                                                WHERE df_energy_electricity_meter.meter_type::text = 'A'::text and date_part('year', princ.date) = may.year 
                                                        and date_part('Month', princ.date) =  may.month
                                                /* AND princ.idempresa = ' ||emp|| ' AND (princ.idcierre = ' ||cierre|| '  OR princ.date IN 
                                                   (select readings1.date from df_energy_electricity_readings  AS readings1  where readings1.idcierre is null and  
                                                       readings1.meter_id = princ.meter_id  Order BY readings1.date Limit 1)*/
                                                /*group by princ.idempresa, princ.idcierre, descripcion, fila, precio, um, por_datos_obe.perdida*/
                                            ),0)  /* * porc_elect /100 */ as lts
                                   from   (select df_energy_electricity_meter.company_id, date_part('year', df_energy_electricity_readings.date) as year, date_part('Month', df_energy_electricity_readings.date) as month
                                           from df_energy_electricity_readings 
                                           inner join df_energy_electricity_meter ON df_energy_electricity_readings.meter_id = df_energy_electricity_meter.id
                                           where df_energy_electricity_readings.close_date is null 
                                           group by df_energy_electricity_meter.company_id, date_part('year', df_energy_electricity_readings.date), date_part('Month', df_energy_electricity_readings.date)) as may , df_energy_activities_company
                                            /*where porc_elect <> 0 OJOOOOOOOOOOOO*/
                                   group by company_id, year, month, df_energy_activities_company.id
                                   order by year, month, activity_id
                                           /* UNION ALL
                                            SELECT nom_portador.idtipoportador,
                                                  sum(tar_ajuste.cantidad) AS importe_cons_ajuste,
                                                  SUM(tar_ajuste.cantidad / nom_portador.precio) AS uf_cons_ajuste
                                            FROM tar_ajuste
                                            JOIN nom_cierre ON tar_ajuste.idcierre = nom_cierre.idcierre
                                            JOIN tar_cambioportador ON tar_ajuste.nroreftarj = tar_cambioportador.nroreftarj
                                            AND tar_cambioportador.fechacambio = (( SELECT max(tar_cambioportador.fechacambio) AS max
                                                                                    FROM tar_cambioportador
                                                                                    WHERE tar_ajuste.nroreftarj = tar_cambioportador.nroreftarj   AND 
                                                                                    tar_ajuste.fecha >= tar_cambioportador.fechacambio))
                                            JOIN nom_portador ON tar_cambioportador.idportador = nom_portador.idportador
                                            Where (tar_ajuste.idempresa = 9087 ) and date_part('year',nom_cierre.fechafin) = date_part('year', '20/02/2010'::date)
                                             and date_part('month',nom_cierre.fechafin) = date_part('month', '20/02/2010'::date) and not(iducosto is null)*/
                                   ) as princ
                             group by company_id, year, month, type_id, activity_id
                             order by company_id, year, month, type_id, activity_id
                             )as uno
                        full join ( select df_energy_planning_monthly_plan.*, year::integer as year1 
                                     from df_energy_planning_monthly_plan 
                                     inner join df_energy_activities_company on  df_energy_planning_monthly_plan.activity_id = df_energy_activities_company.id
                                     where /*df_energy_planning_monthly_plan.company_id = $1 and adm = 0 and */ 
                                            year = (select case when not (select date from df_energy_electricity_readings where close_date is null order by date desc) is null
                                                                then date_part('year',  (select date from df_energy_electricity_readings where close_date is null order by date limit 1))::character varying
                                                           end as year) AND
                                            month = (select case when not (select date from df_energy_electricity_readings where close_date is null order by date desc) is null
                                                                 then date_part('month',  (select date from df_energy_electricity_readings where close_date is null order by date limit 1)) 
                                                            end as month))  
                                            as dos on  uno.type_id =  dos.type_id and  uno.activity_id  = dos.activity_id 
                                             and uno.year= dos.year1 and uno.month= dos.month and uno.company_id= dos.company_id
                        ) as ter
                        full join (select type_id, activity_id 
                                   from df_energy_planning_cda002 
                                      /*inner join nom_actividad on  his_cda002.idactividad = nom_actividad.idactividad*/
                                   where /*idempresa = $1 and adm = 0 and*/
                                          year = (select case when not (select date from df_energy_electricity_readings where close_date is null order by date desc) is null
                                                                then date_part('year',  (select date from df_energy_electricity_readings where close_date is null order by date limit 1))
                                                           end as year) AND
                                           month = (select case when not (select date from df_energy_electricity_readings where close_date is null order by date desc) is null
                                                                then date_part('month',  (select date from df_energy_electricity_readings where close_date is null order by date limit 1))-1 
                                                           end as month)
                                   group by type_id, activity_id order by type_id, activity_id) as cua
                                          on ter.type_id =  cua.type_id and  ter.activity_id  = cua.activity_id
                  ) as quin
            left join (select df_energy_planning_monthly_real.*, year::integer as year1 from df_energy_planning_monthly_real 
                        inner join df_energy_activities_company on  df_energy_planning_monthly_real.activity_id = df_energy_activities_company.id
                        where /*df_energy_planning_monthly_real.company_id = $1 and adm = 0 */
                               year = (select case when not (select date from df_energy_electricity_readings where close_date is null order by date desc) is null
                                                                then date_part('year',  (select date from df_energy_electricity_readings where close_date is null order by date limit 1))::character varying
                                                           end as year) AND
                                month = (select case when not (select date from df_energy_electricity_readings where close_date is null order by date desc) is null
                                                                 then date_part('month',  (select date from df_energy_electricity_readings where close_date is null order by date limit 1)) 
                                                            end as month)
                        )  as sex on  quin.type_id =  sex.type_id and  quin.activity_id  = sex.activity_id
                            and quin.year= sex.year1 and quin.month= sex.month and quin.company_id= sex.company_id
            order by company_id, year, month, type_id, activity_id
                    )
                  """)
df_planning_cda002_view()



class df_planning_report_cda002(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_planning_report_cda002, self).__init__(cr, uid, name, context=context)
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
                    FROM df_planning_cda002_view
                    inner join df_energy_type on df_planning_cda002_view.type_id = df_energy_type.id
                    JOIN product_uom ON df_energy_type.uom_id = product_uom.id
                    where df_planning_cda002_view.company_id = """ + str(company_id) + """
                    group by  year, month, type_id, df_energy_type.name, product_uom.name
                    order by  year, month, type_id  """
 #                   WHERE /*princ.idempresa = $1 and */ year = """ + str(year) + """ and month = """ + str(month) + """ 
                    

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))
       
        return data
 
    def get_data2(self,form, type):
        data = {}
        res={}
        sql1 = """select year, month FROM df_planning_cda002_view limit 1"""
        self.cr.execute(sql1)
        res = self.cr.dictfetchall()
        year = res[0]['year']
        month = res[0]['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
        sql = """ SELECT year, month, princ.activity_id, /*princ.idempresa,*/ princ.type_id, df_energy_activities_company.name as desc_act, df_energy_type.name as desc_type, product_uom.name as desc_um, 
                       consume_real, activity_real, activity_plan, consume_plan,
                       (select round(coalesce(sum(consume_real),0) ,3)
                        from df_energy_planning_cda002
                        where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                               and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                               and year = """ + str(year) + """ ) + consume_real as acum_realconsume,
                       (select round(coalesce(sum(activity_real),0) ,3)
                        from df_energy_planning_cda002
                        where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                               and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                               and year = """ + str(year) + """) + activity_real as  acum_realact,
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
                                                  and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                                  and year = """ + str(year) + """)+ activity_real ,0) =0)
                            then ((select round(coalesce(sum(consume_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                                        and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                        and year = """ + str(year) + """) + consume_real) / 
                                 ((select round(coalesce(sum(activity_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id and  df_energy_planning_cda002.activity_id = princ.activity_id
                                        and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                        and year = """ + str(year) + """ ) + activity_real) 
                            else 0
                       end as ind_acum,
                       case when not (coalesce(activity_real,0) = 0) and not (coalesce(activity_plan, 0) = 0) and not (coalesce(consume_plan, 0) = 0)
                            then (consume_real / activity_real) /(consume_plan / activity_plan)
                            else 0
                       end as ind         
                FROM df_planning_cda002_view as princ
                inner join df_energy_activities_company on princ.activity_id = df_energy_activities_company.id
                inner join df_energy_type on princ.type_id = df_energy_type.id
                JOIN product_uom ON df_energy_activities_company.um = product_uom.id
                WHERE princ.company_id = """ + str(company_id) + """ AND year = """ + str(year) + " and month = " + str(month) + " and princ.type_id = " + str(type) + """
                Order by  princ.type_id, princ.activity_id """
#                 
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data
    
    def get_data3(self,form, type):
        data = {}
        res={}
        sql1 = """select year, month FROM df_planning_cda002_view limit 1"""
        self.cr.execute(sql1)
        res = self.cr.dictfetchall()
        year = res[0]['year']
        month = res[0]['month']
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
                               and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                               and year = 2013 ) + consume_real as acum_realconsume,
                       (select round(coalesce(sum(activity_real),0) ,3)
                         from df_energy_planning_cda002
                         where df_energy_planning_cda002.type_id = princ.type_id 
                               and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                               and year = 2013 ) + activity_real as  acum_realact,
                        case when not (coalesce((select round(coalesce(sum(activity_real),0) ,3) 
                                                  from df_energy_planning_cda002
                                                  where df_energy_planning_cda002.type_id = princ.type_id 
                                                  and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                                  and year = """ + str(year) + """) + activity_real,0) =0)
                            then ((select round(coalesce(sum(consume_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id 
                                    and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                    and year = """ + str(year) + """ ) + consume_real) / 
                                 ((select round(coalesce(sum(activity_real),0) ,3)
                                  from df_energy_planning_cda002
                                  where df_energy_planning_cda002.type_id = princ.type_id 
                                    and df_energy_planning_cda002.company_id = princ.company_id  and month between 1 and """ + str(month) + """
                                    and year = """ + str(year) + """ ) + activity_real)
                            else 0
                       end as ind_acum,
                       case when not (coalesce(activity_real,0) = 0) and not (coalesce(activity_plan, 0) = 0) and not (coalesce(consume_plan, 0) = 0)
                            then (consume_real / activity_real) /(consume_plan / activity_plan)
                            else 0
                       end as ind  
                   from (SELECT company_id, year, month, type_id, sum(consume_real) as consume_real, sum(activity_real) as activity_real, sum(activity_plan) as activity_plan, sum(consume_plan) as consume_plan
                        FROM df_planning_cda002_view
                        inner join df_energy_type on df_planning_cda002_view.type_id = df_energy_type.id
                        JOIN product_uom ON df_energy_type.uom_id = product_uom.id
                        WHERE df_planning_cda002_view.company_id = """ + str(company_id) + """ AND year = """ + str(year) + """ and month = """ + str(month) + " and type_id = " + str(type) + """ 
                        group by  company_id, year, month, type_id
                        order by  company_id, year, month, type_id) as princ"""
                  
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data  
    
          
 
report_sxw.report_sxw('report.df.planning.report.cda002', 'df.energy.planning.monthly.plan', 'df_energy_planning/report/df_planning_report_cda002.rml', parser=df_planning_report_cda002, header="external")
 
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: