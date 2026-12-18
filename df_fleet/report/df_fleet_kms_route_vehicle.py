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
from osv import fields,osv
from tools.translate import _ 

class df_kms_route_vehicle(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_kms_route_vehicle, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
            'total_travel': self.total_travel,
            'get_total_travel': self.get_total_travel,
            'total_hours': self.total_hours,
            'get_total_hours': self.get_total_hours,
            'total_kms': self.total_kms,
            'get_total_kms': self.get_total_kms,
                   
            
        })
        self.travel = 0.0
        self.driver_travel = ''
        self.hours = 0.0
        self.driver_hours = ''
        self.kms = 0.0
        self.driver_kms = ''
        
    
    def get_data(self, form):
        res = []
        date_start = form['date_start']
        date_end = form['date_end']
        list_type = {'name': ''}
        
        if form['vehicle_id'] == False:        
            vehicle_id = self.pool.get('fleet.vehicle').search(self.cr,self.uid, [('id', '>=', '0')])
            vehicle = self.pool.get('fleet.vehicle').browse(self.cr,self.uid, vehicle_id)
        else:
            vehicle_id = self.pool.get('fleet.vehicle').search(self.cr,self.uid, [('id', '=', form['vehicle_id'][0])])
            vehicle = self.pool.get('fleet.vehicle').browse(self.cr,self.uid, vehicle_id)
            
            
        for d in vehicle:
            if self.pool.get('df.energy.transport.routing.sheet').search(self.cr, self.uid, [('delivery_date', '>=', date_start), ('delivery_date', '<=', date_end), ('vehicle_id', '=' , d.id)], count=True) > 0:
                list_type = {'name': ''}            
            
                list_type['name'] = d.name
                res.append(list_type)
        if res == []:
            res.append(list_type)
               
        return res
    
    def get_data2(self, form, vehicle):
        if vehicle == '':
            res =[]
            res.append({'routing_sheet': '', 'registration': '', 'date': '', 'travel':0, 'hours':0, 'kms':0 })
            return res
            
        
        res = []        
        date_start = form['date_start']
        date_end = form['date_end']
        d = {'routing_sheet': '', 'date': '', 'travel':0, 'hours':0, 'kms':0 }
        
        vehicle = self.pool.get('fleet.vehicle').search(self.cr, self.uid, [('name', '=', vehicle)])        
        
        
        routing_sheet_id = self.pool.get('df.energy.transport.routing.sheet').search(self.cr, self.uid, [('delivery_date', '>=', date_start), ('delivery_date', '<=', date_end)])
        routing_sheet = self.pool.get('df.energy.transport.routing.sheet').browse(self.cr,self.uid, routing_sheet_id)
        
        if len(routing_sheet) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display.")) 
        
        for p in routing_sheet:
            d = {'routing_sheet': '', 'date': '', 'travel':0, 'hours':0, 'kms':0 }
            if p.vehicle_id.id == vehicle[0]: 
                d['routing_sheet'] = p.name                
                d['date'] = p.delivery_date
                if p.total_travel != 0:
                    d['travel'] = p.total_travel
                if p.total_hours != 0:
                    d['hours'] = p.total_hours
                if p.total_kilometers != 0:
                    d['kms'] = p.total_kilometers            
            
            if d['routing_sheet'] != '':
                res.append(d)            
        if res != []:
            return res
        else:
            res.append({'routing_sheet': '', 'registration': '', 'date': '', 'travel':0, 'hours':0, 'kms':0 })
            return res
        
                
    def total_travel(self, value, vehicle): 
        if self.driver_travel == '':
            self.driver_travel = vehicle
        if self.driver_travel != vehicle:
            self.travel = 0
            self.driver_travel = vehicle
                   
        self.travel = self.travel + float(value)
             
    def get_total_travel(self):
        return self.travel
    
    def total_hours(self, value, vehicle): 
        if self.driver_hours == '':
            self.driver_hours = vehicle
        if self.driver_hours != vehicle:
            self.hours = 0
            self.driver_hours = vehicle
                   
        self.hours = self.hours + float(value)
             
    def get_total_hours(self):
        return self.hours
    
    def total_kms(self, value, vehicle): 
        if self.driver_kms == '':
            self.driver_kms = vehicle
        if self.driver_kms != vehicle:
            self.kms = 0
            self.driver_kms = vehicle
                   
        self.kms = self.kms + float(value)
             
    def get_total_kms(self):
        return self.kms
    
             
        
             
        
    
   
                    

report_sxw.report_sxw('report.df.fleet.kms.route.vehicle', 'df.energy.transport.routing.sheet', 'df_fleet/report/kms_route_vehicle.rml', parser=df_kms_route_vehicle, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

