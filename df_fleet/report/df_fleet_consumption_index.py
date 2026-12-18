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
import time
from report import report_sxw
import calendar
import datetime
from osv import fields,osv
from tools.translate import _

class df_consumption_index(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_consumption_index, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,            
            
        })
        
        
        
    
    def get_data(self, form):
        res = []
        year = form['year']
        month = form['month']
               
        
        
        dias=calendar.monthrange(year,month)[1]
        date_start = str(year)+'-'+str(month) + '-01'
        date_end = str(year)+'-'+str(month) + '-' + str(dias)
        d = {'name': '', 'kms_route': 0, 'liters_after': 0, 'consumption_liters': 0, 'liters': 0, 'real_consume': 0, 'consume_index': 0, 'index_plan': 0}
        
        vehicle_id = self.pool.get('fleet.vehicle').search(self.cr,self.uid, [('id', '>=', '0')])
        vehicle = self.pool.get('fleet.vehicle').browse(self.cr,self.uid, vehicle_id)
            
        for v in vehicle:            
            d = {'name': '', 'kms_route': 0, 'liters_after': 0, 'consumption_liters': 0, 'liters': 0, 'real_consume': 0, 'consume_index': 0, 'index_plan': 0}            
            d['name'] = v.name
           
            #para los kms recorridos
            routing_sheet_id = self.pool.get('df.energy.transport.routing.sheet').search(self.cr,self.uid, [('vehicle_id', '=', v.id), ('delivery_date', '>=', date_start), ('delivery_date', '<=', date_end)])
            routing_sheet = self.pool.get('df.energy.transport.routing.sheet').browse(self.cr,self.uid, routing_sheet_id)    
            
            if len(routing_sheet) == 0:
                raise osv.except_osv(_("Warning !"), _("No data to display.")) 
            
            for r in routing_sheet:
                d['kms_route'] += r.total_kilometers
            
            #para los consumo(litros)
            consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr,self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
            consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)         
            for c in consume:
                for cl in c.consume_line_id:
                    if cl.vehicle_id.id == v.id:
                        change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', c.date), ('magnetic_card_id', '=', c.magnetic_card_id.id)])
                        change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                        energy_source = self.pool.get('df.energy.source').browse(self.cr, self.uid, change[-1].energy_source_id.id)
                        
                        d['consumption_liters'] += round((cl.amount/energy_source.price),2)
            
            #para indice de consumo
            if d['consumption_liters'] != 0:
                d['consume_index'] = round((d['kms_route']/d['consumption_liters']),2)
                
            #para litros en el tanque mes anterior
            if month == 1:
                other_month = 12
                other_year = year - 1
            else:
                other_month = month - 1
                other_year = year
            if other_month < 10:
                other_month = '0' + str(other_month)
            
            liters_tank_id = self.pool.get('df.energy.transport.vehicle.liter.tank').search(self.cr, self.uid, [('month', '=', other_month), ('year', '=', other_year), ('vehicle_id', '=', v.id)])
            liters_tank = self.pool.get('df.energy.transport.vehicle.liter.tank').browse(self.cr,self.uid, liters_tank_id)
            if liters_tank != []:
                d['liters_after'] = liters_tank[0].liters
            
            #para litros en el tanque mes actual
            liters_tank_id = self.pool.get('df.energy.transport.vehicle.liter.tank').search(self.cr, self.uid, [('month', '=', month), ('year', '=', year), ('vehicle_id', '=', v.id)])
            liters_tank = self.pool.get('df.energy.transport.vehicle.liter.tank').browse(self.cr,self.uid, liters_tank_id)
            if liters_tank != []:
                d['liters'] = liters_tank[0].liters
            
            #para consumo real
            d['real_consume'] = d['consumption_liters'] - d['liters'] + d['liters_after']
            
            #para indice plan
            d['index_plan'] = v.index_consumption
            res.append(d)
        if res == []:
            res.append(d)
               
        return res
    
     
                    

report_sxw.report_sxw('report.df.fleet.consumption.index', 'df.energy.transport.routing.sheet', 'df_fleet/report/consumption_index.rml', parser=df_consumption_index, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

