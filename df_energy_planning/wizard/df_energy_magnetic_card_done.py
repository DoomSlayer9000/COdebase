# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import osv, fields
from tools.translate import _
import calendar
import time


class df_energy_magnetic_card_done(osv.osv_memory):
    _name = 'df.magnetic.card.done'
    _description = 'Cerrar periodo'
    _columns = {
       'insurance': fields.boolean('Insurance'), 
       'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
       'age': fields.char('Year', size=4),      
    }
    
    def confirm(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
       
       
       

        time_format = "%Y-%m-%d %H:%M:%S"
       
        objet_confirm = self.browse(cr, uid, ids[0], context=context)
        #periods = self.pool.get('account.period').find(cr, uid)
        #period = self.pool.get('account.period').browse(cr, uid, periods)
        company = self.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card', context=context),
       
        #aux = period[0].date_start
       
        date = calendar.monthrange(int(objet_confirm.age),int(objet_confirm.month))
       
        if objet_confirm.month < 10:
            start_date = str(objet_confirm.age)+'-0'+str(objet_confirm.month)+'-01 00:00:00'
            start_stop = str(objet_confirm.age)+'-0'+str(objet_confirm.month)+'-'+str(date[1])+' 23:59:59'
        else:
            start_date = str(objet_confirm.age)+'-'+str(objet_confirm.month)+'-01 00:00:00'
            start_stop = str(objet_confirm.age)+'-'+str(objet_confirm.month)+'-'+str(date[1])+ ' 23:59:59'
           
       
       
       
        obj_model = self.pool.get('ir.model')
       
        load = self.pool.get('df.magnetic.card.load')
        consume = self.pool.get('df.magnetic.card.consume')
        transfer_amount = self.pool.get('df.magnetic.card.transfer.amount')
        transfer_dependence = self.pool.get('df.magnetic.card.transfer.dependence')
        adjustment_amount = self.pool.get('df.magnetic.card.adjustment.amount')
        deliver = self.pool.get('df.magnetic.card.deliver')
        change_energy = self.pool.get('df.energy.card.change.energy')
       
        if (obj_model.search(cr, uid, [('model','=', 'df.energy.electricity.readings')], context = context)):
            readings = self.pool.get('df.energy.electricity.readings')
            cant_readings = readings.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
            if len(cant_readings) != 0:
                raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
           
            cant_readings = readings.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            readingss = readings.browse(cr, uid, cant_readings)
            for r in readingss:
                readings.write(cr, uid, r.id,{'state': 'done', 'close_date': start_stop})
               
        if (obj_model.search(cr, uid, [('model','=', 'df.energy.stock.receive')], context = context)):
            receive = self.pool.get('df.energy.stock.receive')
            cant_receives = receive.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
            if len(cant_receives) != 0:
                raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
           
            cant_receives = receive.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            receives = receive.browse(cr, uid, cant_receives)
            for r in receives:
                receive.write(cr, uid, r.id,{ 'state': 'done', 'close_date': start_stop})
               
        if (obj_model.search(cr, uid, [('model','=', 'df.energy.stock.consume')], context = context)):
            consume_stock = self.pool.get('df.energy.stock.consume')
            cant_consumes_stock = consume_stock.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
            if len(cant_consumes_stock) != 0:
                raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
           
            cant_consumes_stock = consume_stock.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            consumes_stock = consume_stock.browse(cr, uid, cant_consumes_stock)
            for c in consumes_stock:
                consume_stock.write(cr, uid, c.id,{ 'state': 'done', 'close_date': start_stop})
               
        cant_load = load.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
        cant_consume = consume.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
        cant_transfer_dependence = transfer_dependence.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
        cant_adjustment_amount = adjustment_amount.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
        if (len(cant_load) != 0) or (len(cant_consume) != 0) or (len(cant_transfer_dependence) != 0 or (len(cant_adjustment_amount) != 0)):
            raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
       
       
        if objet_confirm.insurance:
            cant_load = load.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_consume = consume.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_transfer_dependence = transfer_dependence.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_adjustment_amount = adjustment_amount.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            #cant_deliver = deliver.search(cr, uid, [('state', '=', 'draft'), ('state', '=', 'waiting'), ('date', '>', start_date), ('date', '<', start_stop)])
           
            if len(cant_load) != 0:
                raise osv.except_osv(_("Warning !"), _("Load in state draft"))
            if len(cant_consume) != 0:
                raise osv.except_osv(_("Warning !"), _("Consume in state draft"))
            if len(cant_transfer_dependence) != 0:
                raise osv.except_osv(_("Warning !"), _("Transfer dependence in state draft"))
            if len(cant_adjustment_amount) != 0:
                raise osv.except_osv(_("Warning !"), _("Adjustment amount in state draft"))
            #if len(cant_deliver) != 0:
            #    raise osv.except_osv(_("Warning !"), _("Deliver in state draft or state waiting"))
           
            cant_load = load.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_consume = consume.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_transfer_dependence = transfer_dependence.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_adjustment_amount = adjustment_amount.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_transfer_amount = transfer_amount.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
            cant_change_energy = change_energy.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                   
           
            loads = load.browse(cr, uid, cant_load)
            consumes = load.browse(cr, uid, cant_consume)
            transfer_dependences = load.browse(cr, uid, cant_transfer_dependence)
            adjustment_amounts = load.browse(cr, uid, cant_adjustment_amount)
            #delivers = load.browse(cr, uid, cant_deliver)
            transfer_amounts = transfer_amount.browse(cr, uid, cant_transfer_amount)
            change_energys = change_energy.browse(cr, uid, cant_change_energy)
           
           
            for l in loads:
                load.write(cr, uid, l.id,{ 'state': 'done', 'close_date': start_stop})
            for c in consumes:
                consume.write(cr, uid, c.id,{ 'state': 'done', 'close_date': start_stop})                
            for td in transfer_dependences:
                transfer_dependence.write(cr, uid, td.id,{ 'state': 'done', 'close_date': start_stop})
            for aa in adjustment_amounts:
                adjustment_amount.write(cr, uid, aa.id,{ 'state': 'done', 'close_date': start_stop})
            #for d in delivers:
            #    deliver.write(cr, uid, d.id,{ 'state': 'done', 'close_date': start_stop})
            for ta in transfer_amounts:
                transfer_amount.write(cr, uid, ta.id,{ 'state': 'done', 'close_date': start_stop})
            for ce in change_energys:
                change_energy.write(cr, uid, ce.id,{ 'state': 'done', 'close_date': start_stop})
               
            year = objet_confirm.age
            month = objet_confirm.month
            company_id = company[0]

            sql_5073 = """ insert into df_energy_planning_5073( company_id,  year,  month,  name,  row,  um,  column10, column11, column12, column13, column14, column15,  
                    column4, column5, column6, column7,column1, column2, column8,column3 , column16, column9, column17 )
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
                  where date_part('year', df_magnetic_card_load.close_date) = """ + str(year) + """  and date_part('month', df_magnetic_card_load.close_date) = """ + str(month) + """
                        AND df_magnetic_card_load.company_id = """ + str(company_id) + """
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
                  WHERE date_part('year', df_magnetic_card_consume.close_date) = """ + str(year) + """  and date_part('month', df_magnetic_card_consume.close_date) = """ + str(month) + """
                        AND df_magnetic_card_consume.company_id = """ + str(company_id) + """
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
                  WHERE date_part('year', df_magnetic_card_transfer_dependence.close_date) = """ + str(year) + """  and date_part('month', df_magnetic_card_transfer_dependence.close_date) = """ + str(month) + """
                        AND df_magnetic_card_transfer_dependence.company_id = """ + str(company_id) + """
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
                  WHERE date_part('year', df_magnetic_card_transfer_dependence.close_date) = """ + str(year) + """  and date_part('month', df_magnetic_card_transfer_dependence.close_date) = """ + str(month) + """
                        AND df_magnetic_card_transfer_dependence.company_id = """ + str(company_id) + """
                        and (df_magnetic_card_transfer_dependence.amount_sent > (0)::numeric) 
                  GROUP BY df_magnetic_card.company_id, year, month, df_energy_type.name, df_energy_type.row, df_energy_source.price, 
                         product_uom.name
                 )
                 UNION ALL
                 (SELECT company_id ,
                         case when exists(select date from df_magnetic_card_load 
                                        where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                        order by date desc) 
                              then date_part('year',  (select date from df_magnetic_card_load 
                                                       where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                       order by date desc limit 1))
                              else case when exists(select date from df_magnetic_card_consume 
                                              where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                              order by date desc) 
                                        then date_part('year',  (select date from df_magnetic_card_consume 
                                                                 where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                 order by date desc limit 1))
                                   end     
                         end as year,
                         case when exists(select date from df_magnetic_card_load 
                                        where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                        order by date desc) 
                              then date_part('month',  (select date from df_magnetic_card_load 
                                                        where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                        order by date desc limit 1))
                              else case when exists(select date from df_magnetic_card_consume 
                                              where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                              order by date desc)  
                                        then date_part('month',  (select date from df_magnetic_card_consume 
                                                                  where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """  AND company_id = """ + str(company_id) + """
                                                                  order by date desc limit 1))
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
                  where df_magnetic_card.company_id = """ + str(company_id) + """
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
                  where date_part('year', df_energy_stock_receive.close_date) = """ + str(year) + """  and date_part('month', df_energy_stock_receive.close_date) = """ + str(month) + """
                       AND df_energy_stock_receive.company_id = """ + str(company_id) + """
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
                  WHERE date_part('year', df_energy_stock_consume.close_date) = """ + str(year) + """  and date_part('month', df_energy_stock_consume.close_date) = """ + str(month) + """
                        AND df_energy_stock_consume.company_id = """ + str(company_id) + """
                  GROUP BY df_energy_stock_consume.company_id, year, month, df_energy_type.name, df_energy_type.row, 
                           df_energy_source.price, product_uom.name
                 )
                 UNION ALL /*tomando mes anterior*/
                 (SELECT  company_id, year, month, name, row,0 AS saldocarga, 1 As price, um, 0 As saldoconsumo,0 AS saldorecib, 
                          0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5,0 AS column6, 0 AS column7,
                          0 AS column8, 0 AS poconsumo, 0 AS demandaconsumo, 0 As column3 , coalesce(column16,0) as column16 ,0 AS column17    
                  FROM df_energy_planning_5073 
                  where df_energy_planning_5073.company_id = """ + str(company_id) + """ AND 
                       year = (select case when  exists(select date from df_magnetic_card_load 
                                           where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                           order by date desc) 
                                      then date_part('year',  (select date from df_magnetic_card_load 
                                                               where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                               order by date desc limit 1))
                                      else case when exists(select date from df_magnetic_card_consume 
                                                      where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                      order by date desc)  
                                                then date_part('year',  (select date from df_magnetic_card_consume 
                                                                         where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                         order by date desc limit 1))
                                           end     
                                      end as year) AND
                       month = (select case when exists(select date from df_magnetic_card_load 
                                                      where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                      order by date desc) 
                                            then date_part('month',  (select date from df_magnetic_card_load 
                                                                      where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                      order by date desc limit 1)) -1
                                            else case when exists(select date from df_magnetic_card_consume 
                                                            where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                            order by date desc)  
                                                 then date_part('month',  (select date from df_magnetic_card_consume 
                                                                           where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                           order by date desc limit 1)) -1
                                                 end     
                                       end as month) 
                 )
                 UNION ALL /*inventario inicial */
                 (SELECT company_id, year, month, name, row,0 AS saldocarga, 1 As precio, um, 0 As saldoconsumo, 0 AS saldorecib,
                         0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5,0 AS column6, 0 AS column7,
                         0 AS column8, 0 AS poconsumo, 0 AS demandaconsumo,  coalesce(column9,0) As column3 , 0 as column16,0 AS column17    
                  FROM df_energy_planning_5073
                  where df_energy_planning_5073.company_id = """ + str(company_id) + """ AND  
                       (year = (select case when  exists(select date from df_energy_stock_receive 
                                                      where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                      order by date desc) 
                                            then case when date_part('month',  (select date from df_energy_stock_receive 
                                                                                where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                order by date desc limit 1)) =1
                                                      then date_part('year',  (select date from df_energy_stock_receive 
                                                                               where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                               order by date desc limit 1)) -1
                                                     else date_part('year',  (select date from df_energy_stock_receive 
                                                                              where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                              order by date desc limit 1))
                                                 end     
                                            else case when exists(select date from df_energy_stock_consume 
                                                            where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                            order by date desc)  
                                                      then case when date_part('month',  (select date from df_energy_stock_consume 
                                                                                          where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                          order by date desc limit 1)) =1
                                                                then date_part('year',  (select date from df_energy_stock_consume 
                                                                                         where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                         order by date desc limit 1)) -1
                                                                else date_part('year',  (select date from df_energy_stock_consume 
                                                                                         where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                         order by date desc limit 1))
                                                           end     
                                                 end     
                                       end as year) AND
                        month = (select case when  exists(select date from df_energy_stock_receive 
                                                       where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                       order by date desc) 
                                             then case when date_part('month',  (select date from df_energy_stock_receive 
                                                                                 where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                 order by date desc limit 1)) =1
                                                       then 12
                                                       else date_part('month',  (select date from df_energy_stock_receive 
                                                                                 where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                 order by date desc limit 1)) -1
                                                  end    
                                        else case when exists(select date from df_energy_stock_consume 
                                                        where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                        order by date desc)  
                                                  then case when date_part('month',  (select date from df_energy_stock_consume 
                                                                                      where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                      order by date desc limit 1)) =1
                                                            then 12
                                                            else date_part('month',  (select date from df_energy_stock_consume 
                                                                                      where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                      order by date desc limit 1)) -1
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
                  WHERE date_part('year', df_energy_stock_consume.close_date) = """ + str(year) + """  and date_part('month', df_energy_stock_consume.close_date) = """ + str(month) + """
                        AND df_energy_stock_consume.company_id = """ + str(company_id) + """ AND  df_energy_activities_company.activity_type = 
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
                  WHERE date_part('year', df_magnetic_card_consume.close_date) = """ + str(year) + """  and date_part('month', df_magnetic_card_consume.close_date) = """ + str(month) + """
                        AND df_magnetic_card_consume.company_id = """ + str(company_id) + """ AND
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
                  WHERE df_energy_electricity_meter.meter_type = 'D'  AND princ.company_id = """ + str(company_id) + """ /* AND (princ.close_date is null ) */
                  group by df_energy_electricity_meter.company_id, princ.year, princ.month, df_energy_type.name, 
                           df_energy_type.row , price, um
                 )
                 UNION ALL
                 (SELECT df_energy_electricity_meter.company_id, princ.year, princ.month, df_energy_type.name, df_energy_type.row,
                         0 AS saldocarga, 1 AS price, 'MWh' AS um, 0 As saldoconsumo, 0 AS saldorecib, 0 AS saldoentreg, 
                         0 AS saldo_actual, 0 AS saldoprox, 0 AS column4, 0 AS column5,
                          sum(( ((SELECT df_energy_electricity_readings.reading
                                 FROM df_energy_electricity_readings
                                 WHERE princ.meter_id = df_energy_electricity_readings.meter_id AND princ.date > df_energy_electricity_readings.date 
                                       /*AND por_lectura.idcierre = ' ||cierre|| '*/
                                 ORDER BY df_energy_electricity_readings.date DESC
                                 LIMIT 1)) - princ.reading) * df_energy_electricity_meter.factor::numeric) AS colum6, 0 AS column7, 0 AS column8, 0 AS poconsumo,
                        0 AS demandaconsumo, 0 As column3 , 0 As column16,0 AS column17    
                  FROM (select *, date_part('year' , date) as year,  date_part('month' , date) as month
                        from df_energy_electricity_readings) princ
                  JOIN df_energy_electricity_meter ON princ.meter_id = df_energy_electricity_meter.id
              JOIN df_energy_electricity_reading_schedule ON princ.reading_schedule_id = df_energy_electricity_reading_schedule.id
              LEFT JOIN df_energy_electricity_bills ON princ.meter_id = df_energy_electricity_bills.meter_id AND date_part('year' , princ.date) = 
                        df_energy_electricity_bills.year AND date_part('Month' , princ.date) = df_energy_electricity_bills.month 
              join df_energy_generic ON df_energy_generic.name = 'Electricidad' 
              join df_energy_type ON df_energy_type.generic_id = df_energy_generic.id
              WHERE df_energy_electricity_meter.meter_type = 'A' AND princ.company_id = """ + str(company_id) + """ /* AND (princ.close_date is null   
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
              JOIN (select date from df_energy_electricity_readings 
                    where date_part('year', df_energy_electricity_readings.close_date) = """ + str(year) + """  and date_part('month', df_energy_electricity_readings.close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                      limit 1) as sec
                   on df_energy_electricity_bills.month = date_part('Month', sec.date) and df_energy_electricity_bills.year = date_part('Year',sec.date)
              WHERE df_energy_electricity_meter.company_id = """ + str(company_id) + """
              group by df_energy_electricity_meter.company_id, year, month
             )
            UNION ALL /*Real mes del año anterior */
            (SELECT company_id, year, month, name, row,0 AS saldocarga, 1 As precio, um, 0 As saldoconsumo, 0 AS saldorecib,
                    0 AS saldoentreg, 0 AS saldo_actual, 0 AS saldoprox,0 AS column4, 0 AS column5, 0 AS column6, 0 AS column7,
                    0 AS column8, 0 AS poconsumo, 0 AS demandaconsumo,  0 As column3 , 0 AS column16, column17 
             FROM df_energy_planning_5073
             where df_energy_planning_5073.company_id = """ + str(company_id) + """ AND 
                  year = (select case when exists(select date from df_magnetic_card_load 
                          where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                          order by date desc) 
                                 then date_part('year',  (select date from df_magnetic_card_load 
                                                          where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                          order by date desc limit 1)) -1
                                 else case when exists(select date from df_magnetic_card_consume 
                                                 where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                 order by date desc)  
                                          then date_part('year',  (select date from df_magnetic_card_consume 
                                                                   where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                   order by date desc limit 1)) -1
                                      end     
                                 end as year) AND
                  month = (select case when exists(select date from df_magnetic_card_load 
                           where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                           order by date desc) 
                                  then date_part('month',  (select date from df_magnetic_card_load 
                                                            where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                            order by date desc limit 1))
                                  else case when exists(select date from df_magnetic_card_consume 
                                                  where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                  order by date desc)  
                                            then date_part('month',  (select date from df_magnetic_card_consume 
                                            where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                            order by date desc limit 1))
                                       end     
                                  end as month) 
            )
         )as princ
        GROUP BY company_id, name, row, um
        Order By company_id, name, row, um"""
        
            sql_cda002 = """insert into df_energy_planning_cda002(company_id, year,month, activity_id, consume_plan, activity_plan, consume_real, activity_real, type_id)
            select quin.company_id, quin.year, quin.month, /*quin.fecha,*/ quin.activity_id, quin.consume_plan, quin.activity_plan, quin.consume_real, 
                coalesce(sex.activity_real,0) as activity_real, quin.type_id/*, $3*/
            from (select /*to_date(date_part('year'::text, $2)::text ||  to_char(date_part('month'::text, $2),'09')|| '01' , 'YYYYMMDD') as fecha,*/
                       company_id, coalesce(ter.year,0/* cua.year*/)  as year, coalesce(ter.month, 0/*cua.month*/) as month,     
                       coalesce(ter.activity_id, 0 /*cua.activity_id*/) as activity_id, 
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
                                   WHERE date_part('year', df_magnetic_card_consume.close_date) = """ + str(year) + """  and date_part('month', df_magnetic_card_consume.close_date) = """ + str(month) + """ 
                                         AND  df_magnetic_card_consume.company_id = """ + str(company_id) + """
                                   group by df_magnetic_card.company_id, date_part('year', df_magnetic_card_consume.date), date_part('Month', df_magnetic_card_consume.date), 
                                           type_id, activity_id, price
                                   UNION ALL
                                   select company_id, date_part('year', df_energy_stock_consume.date) as year, date_part('Month', df_energy_stock_consume.date) as month, type_id, activity_id, sum(amount) as lts
                                   from df_energy_stock_consume_lines
                                   inner join df_energy_stock_consume on df_energy_stock_consume.id = df_energy_stock_consume_lines.consume_id
                                   JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id
                                   WHERE date_part('year', df_energy_stock_consume.close_date) = """ + str(year) + """  and date_part('month', df_energy_stock_consume.close_date) = """ + str(month) + """  
                                         and df_energy_stock_consume.company_id = """ + str(company_id) + """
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
                                                      AND princ.company_id = """ + str(company_id) + """ /* princ (princ.idcierre =$3)*/
                                                /*group by princ.company_id, princ.idcierre, descripcion, fila, precio, um, por_datos_obe.perdida*/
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
                                                      AND princ.company_id = """ + str(company_id) + """ /* AND (princ.idcierre = ' ||cierre|| '  OR princ.date IN 
                                                   (select readings1.date from df_energy_electricity_readings  AS readings1  where readings1.idcierre is null and  
                                                       readings1.meter_id = princ.meter_id  Order BY readings1.date Limit 1)*/
                                                /*group by princ.company_id, princ.idcierre, descripcion, fila, precio, um, por_datos_obe.perdida*/
                                            ),0)  /* * porc_elect /100 */ as lts
                                   from   (select df_energy_electricity_meter.company_id, date_part('year', df_energy_electricity_readings.date) as year, date_part('Month', df_energy_electricity_readings.date) as month
                                           from df_energy_electricity_readings 
                                           inner join df_energy_electricity_meter ON df_energy_electricity_readings.meter_id = df_energy_electricity_meter.id
                                           where date_part('year', df_energy_electricity_readings.close_date) = """ + str(year) + """  and date_part('month', df_energy_electricity_readings.close_date) = """ + str(month) + """ 
                                                and df_energy_electricity_readings.company_id = """ + str(company_id) + """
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
                        full join ( select df_energy_planning_monthly_plan.* , year::integer as year1 
                                     from df_energy_planning_monthly_plan 
                                     inner join df_energy_activities_company on  df_energy_planning_monthly_plan.activity_id = df_energy_activities_company.id
                                     where df_energy_planning_monthly_plan.company_id = """ + str(company_id) + """ /*and adm = 0 */ and  
                                            year = (select case when exists(select date from df_energy_electricity_readings 
                                                                          where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                          order by date desc) 
                                                                then date_part('year',  (select date from df_energy_electricity_readings 
                                                                                         where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                                         order by date limit 1))::character varying
                                                           end as year) AND
                                            month = (select case when exists(select date from df_energy_electricity_readings 
                                                                           where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """
                                                                           order by date desc) 
                                                                 then date_part('month',  (select date from df_energy_electricity_readings 
                                                                                           where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                                                           order by date limit 1)) 
                                                            end as month))  
                                            as dos on  uno.type_id =  dos.type_id and  uno.activity_id  = dos.activity_id 
                                             and uno.year= dos.year1 and uno.month= dos.month and uno.company_id= dos.company_id
                        ) as ter
                        full join (select type_id, activity_id 
                                   from df_energy_planning_cda002 
                                      /*inner join nom_actividad on  his_cda002.idactividad = nom_actividad.idactividad*/
                                   where df_energy_planning_cda002.company_id  = """ + str(company_id) + """ /* and adm = 0 */ and
                                          year = (select case when exists(select date from df_energy_electricity_readings 
                                                                        where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                                        order by date desc) 
                                                                then date_part('year',  (select date from df_energy_electricity_readings 
                                                                                         where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                                                         order by date limit 1))
                                                           end as year) AND
                                           month = (select case when exists(select date from df_energy_electricity_readings 
                                                                          where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                                          order by date desc) 
                                                                then date_part('month',  (select date from df_energy_electricity_readings 
                                                                                          where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """  AND company_id = """ + str(company_id) + """ 
                                                                                          order by date limit 1))-1 
                                                           end as month)
                                   group by type_id, activity_id order by type_id, activity_id) as cua
                                          on ter.type_id =  cua.type_id and  ter.activity_id  = cua.activity_id
                  ) as quin
            left join (select df_energy_planning_monthly_real.* , year::integer as year1 
                       from df_energy_planning_monthly_real 
                        inner join df_energy_activities_company on  df_energy_planning_monthly_real.activity_id = df_energy_activities_company.id
                        where df_energy_planning_monthly_real.company_id =  """ + str(company_id) + """ /* and adm = 0 */ and
                               year = (select case when exists(select date from df_energy_electricity_readings 
                                                             where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                             order by date desc) 
                                                   then date_part('year',  (select date from df_energy_electricity_readings 
                                                                            where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                                            order by date limit 1))::character varying
                                                           end as year) AND
                                month = (select case when exists(select date from df_energy_electricity_readings 
                                                               where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """ AND company_id = """ + str(company_id) + """ 
                                                               order by date desc) 
                                                     then date_part('month',  (select date from df_energy_electricity_readings 
                                                                               where date_part('year', close_date) = """ + str(year) + """  and date_part('month', close_date) = """ + str(month) + """  AND company_id = """ + str(company_id) + """ 
                                                                               order by date limit 1)) 
                                                end as month)
                        )  as sex on  quin.type_id =  sex.type_id and  quin.activity_id  = sex.activity_id
                            and quin.year= sex.year1 and quin.month= sex.month and quin.company_id= sex.company_id
            order by company_id, year, month, type_id, activity_id"""
            
            cr.execute(sql_5073)
            cr.execute(sql_cda002)
            
            return {'type': 'ir.actions.act_window_close'}
       
        else:
            raise osv.except_osv(("Error !"), _("Must be insurance."))
        
           
df_energy_magnetic_card_done()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

