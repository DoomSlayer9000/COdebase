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
import tools
from osv import fields,osv
from tools.translate import _

from report import report_sxw

class df_consume_activity(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_consume_activity, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,
            'get_data2': self.get_data2,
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
        self.energy_consume = ''
        self.amount = 0.0
        self.energy_amount = ''
        self.total_consume = 0.0
        self.total_amount = 0.0
        
    def get_data(self, form):
        res = []
        date_start = form['date_start']
        date_end = form['date_end']
        list_activity = {'name': ''}
        
        activity_id = self.pool.get('df.energy.activities.company').search(self.cr,self.uid, [('id', '>=', '0')])
        
        consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
        
        if len(consume_id) == 0:
           raise osv.except_osv(_('Warning !'), _('No data to display.')) 
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('id', '>=', '0')])
        energy_source = self.pool.get('df.energy.source').browse(self.cr,self.uid, energy_source_id)
            
        for t in activity_id:
            list_activity = {'name': ''}                        
            for p in energy_source:
                d = {'energy_source': '', 'consume': 0, 'amount': 0}
                d['energy_source'] = p.name
            
                for c in consume:
                    change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', c.date), ('magnetic_card_id', '=', c.magnetic_card_id.id)])
                    change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                    if change[-1].energy_source_id.id == p.id:
                        for line in c.consume_line_id:
                            if line.activity_id.id == t:                
                                activity = self.pool.get('df.energy.activities.company').browse(self.cr,self.uid, t)
                                list_activity['name'] = activity.name
                                if not list_activity in res:
                                    res.append(list_activity)
                                break                    
        if res == []:
            res.append(list_activity)
               
        return res
     
    def get_data2(self, form, activity):
        if activity == '':
            res =[]
            res.append({'energy_source': '', 'consume': 0, 'amount': 0})
            return res
        
        res = []        
        date_start = form['date_start']
        date_end = form['date_end']
        d = {'energy_source': '', 'consume': 0, 'amount': 0}
        
        activity_obj = self.pool.get('df.energy.activities.company').search(self.cr, self.uid, [('name', '=', activity)])        
        
        consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        consume = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('id', '>=', '0')])
        energy_source = self.pool.get('df.energy.source').browse(self.cr,self.uid, energy_source_id)
        
        for p in energy_source:
            d = {'energy_source': '', 'consume': 0, 'amount': 0}
            d['energy_source'] = p.name
            for c in consume:               
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', c.date), ('magnetic_card_id', '=', c.magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                
                if change[-1].energy_source_id.id == p.id:
                    for line in c.consume_line_id:
                        if line.activity_id.name == activity:                 
                            d['amount'] += line.amount
            d['consume'] = round((d['amount']/p.price),2)
            
            if d['amount'] != 0:
                res.append(d)            
        
        if res == []:
            res.append(d)
        
        return res  
    
    def total_consume(self, value, activity): 
        if self.energy_consume == '':
            self.energy_consume = activity
        if self.energy_consume != activity:
            self.consume = 0
            self.energy_consume = activity
                   
        self.consume = self.consume + float(value)
             
    def get_total_consume(self):
        return self.consume         
        
    def total_amount(self, value, activity): 
        if self.energy_amount == '':
            self.energy_amount = activity
        if self.energy_amount != activity:
            self.amount = 0
            self.energy_amount = activity
                   
        self.amount = self.amount + float(value)
                
    def get_total_amount(self):
        return self.amount         
        
    def total_total_consume(self, value): 
        self.total_consume = self.total_consume + float(value)
                
    def get_total_total_consume(self):
        return self.total_consume         
   
    def total_total_amount(self, value): 
        self.total_amount = self.total_amount + float(value)
                
    def get_total_total_amount(self):
        return self.total_amount         

   
                    

report_sxw.report_sxw('report.energy.magnetic.card.consume.activity', 'df.energy.magnetic.card', 'df_energy_magnetic_card/report/consume_activity.rml', parser=df_consume_activity, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

