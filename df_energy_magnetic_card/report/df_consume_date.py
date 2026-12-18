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

class df_consume_date(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_consume_date, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
            'get_data3': self.get_data3,
            
            
            'total_consume': self.total_consume,
            'get_total_consume': self.get_total_consume,
            'total_amount': self.total_amount,
            'get_total_amount': self.get_total_amount,
            'total_total_consume': self.total_total_consume,
            'get_total_total_consume': self.get_total_total_consume,
            'total_total_amount': self.total_total_amount,
            'get_total_total_amount': self.get_total_total_amount,           
            
        })
        self.consume = 0.0
        self.year_consume = ''
        self.energy_consume = ''
        self.amount = 0.0
        self.year_amount = ''
        self.energy_amount = ''        
        self.energy_total_consume = ''
        self.total_consume = 0.0
        self.energy_total_amount = ''
        self.total_amount = 0.0
      
    
    def get_data(self, form, company): 
        res = []
        date_start = form['date_start']
        date_end = form['date_end']
        list_type = {'name': ''}
        
        type_energy_id = self.pool.get('df.energy.type').search(self.cr,self.uid, [('id', '>=', '0')])
        
        consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
        
        if len(consume_id) == 0:
           raise osv.except_osv(_('Warning !'), _('No data to display.')) 
        
        for t in type_energy_id:
            list_type = {'name': ''}
            energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('type_id', '=', t)])
            energy_source = self.pool.get('df.energy.source').browse(self.cr,self.uid, energy_source_id)
            
            for p in energy_source:
                d = {'energy_source': '', 'consume': 0, 'amount': 0}
                d['energy_source'] = p.name
                for c in consume:
                    change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', c.date), ('magnetic_card_id', '=', c.magnetic_card_id.id)])
                    change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                    if change[-1].energy_source_id.id == p.id:
                        for line in c.consume_line_id:                
                            d['amount'] += line.amount
                d['consume'] = round((d['amount']/p.price),2)
                if d['amount'] != 0:
                    list_type['name'] = p.type_id.name
                    res.append(list_type)
                    break
        
        if res == []:
            res.append(list_type)
               
        return res
    
    def get_data3(self, form):
        res = []
        date_start = form['date_start']
        date_end = form['date_end']
        list_type = {'year' : ''}
        
        type_energy_id = self.pool.get('df.energy.type').search(self.cr,self.uid, [('id', '>=', '0')])
        
        consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
        
        for c in consume:
            list_type = {'year' : ''}
            date = c.date
            date_year = date[0:4]
            if res == []:
                list_type['year'] = date_year
                res.append(list_type)
            else:                        
                for r in res:
                    if r['year'] != date_year:
                        list_type['year'] = date_year
                        res.append(list_type)
                    
       
        
        #ordenando lista de diccionarios
        if res != []: 
            criteria = ['2012', '2013', '2014', '2015', '2016']
            res.sort(key=lambda x: criteria.index(x['year']))

        if res == []:
            res.append(list_type)
                   
        return res
    
    def get_data2(self, form, type_energy, year):
        if type_energy == '':
            res =[]
            res.append({'month': '', 'energy_source': '', 'consume': 0, 'amount': 0})
            return res
            
        
        res = []        
        date_start = form['date_start']
        date_end = form['date_end']
        d = {'month': '', 'energy_source': '', 'consume': 0, 'amount': 0}
        
        energy_type = self.pool.get('df.energy.type').search(self.cr, self.uid, [('name', '=', type_energy)])        
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('type_id', '=', energy_type[0])])
        energy_source = self.pool.get('df.energy.source').browse(self.cr,self.uid, energy_source_id)
        
        
        
        while (datetime.datetime.strptime(date_start, '%Y-%m-%d')) <= (datetime.datetime.strptime(date_end, '%Y-%m-%d')):
            dates = datetime.datetime.strptime(date_start, '%Y-%m-%d')
            datee = datetime.datetime.strptime(date_end, '%Y-%m-%d')            
            month = str(dates)[5:7]
            age = str(dates)[0:4]
            day = str(dates)[8:10]
            dias=calendar.monthrange(int(age),int(month))[1]
            date_inic_month = str(age) + '-' + str(month) + '-' + str(day)
            date_end_month = str(age) + '-' + str(month) + '-' + str(dias)
            
            for p in energy_source:
                d = {'month': '', 'energy_source': '', 'consume': 0, 'amount': 0}
                d['energy_source'] = p.name
                d['month'] = month
            
            
                consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_inic_month), ('date', '<=', date_end_month)])
                consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
            
            
                for c in consume:              
                    change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', c.date), ('magnetic_card_id', '=', c.magnetic_card_id.id)])
                    change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                    if change[-1].energy_source_id.id == p.id:
                        for line in c.consume_line_id:                
                            d['amount'] += line.amount
                    d['consume'] = round((d['amount']/p.price),2)
            
                if d['amount'] != 0 and date_inic_month[0:4] == year:
                    res.append(d)
            
            #adelantando un mes completo
            month = int(date_start[5:7])
            age = int(date_start[0:4])
            if month == 12:
                month = 01
                age += 1
            else:
                month +=1
            if month<10:
                month = '0'+str(month)
                age = str(age)
            else:
                month = str(month)
                age = str(age)
            date_start = age+'-'+month+'-01'        
                
                   
        if res == []:
            res.append(d)                    
        
        return res
                
    def total_consume(self, value, year, energy): 
        if self.year_consume == '':
            self.year_consume = year
        if self.year_consume != year:
            self.consume = 0
            self.year_consume = year 
        if self.energy_consume != energy:
            self.consume = 0
            self.energy_consume = energy
        self.consume = self.consume + float(value)
             
    def get_total_consume(self):
        return self.consume         
        
    def total_amount(self, value, year, energy): 
        if self.year_amount == '':
            self.year_amount = year
        if self.year_amount != year:
            self.amount = 0
            self.year_amount = year
        if self.energy_amount != energy:
            self.amount = 0
            self.energy_amount = energy
        self.amount = self.amount + float(value)
                
    def get_total_amount(self):
        return self.amount         
        
    def total_total_consume(self, value, energy): 
        if self.energy_total_consume == '':
            self.energy_total_consume = energy
        if self.energy_total_consume != energy:
            self.total_consume = 0
            self.energy_total_consume = energy                   
        self.total_consume = self.total_consume + float(value)
                
    def get_total_total_consume(self):
        return self.total_consume         
   
    def total_total_amount(self, value, energy): 
        if self.energy_total_amount == '':
            self.energy_total_amount = energy
        if self.energy_total_amount != energy:
            self.total_amount = 0
            self.energy_total_amount = energy                   
        self.total_amount = self.total_amount + float(value)
                
    def get_total_total_amount(self):
        return self.total_amount         
   
                    

report_sxw.report_sxw('report.energy.magnetic.card.consume.date', 'df.energy.magnetic.card', 'df_energy_magnetic_card/report/consume_date.rml', parser=df_consume_date, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: