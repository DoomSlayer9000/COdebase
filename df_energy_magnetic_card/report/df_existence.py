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
from osv import fields,osv
from tools.translate import _
from report import report_sxw

class df_existence(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_existence, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,
            'get_data2': self.get_data2,
            'get_data3': self.get_data3,
            'total_energy_source_liters': self.total_energy_source_liters,
            'get_total_energy_source_liters': self.get_total_energy_source_liters,
            'total_energy_source_balance': self.total_energy_source_balance,
            'get_total_energy_source_balance': self.get_total_energy_source_balance,
            
            'total_currency_liters': self.total_currency_liters,
            'get_total_currency_liters': self.get_total_currency_liters,
            'total_currency_balance': self.total_currency_balance,
            'get_total_currency_balance': self.get_total_currency_balance,                
        })
        self.liters = 0.0
        self.energy_liters = ''
        self.balance = 0.0
        self.energy_balance = ''
        
        self.c_liters = 0.0
        self.currency_liters = ''
        self.c_balance = 0.0
        self.currency_balance = ''
        
        
        
        
    def get_data(self, form):
        res = []
        list_currency = {'name': ''} 
      
        currency_id = self.pool.get('res.currency').search(self.cr,self.uid, [])
       
        for t in currency_id:
            list_currency = {'name': ''}                        
            currency = self.pool.get('res.currency').browse(self.cr,self.uid, t)
            
            if (self.pool.get('df.energy.source').search(self.cr, self.uid, [('currency_id', '=', currency.id)], count = True)) != 0:
                list_currency['name'] = currency.name
                
            if list_currency['name'] != '':
                if res.count(list_currency) == 0:
                    res.append(list_currency)
        
        if len(res) == 0:
           raise osv.except_osv(_('Warning !'), _('No data to display.')) 
        
        if res == []:
            res.append(list_currency)
        return res
     
    def get_data2(self, form, currency):
        if currency == '':
            res =[]
            res.append({'energy_source': ''})
            return res
        
        res = []
        d = {'energy_source': ''}
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('currency_id', '=', currency)])        
        energy_source = self.pool.get('df.energy.source').browse(self.cr, self.uid, energy_source_id)
        
        for p in energy_source:
            d = {'energy_source': ''}
            
            if self.pool.get('df.energy.magnetic.card').search(self.cr, self.uid, [('energy_source_id', '=', p.id), ('active', '=', True)], count=True) > 0:
                d['energy_source'] = p.name
                res.append(d)            
        
        if res == []:
            res.append(d)
        return res
        
    def get_data3(self, form, energy_source):
        if energy_source == '':
            res =[]
            res.append({'magnetic_card': '', 'supplier': '', 'price': 0, 'liters': 0, 'balance': 0})
            return res
        
        res = []
        d = {'magnetic_card': '', 'supplier': '', 'price': 0, 'liters': 0, 'balance': 0}
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('name', '=', energy_source)])
        energy_source_obj = self.pool.get('df.energy.source').browse(self.cr, self.uid, energy_source_id)
        magnetic_card_id = self.pool.get('df.energy.magnetic.card').search(self.cr, self.uid, [('energy_source_id', '=', energy_source), ('active', '=', True)])
        magnetic_card = self.pool.get('df.energy.magnetic.card').browse(self.cr, self.uid, magnetic_card_id)
        
        for p in magnetic_card:
            d = {'magnetic_card': '', 'supplier': '', 'price': 0, 'liters': 0, 'balance': 0}
            d['magnetic_card'] = p.name
            d['supplier'] = p.supplier_id.name
            d['balance'] = p.current_balance
            d['price'] = energy_source_obj[0].price
            if energy_source_obj[0].price != 0:
                d['liters'] = p.current_balance/energy_source_obj[0].price
                
            res.append(d)            
       
        if res == []:
            res.append(d)
        return res
        
    
    def total_energy_source_liters(self, value, energy_source): 
        if self.energy_liters == '':
            self.energy_liters = energy_source
        if self.energy_liters != energy_source:
            self.liters = 0
            self.energy_liters = energy_source
                   
        self.liters = self.liters + float(value)
             
    def get_total_energy_source_liters(self):
        return self.liters         
    
    def total_energy_source_balance(self, value, energy_source): 
        if self.energy_balance == '':
            self.energy_balance = energy_source
        if self.energy_balance != energy_source:
            self.balance = 0
            self.energy_balance = energy_source
                   
        self.balance = self.balance + float(value)
             
    def get_total_energy_source_balance(self):
        return self.balance   
    
    def total_currency_liters(self, value, currency): 
        if self.currency_liters == '':
            self.currency_liters = currency
        if self.currency_liters != currency:
            self.c_liters = 0
            self.currency_liters = currency
                   
        self.c_liters = self.c_liters + float(value)
             
    def get_total_currency_liters(self):
        return self.c_liters         
    
    def total_currency_balance(self, value, currency): 
        if self.currency_balance == '':
            self.currency_balance = currency
        if self.currency_balance != currency:
            self.c_balance = 0
            self.currency_balance = currency
                   
        self.c_balance = self.c_balance + float(value)
             
    def get_total_currency_balance(self):
        return self.c_balance
             
        
         

   
                    

report_sxw.report_sxw('report.energy.magnetic.card.existence', 'df.energy.magnetic.card', 'df_energy_magnetic_card/report/df_energy_magnetic_report_existence.rml', parser=df_existence, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

