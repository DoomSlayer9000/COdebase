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
import tools
from osv import fields,osv
from tools.translate import _ 

class df_plan_vs_real(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_plan_vs_real, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
            'get_data3': self.get_data3,
            'total_plan': self.total_plan,
            'get_total_plan': self.get_total_plan,
            'total_real': self.total_real,
            'get_total_real': self.get_total_real,
            'total_percent': self.total_percent,
            'get_total_percent': self.get_total_percent,
            'total_vehicle_plan': self.total_vehicle_plan,
            'get_total_vehicle_plan': self.get_total_vehicle_plan,
            'total_vehicle_real': self.total_vehicle_real,
            'get_total_vehicle_real': self.get_total_vehicle_real,
            'total_vehicle_percent': self.total_vehicle_percent,
            'get_total_vehicle_percent': self.get_total_vehicle_percent,
            
        })
        self.plan = 0.0
        self.age_plan = ''
        self.vehicle_plan = ''
        self.real = 0.0
        self.age_real = ''
        self.vehicle_real = ''
        self.percent = 0.0
        self.age_percent = ''
        self.vehicle_percent = ''
        
        #Totales por vehiculos
        self.plan_total = 0.0        
        self.vehicle_plan_total = ''
        self.real_total = 0.0        
        self.vehicle_real_total = ''
        self.percent_total = 0.0        
        self.vehicle_percent_total = ''
        
        
    
    def get_data(self, form):
        res = []
        year = form['year']
        month = form['month']
        list_type = {'name': ''} 
        
        
        dias=calendar.monthrange(year,month)[1]
        date_start = str(year) + '-' + str(month) + '-' + '01'
        date_end = str(year) + '-' + str(month) + '-' + str(dias)
        
        
        vehicle_id = self.pool.get('fleet.vehicle').search(self.cr,self.uid, [('id', '>=', '0')])
        vehicle = self.pool.get('fleet.vehicle').browse(self.cr,self.uid, vehicle_id)
            
        for d in vehicle:
            
            if self.pool.get('df.energy.transport.routing.sheet').search(self.cr, self.uid, [('delivery_date', '>=', date_start), ('delivery_date', '<=', date_end), ('vehicle_id', '=' , d.id)], count=True) > 0 or (self.pool.get('df.magnetic.card.consume.line').search(self.cr, self.uid, [('vehicle_id', '=' , d.id)], count=True) and self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)], count=True)) > 0:

                list_type = {'name': ''}
                list_type['name'] = d.name
                res.append(list_type)
              
        if res == []:
            res.append(list_type)
               
        if len(res) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display.")) 
        return res
    
    def get_data3(self, form, vehicle):
        res = []
        year = form['year']
        month = form['month']
        list_type = {'anno': ''} 
        
     
        
        dias=calendar.monthrange(year,month)[1]
        date_start = str(year) + '-' + str(month) + '-' + '01'
        date_end = str(year) + '-' + str(month) + '-' + str(dias)
        
        
        
        if self.pool.get('df.energy.transport.routing.sheet').search(self.cr, self.uid, [('delivery_date', '>=', date_start), ('delivery_date', '<=', date_end), ('vehicle_id', '=' , vehicle)], count=True) > 0 or (self.pool.get('df.magnetic.card.consume.line').search(self.cr, self.uid, [('vehicle_id', '=' , vehicle)], count=True) and self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)], count=True)) > 0:
            list_type = {'anno': ''}            
        
            list_type['anno'] = str(year)
            res.append(list_type)    
            
        else:
            raise osv.except_osv(_("Warning !"), _("No data to display.")) 
        
        if res == []:
            res.append(list_type)
               
        
        return res
        
    
    def get_data2(self, form, vehicle):
        if vehicle == '':
            res =[]
            res.append({'month': '', 'plan': 0, 'real':0, 'percent':0 })
            return res
            
        
        res = []        
        year = form['year']
        month = form['month']
        d = {'month': '', 'plan': 0, 'real':0, 'percent':0 }
        
        dias=calendar.monthrange(year,month)[1]
        date_start = str(year) + '-' + str(month) + '-' + '01'
        date_end = str(year) + '-' + str(month) + '-' + str(dias)
        
        vehicle_obj = self.pool.get('fleet.vehicle').search(self.cr, self.uid, [('name', '=', vehicle)])        
        
        d['month'] = month
        plan_id = self.pool.get('df.energy.transport.vehicle.consumption.plan').search(self.cr, self.uid, [('year', '=', year), ('month', '=', month), ('vehicle_id', '=', vehicle_obj[0])]) 
        plan = self.pool.get('df.energy.transport.vehicle.consumption.plan').browse(self.cr, self.uid, plan_id)
        
        if plan != []:
            d['plan'] = plan[0].plan
        
        consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
        
        for r in consume:
            for h in r.consume_line_id:
                if h.vehicle_id.id == vehicle_obj[0]:
                    d['real'] += h.amount
                    
        if d['plan'] != 0:
            d['percent'] = d['real']*100/d['plan']
                
        if d['plan'] != 0 or d['real'] != 0: 
            res.append(d)
                
        if res == []:
            res.append(d)
        
        if len(res) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display.")) 
        return res
        
                
    def total_plan(self, value, age, vehicle): 
        if self.age_plan == '' or self.vehicle_plan == '':
            self.age_plan = age
            self.vehicle_plan = vehicle
        if self.age_plan != age or self.vehicle_plan != vehicle:
            self.plan = 0
            self.age_plan = age
            self.vehicle_plan = vehicle
                   
        self.plan = self.plan + float(value)
             
    def get_total_plan(self):
        return self.plan
    
    def total_real(self, value, age, vehicle): 
        if self.age_real == '' or self.vehicle_real == '':
            self.age_real = age
            self.vehicle_real = vehicle
        if self.age_real != age or self.vehicle_real != vehicle:
            self.real = 0
            self.age_real = age
            self.vehicle_real = vehicle
                   
        self.real = self.real + float(value)
             
    def get_total_real(self):
        return self.real
    
    def total_percent(self, value, age, vehicle): 
        if self.age_percent == '' or self.vehicle_percent == '':
            self.age_percent = age
            self.age_percent = vehicle
        if self.age_percent != age or self.vehicle_percent != vehicle:
            self.percent = 0
            self.age_percent = age
            self.vehicle_percent = vehicle
                   
        self.percent = self.percent + float(value)
             
    def get_total_percent(self):
        return self.percent
    
    def total_vehicle_plan(self, value, vehicle): 
        if self.vehicle_plan_total == '':
            self.vehicle_plan_total = vehicle            
        if self.vehicle_plan_total != vehicle:
            self.plan_total = 0
            self.vehicle_plan_total = vehicle            
                   
        self.plan_total = self.plan_total + float(value)
             
    def get_total_vehicle_plan(self):
        return self.plan_total
    
    def total_vehicle_real(self, value, vehicle): 
        if self.vehicle_real_total == '':
            self.vehicle_real_total = vehicle            
        if self.vehicle_real_total != vehicle:
            self.real_total = 0
            self.vehicle_real_total = vehicle            
                   
        self.real_total = self.real_total + float(value)
             
    def get_total_vehicle_real(self):
        return self.real_total
    
    def total_vehicle_percent(self, value, vehicle): 
        if self.vehicle_percent_total == '':
            self.vehicle_percent_total = vehicle            
        if self.vehicle_percent_total != vehicle:
            self.percent_total = 0
            self.vehicle_percent_total = vehicle            
                   
        self.percent_total = self.percent_total + float(value)
             
    def get_total_vehicle_percent(self):
        return self.percent_total
 
                    

report_sxw.report_sxw('report.df.fleet.plan.vs.real', 'df.energy.transport.routing.sheet', 'df_fleet/report/plan_vs_real.rml', parser=df_plan_vs_real, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
