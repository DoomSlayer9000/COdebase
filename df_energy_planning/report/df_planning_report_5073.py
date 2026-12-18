# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime

class df_planning_5073_view(osv.osv):
    _name = "df.planning.5073.view"
    _description = ""
    _auto = False
    _columns = {
        'company_id': fields.many2one('res.company', 'Company'), 
        'year': fields.integer('Year'),
        'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month'),
        'name': fields.char('Name', size=100),
        'row': fields.char('Row (Model 5073)', size=3),
        'um': fields.char('UM', size=15),
        'column10': fields.float('column10',digits=(9,2)),
        'column11': fields.float('column11',digits=(9,2)),
        'column12': fields.float('column12',digits=(9,2)),
        'column13': fields.float('column13',digits=(9,2)),
        'column14': fields.float('column14',digits=(9,2)), 
        'column15': fields.float('column15',digits=(9,2)),
        'column4':  fields.float('column4',digits=(9,2)),
        'column5': fields.float('column5',digits=(9,2)),
        'column6': fields.float('column6',digits=(9,2)),    
        'column7': fields.float('column7',digits=(9,2)),
        'column1': fields.float('column1',digits=(9,2)),
        'column2': fields.float('column2',digits=(9,2)),
        'column8': fields.float('column8',digits=(9,2)), 
        'column3': fields.float('column3',digits=(9,2)),
        'column16': fields.float('column16',digits=(9,2)),
        'column9': fields.float('column9',digits=(9,2)),
        'column17': fields.float('column17',digits=(9,2)),
    }
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_planning_5073_view')
        cr.execute("""
           create or replace view df_planning_5073_view as (
            SELECT company_id, max(year)::integer as year, Max(month)::integer as month, name, row, um , round(sum( saldocarga / price)/1000,2) AS column10, 
                   round((sum( saldorecib / price)/1000)::numeric,2) AS column11, round((sum( saldoconsumo / price)/1000) ::numeric,2) as column12, 
                   round((sum( saldoentreg / price)/1000) ::numeric,2) as column13,round(sum( saldo_actual/ price)/1000,2) as column14, 
                   round((sum( saldoprox / price)/1000)::numeric,2) as column15,  round((sum( column4)/1000)::numeric,2) as column4, 
                   round((sum( column5)/1000)::numeric,2) as column5, round((sum( column6)/1000)::numeric,2) as column6, 
                   round((sum( column7)/1000)::numeric,2) as column7, round(sum( demandaconsumo),2) as column1, 
                   round(sum( poconsumo),2) as column2, round((sum( column8)/1000)::numeric,2) as column8, sum(column3)::numeric as column3, 
                   sum(column16)+round((sum( saldoconsumo / price)/1000)::numeric,2)+round((sum( saldoentreg / price)/1000)::numeric,2)+
                       round((sum( column6)/1000)::numeric,2)+ round((sum( column7)/1000)::numeric,2) as column16,
                case
                 when row::integer < 920 OR row::integer >960 
                 then sum(column3)+round((sum( column4)/1000)::numeric,2)+round((sum( column5)/1000)::numeric,2)-round((sum( column6)/1000)::numeric,2)-
                      round((sum( column7))::numeric/1000,2)-round((sum( column8)/1000)::numeric,2)
                 else 0
                end as column9, sum(column17)::numeric as column17
            from (
                 (SELECT df_magnetic_card.company_id, date_part('year' , date) as year, date_part('month' , date) as month, 
                         df_energy_type.name, df_energy_type.row, 
                         sum(df_magnetic_card_load.amount) AS saldocarga, df_energy_source.price, 
                         product_uom.name AS um, 0 As saldoconsumo, 0 AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual,  
                         /*sum(CASE WHEN tar_facturascompra.proximomes = TRUE THEN df_energy_card_load.cantidad else 0 END)*/ 0 AS saldoprox,
                         0 AS column4, 0 AS column5,0 AS column6, 0 AS column7, 0 AS column8, 0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 
                         0 As column16, 0 AS column17  
                  FROM ((((df_magnetic_card_load
                  JOIN df_energy_magnetic_card ON ((df_magnetic_card_load.magnetic_card_id = df_energy_magnetic_card.id))
                  JOIN df_magnetic_card ON ((df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id))) 
                  JOIN df_energy_source ON ((df_energy_magnetic_card.energy_source_id = df_energy_source.id)))     
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id))) 
                  JOIN product_uom ON ((df_energy_type.uom_id = product_uom.id))) 
                /*LEFT JOIN tar_facturascompra ON tar_facturascompra.idfactura = df_energy_card_load.idfactura*/
                  where df_magnetic_card_load.close_date is null /* AND df_energy_card_load.idempresa = emp */
                  GROUP BY df_magnetic_card.company_id, year, month, df_energy_type.name, df_energy_type.row, 
                           df_energy_source.price, product_uom.name
                 )
                 UNION ALL
                 (SELECT df_magnetic_card.company_id, date_part('year' , date) as year, date_part('month' , date) as month, 
                         df_energy_type.name, df_energy_type.row,0 AS saldocarga, 
                         df_energy_source.price, product_uom.name AS um, sum(df_magnetic_card_consume_line.amount) AS saldoconsumo,  0 AS saldorecib, 
                         0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox, 0 AS column4, 0 AS column5,0 AS column6, 0 AS column7, 0 AS column8, 
                         0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 0 As column16,  0 AS column17       
                  FROM (((((df_energy_magnetic_card
                  JOIN df_magnetic_card ON ((df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id))  
                  JOIN df_energy_source ON ((df_energy_magnetic_card.energy_source_id = df_energy_source.id)))     
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id)))   
                  JOIN product_uom ON ((df_energy_type.uom_id = product_uom.id))) 
                  JOIN df_magnetic_card_consume ON   (df_magnetic_card_consume.magnetic_card_id = df_energy_magnetic_card.id )
                  JOIN df_magnetic_card_consume_line ON ((df_magnetic_card_consume_line.consume_id = df_magnetic_card_consume.id)))) 
                  WHERE df_magnetic_card_consume.close_date is null /* AND df_magnetic_card_consume.idempresa = emp */
                  GROUP BY df_magnetic_card.company_id, year, month, df_energy_type.name, df_energy_type.row, 
                        df_energy_source.price, product_uom.name
                 )
                 UNION ALL
                 (SELECT df_magnetic_card.company_id, date_part('year' , date) as year, date_part('month' , date) as month, 
                         df_energy_type.name, df_energy_type.row,0 AS saldocarga, df_energy_source.price, product_uom.name AS um, 0 As saldoconsumo, 
                         sum(df_magnetic_card_transfer_dependence.amount_received) AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox, 
                         0 AS column4, 0 AS column5,0 AS column6, 0 AS column7, 0 AS column8, 
                         0 AS poconsumo , 0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17     
                  FROM ((((df_energy_magnetic_card 
                  JOIN df_magnetic_card ON ((df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id)) 
                  JOIN df_energy_source ON ((df_energy_magnetic_card.energy_source_id = df_energy_source.id)))     
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id))) JOIN product_uom ON ((df_energy_type.uom_id = product_uom.id))) 
                  JOIN df_magnetic_card_transfer_dependence ON ((df_magnetic_card_transfer_dependence.magnetic_card_id = df_energy_magnetic_card.id))) 
                  WHERE df_magnetic_card_transfer_dependence.close_date is null /* AND df_energy_card_load.idempresa = emp */
                        and (df_magnetic_card_transfer_dependence.amount_received > (0)::numeric) 
                  GROUP BY df_magnetic_card.company_id, year, month, df_energy_type.name, df_energy_type.row, df_energy_source.price, 
                           product_uom.name
                 )
                 UNION ALL
                 (SELECT df_magnetic_card.company_id, date_part('year' , date) as year, date_part('month' , date) as month,  
                         df_energy_type.name, df_energy_type.row,0 AS saldocarga, df_energy_source.price, product_uom.name AS um, 
                         0 As saldoconsumo, 0 AS saldorecib, sum(df_magnetic_card_transfer_dependence.amount_sent) AS saldoentreg, 0 AS saldo_actual, 
                         0 AS saldoprox, 0 AS column4, 0 AS column5,0 AS column6, 0 AS column7, 
                         0 AS column8, 0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17        
                  FROM ((((df_energy_magnetic_card  
                  JOIN df_magnetic_card ON ((df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id))
                  JOIN df_energy_source ON ((df_energy_magnetic_card.energy_source_id = df_energy_source.id)))     
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id))) JOIN product_uom ON ((df_energy_type.uom_id = product_uom.id))) 
                  JOIN df_magnetic_card_transfer_dependence ON ((df_magnetic_card_transfer_dependence.magnetic_card_id = df_energy_magnetic_card.id))) 
                  WHERE df_magnetic_card_transfer_dependence.close_date is null /* AND df_energy_card_load.idempresa = emp */
                        and (df_magnetic_card_transfer_dependence.amount_sent > (0)::numeric) 
                  GROUP BY df_magnetic_card.company_id, year, month, df_energy_type.name, df_energy_type.row, df_energy_source.price, 
                         product_uom.name
                 )
                 UNION ALL
                 (SELECT company_id ,
                         case when not (select date from df_magnetic_card_load where close_date is null order by date desc) is null
                              then date_part('year',  (select date from df_magnetic_card_load where close_date is null order by date desc limit 1))
                              else case when (select date from df_magnetic_card_consume where close_date is null order by date desc) is null 
                                        then date_part('year',  (select date from df_magnetic_card_consume where close_date is null order by date desc limit 1))
                                   end     
                         end as year,
                         case when not (select date from df_magnetic_card_load where close_date is null order by date desc) is null
                              then date_part('month',  (select date from df_magnetic_card_load where close_date is null order by date desc limit 1))
                              else case when (select date from df_magnetic_card_consume where close_date is null order by date desc) is null 
                                        then date_part('month',  (select date from df_magnetic_card_consume where close_date is null order by date desc limit 1))
                                   end     
                         end as month, df_energy_type.name, df_energy_type.row,
                         0 AS saldocarga, df_energy_source.price , product_uom.name AS um, 0 As saldoconsumo, 
                         0 AS saldorecib, 0 AS saldoentreg, sum(df_magnetic_card.current_balance) AS saldo_actual,  0 AS saldoprox,
                         0 AS column4, 0 AS column5,0 AS column6, 0 AS column7, 0 AS column8, 
                         0 AS poconsumo, 0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17     
                  FROM (((df_energy_magnetic_card
                  JOIN df_magnetic_card ON ((df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id))  
                  JOIN df_energy_source ON ((df_energy_magnetic_card.energy_source_id = df_energy_source.id)))     
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id))) JOIN product_uom ON ((df_energy_type.uom_id = product_uom.id)))
                  /*where nom_tarjetas.idempresa = ' ||emp|| ' */
                  GROUP BY company_id, df_energy_type.name, df_energy_type.row, df_energy_source.price, product_uom.name
                 )
                 UNION ALL
                 (SELECT df_energy_stock_receive.company_id, date_part('year' , date) as year,  date_part('month' , date) as month, 
                         df_energy_type.name, df_energy_type.row,0 AS saldocarga, df_energy_source.price, product_uom.name AS um, 0 As saldoconsumo, 
                         0 AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual,  0 AS saldoprox, 
                         sum(CASE WHEN df_energy_stock_receive.purchase_form = 'C'   THEN df_energy_stock_receive.amount ELSE 0 END) AS column4,
                         sum(CASE WHEN df_energy_stock_receive.purchase_form = 'O'   THEN df_energy_stock_receive.amount ELSE 0 END) AS column5, 0 AS column6,
                         0 AS column7, 0 AS column8, 0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 0 As column16 ,0 AS column17   
                  FROM ((df_energy_stock_receive JOIN df_energy_source ON ((df_energy_stock_receive.energy_source_id = df_energy_source.id))) 
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id))) JOIN product_uom ON df_energy_type.uom_id = product_uom.id
                  where df_energy_stock_receive.close_date is null /*AND por_entradas.idempresa = ' ||emp|| ' */
                  GROUP BY df_energy_stock_receive.company_id, year, month, df_energy_type.name, df_energy_type.row, 
                           df_energy_source.price, product_uom.name
                 )
                 UNION ALL
                 (SELECT df_energy_stock_consume.company_id, date_part('year' , date) as year, date_part('month' , date) as month, 
                         df_energy_type.name, df_energy_type.row,0 AS saldocarga, df_energy_source.price, product_uom.name AS um, 0 As saldoconsumo, 
                         0 AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox, 0 AS column4, 0 AS column5,  
                         sum(CASE WHEN df_energy_stock_consume.consume_type = 'D'  THEN df_energy_stock_consume_lines.amount ELSE 0 END) AS column6,
                         sum(CASE WHEN df_energy_stock_consume.consume_type =  'I'  THEN df_energy_stock_consume_lines.amount ELSE 0 END) AS column7, 
                         sum(CASE WHEN df_energy_stock_consume.consume_type =  'O'  THEN df_energy_stock_consume_lines.amount ELSE 0 END) AS column8,
                         0 AS poconsumo,0 AS demandaconsumo  , 0 As column3 , 0 As column16,0 AS column17    
                  FROM df_energy_stock_consume JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id
                  JOIN df_energy_type ON df_energy_source.type_id = df_energy_type.id JOIN product_uom ON df_energy_type.uom_id = product_uom.id 
                  JOIN df_energy_stock_consume_lines ON df_energy_stock_consume.id= df_energy_stock_consume_lines.consume_id 
                  WHERE df_energy_stock_consume.close_date is null /* AND por_consumo.idempresa = ' ||emp|| '*/
                  GROUP BY df_energy_stock_consume.company_id, year, month, df_energy_type.name, df_energy_type.row, 
                           df_energy_source.price, product_uom.name
                 )
                 UNION ALL /*tomando mes anterior*/
                 (SELECT  company_id, year, month, name, row,0 AS saldocarga, 1 As price, um, 0 As saldoconsumo,0 AS saldorecib, 
                          0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5,0 AS column6, 0 AS column7,
                          0 AS column8, 0 AS poconsumo, 0 AS demandaconsumo, 0 As column3 , coalesce(column16,0) as column16 ,0 AS column17    
                  FROM df_energy_planning_5073 
                  where /*company_id = ' ||emp|| ' AND*/ 
                       year = (select case when not (select date from df_magnetic_card_load where close_date is null order by date desc) is null
                                      then date_part('year',  (select date from df_magnetic_card_load where close_date is null order by date desc limit 1))
                                      else case when (select date from df_magnetic_card_consume where close_date is null order by date desc) is null 
                                                then date_part('year',  (select date from df_magnetic_card_consume where close_date is null order by date desc limit 1))
                                           end     
                                      end as year) AND
                       month = (select case when not (select date from df_magnetic_card_load where close_date is null order by date desc) is null
                                            then date_part('month',  (select date from df_magnetic_card_load where close_date is null order by date desc limit 1)) -1
                                            else case when (select date from df_magnetic_card_consume where close_date is null order by date desc) is null 
                                                 then date_part('month',  (select date from df_magnetic_card_consume where close_date is null order by date desc limit 1)) -1
                                                 end     
                                       end as month) 
                 )
                 UNION ALL /*inventario inicial */
                 (SELECT company_id, year, month, name, row,0 AS saldocarga, 1 As precio, um, 0 As saldoconsumo, 0 AS saldorecib,
                         0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5,0 AS column6, 0 AS column7,
                         0 AS column8, 0 AS poconsumo, 0 AS demandaconsumo,  coalesce(column9,0) As column3 , 0 as column16,0 AS column17    
                  FROM df_energy_planning_5073
                  where /*his_modelo5073.idempresa = ' ||emp|| ' AND */ 
                       (year = (select case when not (select date from df_energy_stock_receive where close_date is null order by date desc) is null
                                            then case when date_part('month',  (select date from df_energy_stock_receive where close_date is null order by date desc limit 1)) =1
                                                      then date_part('year',  (select date from df_energy_stock_receive where close_date is null order by date desc limit 1)) -1
                                                     else date_part('year',  (select date from df_energy_stock_receive where close_date is null order by date desc limit 1))
                                                 end     
                                            else case when (select date from df_energy_stock_consume where close_date is null order by date desc) is null 
                                                      then case when date_part('month',  (select date from df_energy_stock_consume where close_date is null order by date desc limit 1)) =1
                                                                then date_part('year',  (select date from df_energy_stock_consume where close_date is null order by date desc limit 1)) -1
                                                                else date_part('year',  (select date from df_energy_stock_consume where close_date is null order by date desc limit 1))
                                                           end     
                                                 end     
                                       end as year) AND
                        month = (select case when not (select date from df_energy_stock_receive where close_date is null order by date desc) is null
                                             then case when date_part('month',  (select date from df_energy_stock_receive where close_date is null order by date desc limit 1)) =1
                                                       then 12
                                                       else date_part('month',  (select date from df_energy_stock_receive where close_date is null order by date desc limit 1)) -1
                                                  end    
                                        else case when (select date from df_energy_stock_consume where close_date is null order by date desc) is null 
                                                  then case when date_part('month',  (select date from df_energy_stock_consume where close_date is null order by date desc limit 1)) =1
                                                            then 12
                                                            else date_part('month',  (select date from df_energy_stock_consume where close_date is null order by date desc limit 1)) -1
                                                       end     
                                             end     
                                        end as month)) 
                 )
                 UNION ALL
                 (SELECT df_energy_stock_consume.company_id, date_part('year' , date) as year, date_part('month' , date) as month, 
                         'Combustible Diesel total en transporte' AS name, '920' AS row,0 AS saldocarga, df_energy_source.price, 'MilesL'  AS um, 
                         0 As saldoconsumo, 0 AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox, 0 AS column4, 0 AS column5,  
                         sum(CASE WHEN df_energy_stock_consume.consume_type = 'D'  THEN df_energy_stock_consume_lines.amount ELSE 0 END) AS column6,
                         sum(CASE WHEN df_energy_stock_consume.consume_type = 'I'   THEN df_energy_stock_consume_lines.amount ELSE 0 END) AS column7,
                         0 AS column8,0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17    
                  FROM df_energy_stock_consume JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id
                  JOIN df_energy_type ON df_energy_source.type_id = df_energy_type.id JOIN product_uom ON df_energy_type.uom_id = product_uom.id
                  JOIN df_energy_stock_consume_lines ON df_energy_stock_consume.id= df_energy_stock_consume_lines.consume_id 
                  JOIN df_energy_activities_company ON df_energy_stock_consume_lines.activity_id = df_energy_activities_company.id
                  JOIN df_energy_generic ON df_energy_type.generic_id = df_energy_generic.id
                  WHERE df_energy_stock_consume.close_date is null /*AND por_consumo.idempresa = ' ||emp|| ' */ AND  df_energy_activities_company.activity_type = 
                        'transport'  AND df_energy_generic.name = 'Diesel'
                  GROUP BY df_energy_stock_consume.company_id, year, month, df_energy_type.name, df_energy_type.row, 
                          df_energy_source.price, product_uom.name
                 )
                 UNION ALL
                 (SELECT df_magnetic_card.company_id,  date_part('year' , date) as year, date_part('month' , date) as month, 
                        'Combustible Diesel total en transporte' AS name, '920' AS row,0 AS saldocarga , df_energy_source.price, 'MilesL'  AS um,
                         sum(df_magnetic_card_consume_line.amount) AS saldoconsumo, 0 AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,
                         0 AS column4, 0 AS column5,0 AS column6, 0 AS column7, 0 AS column8, 
                         0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17         
                  FROM (((((df_energy_magnetic_card 
                  JOIN df_magnetic_card ON ((df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id)) 
                  JOIN df_energy_source ON ((df_energy_magnetic_card.energy_source_id = df_energy_source.id))) 
                  JOIN df_energy_type ON ((df_energy_source.type_id = df_energy_type.id))) JOIN product_uom ON ((df_energy_type.uom_id = product_uom.id))) 
                  JOIN df_magnetic_card_consume ON   (df_magnetic_card_consume.magnetic_card_id = df_energy_magnetic_card.id )
                  JOIN df_magnetic_card_consume_line ON ((df_magnetic_card_consume_line.consume_id = df_magnetic_card_consume.id)))) 
                  JOIN df_energy_activities_company ON df_magnetic_card_consume_line.activity_id = df_energy_activities_company.id
                  JOIN df_energy_generic ON df_energy_type.generic_id = df_energy_generic.id
                  WHERE df_magnetic_card_consume.close_date is null /*  AND tar_consumo.idempresa = emp */ AND
                       df_energy_activities_company.activity_type = 'transport' AND df_energy_generic.name = 'Diesel'
                  GROUP BY df_magnetic_card.company_id, year, month, df_energy_type.name, df_energy_type.row, df_energy_source.price, product_uom.name
                 )
                 UNION ALL
                 (SELECT df_energy_electricity_meter.company_id, princ.year, princ.month, df_energy_type.name, df_energy_type.row,
                         0 AS saldocarga, 1 AS price, 'MWh' AS um, 0 As saldoconsumo, 0 AS saldorecib, 0 AS saldoentreg, 
                         0 AS saldo_actual, 0 AS saldoprox, 0 AS column4, 0 AS column5,
                          sum((princ.reading - (( SELECT df_energy_electricity_readings.reading
                                  FROM df_energy_electricity_readings
                                  WHERE princ.meter_id = df_energy_electricity_readings.meter_id  AND 
                                        princ.reading_schedule_id = df_energy_electricity_readings.reading_schedule_id 
                                        AND princ.date > df_energy_electricity_readings.date /*AND por_lectura.idcierre = ' ||cierre|| '*/
                                  ORDER BY df_energy_electricity_readings.date DESC
                                  LIMIT 1)) ) * df_energy_electricity_meter.factor::numeric) AS colum6, 0 AS column7, 0 AS column8, 0 AS poconsumo,
                         0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17    
                  FROM (select *, date_part('year' , date) as year,  date_part('month' , date) as month
                        from df_energy_electricity_readings) princ
                  JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id
                  JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id
                  LEFT JOIN df_energy_electricity_bills ON princ.meter_id = df_energy_electricity_bills.meter_id AND date_part('year' , princ.date) = 
                            df_energy_electricity_bills.year AND date_part('Month' , princ.date) = df_energy_electricity_bills.month 
                  join df_energy_generic ON df_energy_generic.name = 'Electricidad' 
                  join df_energy_type ON df_energy_type.generic_id = df_energy_generic.id
                  WHERE df_energy_electricity_meter.meter_type = 'D'  /*AND princ.idempresa = ' ||emp|| ' AND (princ.close_date is null ) */
                  group by df_energy_electricity_meter.company_id, princ.year, princ.month, df_energy_type.name, 
                           df_energy_type.row , price, um
                 )
                 UNION ALL
                 (SELECT df_energy_electricity_meter.company_id, princ.year, princ.month, df_energy_type.name, df_energy_type.row,
                         0 AS saldocarga, 1 AS price, 'MWh' AS um, 0 As saldoconsumo, 0 AS saldorecib, 0 AS saldoentreg, 
                         0 AS saldo_actual, 0 AS saldoprox, 0 AS column4, 0 AS column5,
                          sum((princ.reading - ((SELECT df_energy_electricity_readings.reading
                                 FROM df_energy_electricity_readings
                                 WHERE princ.meter_id = df_energy_electricity_readings.meter_id AND princ.date > df_energy_electricity_readings.date 
                                       /*AND por_lectura.idcierre = ' ||cierre|| '*/
                                 ORDER BY df_energy_electricity_readings.date DESC
                                 LIMIT 1)) ) * df_energy_electricity_meter.factor::numeric) AS colum6, 0 AS column7, 0 AS column8, 0 AS poconsumo,
                        0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17    
                  FROM (select *, date_part('year' , date) as year,  date_part('month' , date) as month
                        from df_energy_electricity_readings) princ
                  JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id
              JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id
              LEFT JOIN df_energy_electricity_bills ON princ.meter_id = df_energy_electricity_bills.meter_id AND date_part('year' , princ.date) = 
                        df_energy_electricity_bills.year AND date_part('Month' , princ.date) = df_energy_electricity_bills.month 
              join df_energy_generic ON df_energy_generic.name = 'Electricidad' 
              join df_energy_type ON df_energy_type.generic_id = df_energy_generic.id
              WHERE df_energy_electricity_meter.meter_type = 'A' /* AND princ.idempresa = ' ||emp|| ' AND (princ.close_date is null   
                    OR princ.date IN 
                       (select readings1.date from df_energy_electricity_readings  AS readings1  
                        where readings1.idcierre is null and  readings1.meter_id = princ.meter_id  Order BY readings1.date Limit 1))*/
              group by df_energy_electricity_meter.company_id, princ.year, princ.month, df_energy_type.name, 
                       df_energy_type.row, price, um
             )
             UNION ALL
             (SELECT company_id,  year, month, 'Energía Eléctrica Facturada' AS name, '951'  AS row, 
                     0 AS saldocarga, 1 AS price,  'MWh'  AS um, 0 As saldoconsumo, 
                     0 AS saldorecib, 0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5, 
                     coalesce(sum(invoiced),0) AS colum6, 0 AS column7, 0 AS column8, 
                     0 AS poconsumo,0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17
              From df_energy_electricity_bills
              JOIN df_energy_electricity_meter ON df_energy_electricity_bills.meter_id = df_energy_electricity_meter.id
              JOIN (select date from df_energy_electricity_readings where df_energy_electricity_readings.close_date is null limit 1) as sec
                   on df_energy_electricity_bills.month = date_part('Month', sec.date) and df_energy_electricity_bills.year = date_part('Year',sec.date)
              /*WHERE df_energy_electricity_meter.company_id = ' ||emp|| ' */
              group by df_energy_electricity_meter.company_id, year, month
             )
            UNION ALL /*Real mes del año anterior */
            (SELECT company_id, year, month, name, row,0 AS saldocarga, 1 As precio, um, 0 As saldoconsumo, 0 AS saldorecib,
                    0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5, 0 AS column6, 0 AS column7,
                    0 AS column8, 0 AS poconsumo, 0 AS demandaconsumo,  0 As column3 , 0 AS column16, column17 
             FROM df_energy_planning_5073
             where /*company_id = ' ||emp|| ' AND*/ 
                  year = (select case when not (select date from df_magnetic_card_load where close_date is null order by date desc) is null
                                 then date_part('year',  (select date from df_magnetic_card_load where close_date is null order by date desc limit 1)) -1
                                 else case when (select date from df_magnetic_card_consume where close_date is null order by date desc) is null 
                                          then date_part('year',  (select date from df_magnetic_card_consume where close_date is null order by date desc limit 1)) -1
                                      end     
                                 end as year) AND
                  month = (select case when not (select date from df_magnetic_card_load where close_date is null order by date desc) is null
                                  then date_part('month',  (select date from df_magnetic_card_load where close_date is null order by date desc limit 1))
                                  else case when (select date from df_magnetic_card_consume where close_date is null order by date desc) is null 
                                            then date_part('month',  (select date from df_magnetic_card_consume where close_date is null order by date desc limit 1))
                                       end     
                                  end as month) 
            )
         )as princ
        GROUP BY company_id, name, row, um
        Order By company_id, name, row, um
     )
    """)
                
