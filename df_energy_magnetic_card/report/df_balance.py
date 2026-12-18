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

class df_balance(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_balance, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,
            'get_data2': self.get_data2,
            #inicial
            'total_i_consume': self.total_i_consume,
            'get_total_i_consume': self.get_total_i_consume,
            'total_i_amount': self.total_i_amount,
            'get_total_i_amount': self.get_total_i_amount,
            #carga
            'total_l_consume': self.total_l_consume,
            'get_total_l_consume': self.get_total_l_consume,
            'total_l_amount': self.total_l_amount,
            'get_total_l_amount': self.get_total_l_amount,
            #consumo
            'total_c_consume': self.total_c_consume,
            'get_total_c_consume': self.get_total_c_consume,
            'total_c_amount': self.total_c_amount,
            'get_total_c_amount': self.get_total_c_amount,
            #ajuste/transferencia
            'total_at_consume': self.total_at_consume,
            'get_total_at_consume': self.get_total_at_consume,
            'total_at_amount': self.total_at_amount,
            'get_total_at_amount': self.get_total_at_amount,
            #cambio portador(-)
            'total_cpm_consume': self.total_cpm_consume,
            'get_total_cpm_consume': self.get_total_cpm_consume,
            'total_cpm_amount': self.total_cpm_amount,
            'get_total_cpm_amount': self.get_total_cpm_amount,
            #cambio portador(+)
            'total_cpma_consume': self.total_cpma_consume,
            'get_total_cpma_consume': self.get_total_cpma_consume,
            'total_cpma_amount': self.total_cpma_amount,
            'get_total_cpma_amount': self.get_total_cpma_amount,
            #saldo final
            'total_sf_consume': self.total_sf_consume,
            'get_total_sf_consume': self.get_total_sf_consume,
            'total_sf_amount': self.total_sf_amount,
            'get_total_sf_amount': self.get_total_sf_amount,
               
        })
        
        
        #inicial
        self.i_currency = ''
        self.i_currency2 = ''        
        self.i_consume = 0.0
        self.i_amount = 0.0
        #carga
        self.l_currency = '' 
        self.l_currency2 = ''
        self.l_consume = 0.0
        self.l_amount = 0.0
        #consumo
        self.c_currency = '' 
        self.c_currency2 = '' 
        self.c_consume = 0.0
        self.c_amount = 0.0
        #ajuste/transferencia
        self.at_currency = '' 
        self.at_currency2 = ''
        self.at_consume = 0.0
        self.at_amount = 0.0
        #cambio portador(-)
        self.cpm_currency = ''
        self.cpm_currency2 = '' 
        self.cpm_consume = 0.0
        self.cpm_amount = 0.0
        #cambio portador(+)
        self.cpma_currency = ''
        self.cpma_currency2 = '' 
        self.cpma_consume = 0.0
        self.cpma_amount = 0.0
        #saldo final
        self.sf_currency = ''
        self.sf_currency2 = '' 
        self.sf_consume = 0.0
        self.sf_amount = 0.0
        
        
    def get_data(self, form):
        res = []
        date_start = form['date_start']
        date_end = form['date_end']
        list_currency = {'name': ''}    
        
        currency_id = self.pool.get('res.currency').search(self.cr,self.uid, [])
       
        for t in currency_id:
            list_currency = {'name': ''}                        
            currency = self.pool.get('res.currency').browse(self.cr,self.uid, t)
            
            if (self.pool.get('df.energy.source').search(self.cr, self.uid, [('currency_id', '=', currency.id)], count = True)) != 0:
                list_currency['name'] = currency.name
                #res.append(list_currency)                                       
            
            if list_currency['name'] != '':
                if res.count(list_currency) == 0:
                    res.append(list_currency)
        
        if res==[]:
            res.append(list_currency)
        
        return res
     
    def get_data2(self, form, currency):
        if currency == '':
            res =[]
            res.append({'energy_source': '', 'i_consume': 0, 'i_amount': 0, 'l_consume': 0, 'l_amount': 0, 'c_consume': 0, 'c_amount': 0, 'at_consume': 0, 'at_amount': 0, 'cpm_consume': 0, 'cpm_amount': 0, 'cpma_consume': 0, 'cpma_amount': 0, 'sf_consume': 0, 'sf_amount': 0})
            return res
        
        res = []        
        date_start = form['date_start']
        date_end = form['date_end']        
        dicc = {}
        d = {'energy_source': '', 'i_consume': 0, 'i_amount': 0, 'l_consume': 0, 'l_amount': 0, 'c_consume': 0, 'c_amount': 0, 'at_consume': 0, 'at_amount': 0, 'cpm_consume': 0, 'cpm_amount': 0, 'cpma_consume': 0, 'cpma_amount': 0, 'sf_consume': 0, 'sf_amount': 0}
        #age = date[0:4]
        #month = date[5:7]
        
        #date_start = age+'-'+month+'-01' 
        #date_end = age+'-'+month+'-31'               
        
        currency_id = self.pool.get('res.currency').search(self.cr, self.uid, [('name', '=', currency)])
        currency = self.pool.get('res.currency').browse(self.cr, self.uid, currency_id)        
        
        card_id = self.pool.get('df.magnetic.card').search(self.cr, self.uid, [])
        cards = self.pool.get('df.magnetic.card').browse(self.cr, self.uid, card_id)
        
        load_id = self.pool.get('df.magnetic.card.load').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        loads = self.pool.get('df.magnetic.card.load').browse(self.cr, self.uid, load_id)
        
        consume_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        consumes = self.pool.get('df.magnetic.card.consume').browse(self.cr,self.uid, consume_id)
        
        tranfer_id = self.pool.get('df.magnetic.card.transfer.dependence').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        tranfers = self.pool.get('df.magnetic.card.transfer.dependence').browse(self.cr,self.uid, tranfer_id)
        
        adjust_id = self.pool.get('df.magnetic.card.adjustment.amount').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        adjusts = self.pool.get('df.magnetic.card.adjustment.amount').browse(self.cr,self.uid, adjust_id)
        
        transfer_amount_id = self.pool.get('df.magnetic.card.transfer.amount').search(self.cr, self.uid, [('date', '>=', date_start), ('date', '<=', date_end)])
        transfer_amount = self.pool.get('df.magnetic.card.transfer.amount').browse(self.cr,self.uid, transfer_amount_id)
        
        change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '>=', date_start),('date', '<=', date_end)])
        changes = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('id', '>=', '0'), ('currency_id', '=', currency[0].id)])
        energy_sources = self.pool.get('df.energy.source').browse(self.cr,self.uid, energy_source_id)
        
        for p in energy_sources:
            d = {'energy_source': '', 'i_consume': 0, 'i_amount': 0, 'l_consume': 0, 'l_amount': 0, 'c_consume': 0, 'c_amount': 0, 'at_consume': 0, 'at_amount': 0, 'cpm_consume': 0, 'cpm_amount': 0, 'cpma_consume': 0, 'cpma_amount': 0, 'sf_consume': 0, 'sf_amount': 0}
            d['energy_source'] = p.name
            
            #para el saldo incial
            for card in cards:
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', date_start), ('magnetic_card_id', '=', card.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    initial_balance = card.initial_balance
                    
                    load_initial_id = self.pool.get('df.magnetic.card.load').search(self.cr, self.uid, [('date', '<', change[-1].date), ('magnetic_card_id', '=', card.id)])
                    loads_initial = self.pool.get('df.magnetic.card.load').browse(self.cr, self.uid, load_initial_id)
                    for load in loads_initial:
                        initial_balance += load.amount
                    consume_initial_id = self.pool.get('df.magnetic.card.consume').search(self.cr, self.uid, [('date', '<', change[-1].date), ('magnetic_card_id', '=', card.id)])
                    consumes_initial = self.pool.get('df.magnetic.card.consume').browse(self.cr, self.uid, consume_initial_id)
                    for consume in consumes_initial:
                        for v in consume.consume_line_id:
                            initial_balance -= v.amount
                    transfer_initial_id = self.pool.get('df.magnetic.card.transfer.dependence').search(self.cr, self.uid, [('date', '<', change[-1].date), ('magnetic_card_id', '=', card.id)])
                    transfers_initial = self.pool.get('df.magnetic.card.transfer.dependence').browse(self.cr, self.uid, transfer_initial_id)
                    for transfer in transfers_initial:
                        initial_balance -= transfer.amount_sent
                        initial_balance += transfer.amount_received
                    transfer_amount_origin_initial_id = self.pool.get('df.magnetic.card.transfer.amount').search(self.cr, self.uid, [('date', '<', change[-1].date), ('origin_magnetic_card_id', '=', card.id)])
                    transfer_amount_origin_initial = self.pool.get('df.magnetic.card.transfer.amount').browse(self.cr, self.uid, transfer_amount_origin_initial_id)
                    for transfer_amount in transfer_amount_origin_initial:
                        initial_balance -= transfer_amount.amount
                    transfer_amount_destiny_initial_id = self.pool.get('df.magnetic.card.transfer.amount').search(self.cr, self.uid, [('date', '<', change[-1].date), ('destiny_magnetic_card_id', '=', card.id)])
                    transfer_amount_destiny_initial = self.pool.get('df.magnetic.card.transfer.amount').browse(self.cr, self.uid, transfer_amount_destiny_initial_id)
                    for transfer_amount in transfer_amount_destiny_initial:
                        initial_balance += transfer_amount.amount
                    adjust_initial_id = self.pool.get('df.magnetic.card.adjustment.amount').search(self.cr, self.uid, [('date', '<', change[-1].date), ('magnetic_card_id', '=', card.id)])
                    adjusts_initial = self.pool.get('df.magnetic.card.adjustment.amount').browse(self.cr, self.uid, adjust_initial_id)
                    for adjust in adjusts_initial:
                        initial_balance -= adjust.lower_amount
                        initial_balance += adjust.increasing_amount
                    
                    d['i_amount'] += initial_balance
            #fin..........................................................................    
            
            
            #para las cargas por portadores 
            for load in loads:
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', load.date), ('magnetic_card_id', '=', load.magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    d['l_amount'] += load.amount
            
            #fin.......
            
            #para los consumos por portadores 
            for consume in consumes:
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', consume.date), ('magnetic_card_id', '=', consume.magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    for line in consume.consume_line_id:
                        d['c_amount'] += line.amount
            
            #fin.......
            
            #para las tranferencias de dependencias, de saldo y ajuste 
            for tranfer in tranfers:
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', tranfer.date), ('magnetic_card_id', '=', tranfer.magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    d['at_amount'] -= tranfer.amount_sent
                    d['at_amount'] += tranfer.amount_received
            for transfer in transfer_amount:#transfer amount origin
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', transfer.date), ('magnetic_card_id', '=', transfer.origin_magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    d['at_amount'] -= transfer.amount
            for transfer in transfer_amount:#transfer amount destiny
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', transfer.date), ('magnetic_card_id', '=', transfer.destiny_magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    d['at_amount'] += transfer.amount
            for adjust in adjusts:
                change_id = self.pool.get('df.energy.card.change.energy').search(self.cr, self.uid, [('date', '<=', adjust.date), ('magnetic_card_id', '=', adjust.magnetic_card_id.id)])
                change = self.pool.get('df.energy.card.change.energy').browse(self.cr,self.uid, change_id)
                if change[-1].energy_source_id.id == p.id:
                    d['at_amount'] -= adjust.lower_amount
                    d['at_amount'] += adjust.increasing_amount            
            #fin................................
            
            #para cambio de portadores
            for a in dicc.items():
                if a[0] == p.id:
                    d['cpma_amount'] += a[1]
            
            for c in changes:
                if int(c.old_energy_source) == p.id:
                    d['cpm_amount'] += c.magnetic_card_id.current_balance
                    dicc[c.energy_source_id.id] = d['cpm_amount']                   
                    break 
            #fin....................................
            d['sf_amount'] += d['i_amount'] + d['l_amount'] - d['c_amount'] + d['at_amount'] - d['cpm_amount'] + d['cpma_amount']
            
            #calculando unidades fisicas
            d['i_consume'] = round((d['i_amount']/p.price),2)
            d['l_consume'] = round((d['l_amount']/p.price),2)
            d['c_consume'] = round((d['c_amount']/p.price),2)
            d['at_consume'] = round((d['at_amount']/p.price),2)
            d['cpm_consume'] = round((d['cpm_amount']/p.price),2)
            d['cpma_consume'] = round((d['cpma_amount']/p.price),2)
            d['sf_consume'] = round((d['sf_amount']/p.price),2)
            #fin.................................................
            
            
            
            if d['l_amount'] !=0 or d['c_amount'] !=0 or d['i_amount'] !=0 or d['at_amount'] !=0 or d['cpm_amount'] !=0 or d['cpma_amount'] !=0 or d['sf_amount'] !=0:
                res.append(d)            
        
        if res==[]:
            res.append(d)
        
        return res  
    
    #datos para el saldo inicial
    def total_i_consume(self, value, currency):
        if self.i_currency == '':
            self.i_currency = currency
        if self.i_currency != currency:
            self.i_consume = 0.00
            self.i_currency = currency
                             
        self.i_consume = self.i_consume + float(value)
             
    def get_total_i_consume(self):
        return self.i_consume 
    
    def total_i_amount(self, value, currency):
        if self.i_currency2 == '':
            self.i_currency2 = currency
        if self.i_currency2 != currency:
            self.i_amount = 0.00
            self.i_currency2 = currency
                              
        self.i_amount = self.i_amount + float(value)
             
    def get_total_i_amount(self):
        return self.i_amount
    #fin
    
    #datos para la carga
    def total_l_consume(self, value, currency):
        if self.l_currency == '':
            self.l_currency = currency
        if self.l_currency != currency:
            self.l_consume = 0.00
            self.l_currency = currency                  
        self.l_consume = self.l_consume + float(value)
             
    def get_total_l_consume(self):
        return self.l_consume 
    
    def total_l_amount(self, value, currency):
        if self.l_currency2 == '':
            self.l_currency2 = currency
        if self.l_currency2 != currency:
            self.l_amount = 0.00
            self.l_currency2 = currency                   
        self.l_amount = self.l_amount + float(value)
             
    def get_total_l_amount(self):
        return self.l_amount
    #fin
    
    #datos para el consumo
    def total_c_consume(self, value, currency):
        if self.c_currency == '':
            self.c_currency = currency
        if self.c_currency != currency:
            self.c_consume = 0.00
            self.c_currency = currency                   
        self.c_consume = self.c_consume + float(value)
             
    def get_total_c_consume(self):
        return self.c_consume 
    
    def total_c_amount(self, value, currency):
        if self.c_currency2 == '':
            self.c_currency2 = currency
        if self.c_currency2 != currency:
            self.c_amount = 0.00
            self.c_currency2 = currency                   
        self.c_amount = self.c_amount + float(value)
             
    def get_total_c_amount(self):
        return self.c_amount
    #fin
    
    #datos para ajuste/transferencia
    def total_at_consume(self, value, currency):
        if self.at_currency == '':
            self.at_currency = currency
        if self.at_currency != currency:
            self.at_consume = 0.00
            self.at_currency = currency                   
        self.at_consume = self.at_consume + float(value)
             
    def get_total_at_consume(self):
        return self.at_consume 
    
    def total_at_amount(self, value, currency):
        if self.at_currency2 == '':
            self.at_currency2 = currency
        if self.at_currency2 != currency:
            self.at_amount = 0.00
            self.at_currency2 = currency                   
        self.at_amount = self.at_amount + float(value)
             
    def get_total_at_amount(self):
        return self.at_amount
    #fin
    
    #datos para cambio portador(-)
    def total_cpm_consume(self, value, currency):
        if self.cpm_currency == '':
            self.cpm_currency = currency
        if self.cpm_currency != currency:
            self.cpm_consume = 0.00
            self.cpm_currency = currency                   
        self.cpm_consume = self.cpm_consume + float(value)
             
    def get_total_cpm_consume(self):
        return self.cpm_consume 
    
    def total_cpm_amount(self, value, currency):
        if self.cpm_currency2 == '':
            self.cpm_currency2 = currency
        if self.cpm_currency2 != currency:
            self.cpm_amount = 0.00
            self.cpm_currency2 = currency                   
        self.cpm_amount = self.cpm_amount + float(value)
             
    def get_total_cpm_amount(self):
        return self.cpm_amount
    #fin
    
    #datos para cambio portador(+)
    def total_cpma_consume(self, value, currency): 
        if self.cpma_currency == '':
            self.cpma_currency = currency
        if self.cpma_currency != currency:
            self.cpma_consume = 0.00
            self.cpma_currency = currency                  
        self.cpma_consume = self.cpma_consume + float(value)
             
    def get_total_cpma_consume(self):
        return self.cpma_consume 
    
    def total_cpma_amount(self, value, currency): 
        if self.cpma_currency2 == '':
            self.cpma_currency2 = currency
        if self.cpma_currency2 != currency:
            self.cpma_amount = 0.00
            self.cpma_currency2 = currency               
        self.cpma_amount = self.cpma_amount + float(value)
             
    def get_total_cpma_amount(self):
        return self.cpma_amount
    #fin
    
    #datos para cambio portador(-)
    def total_sf_consume(self, value, currency): 
        if self.sf_currency == '':
            self.sf_currency = currency
        if self.sf_currency != currency:
            self.sf_consume = 0.00
            self.sf_currency = currency                  
        self.sf_consume = self.sf_consume + float(value)
             
    def get_total_sf_consume(self):
        return self.sf_consume 
    
    def total_sf_amount(self, value, currency):
        if self.sf_currency2 == '':
            self.sf_currency2 = currency
        if self.sf_currency2 != currency:
            self.sf_amount = 0.00
            self.sf_currency2 = currency                  
        self.sf_amount = self.sf_amount + float(value)
             
    def get_total_sf_amount(self):
        return self.sf_amount
    #fin
 
    
report_sxw.report_sxw('report.energy.magnetic.card.balance', 'df.energy.magnetic.card', 'df_energy_magnetic_card/report/balance.rml', parser=df_balance, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