df_planning_5073_view()



class df_planning_report_5073(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_planning_report_5073, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
 #           'get_data3': self.get_data3,
 
        })
 
 
 
    def get_data(self,form):
        data = {}
 
        year = form['year']
        month = form['month']

        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
                
        sql = """ select year, month, name,row,um,column3,column4,column5,column6,column7,column8,column9,column10,column11,column12,column13,column14,column15,column16,column17
                  from df_planning_5073_view
                  Where  company_id = """ + str(company_id) + """
                  Order by row """ 
#                 where year = """ + str(year) + " and month = " + str(month) + " Order by row "
#                 WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)
 
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))
        return data
 
    def get_data2(self,form):
        data = {}
  
        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
        sql = """ select sum(column3) as column3,sum(column4)as column4,sum(column5)as column5,sum(column6)as column6,sum(column7)as column7,
                        sum(column8)as column8,sum(column9)as column9,sum(column10)as column10,sum(column11)as column11,sum(column12)as column12,
                        sum(column13)as column13,sum(column14)as column14,sum(column15)as column15,sum(column16)as column16,sum(column17)as column17
                  from df_planning_5073_view
                  Where  company_id = """ + str(company_id) + """
                  group by  year, month """ 
#                  Where  year = """ + str(year) + " and month = " + str(month) +  " group by  year, month "
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()

        return data  
    
          
 
report_sxw.report_sxw('report.df.planning.report.5073', 'df.energy.planning.monthly.plan', 'df_energy_planning/report/df_planning_report_5073.rml', parser=df_planning_report_5073, header="external")
 
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: