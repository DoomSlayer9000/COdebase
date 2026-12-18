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

class df_expiry(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_expiry, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,
            'get_data2': self.get_data2,                           
        })
        
        
    def get_data(self, form):
        res = []
        date_start = form['date_start']
        date_end = form['date_end']
        d = {'energy_source': ''}
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('active', '=', True)])        
        energy_source = self.pool.get('df.energy.source').browse(self.cr, self.uid, energy_source_id)
        
        for p in energy_source:
            d = {'energy_source': ''}
            
            if self.pool.get('df.energy.magnetic.card').search(self.cr, self.uid, [('energy_source_id', '=', p.id), ('active', '=', True), ('dates_expiration', '>=', date_start), ('dates_expiration', '<=', date_end)], count=True) > 0:
                d['energy_source'] = p.name
                res.append(d)            
        
        if len(res) == 0:
           raise osv.except_osv(_('Warning !'), _('No data to display.'))  
       
        if res == []:
            res.append(d)
               
        return res
        
    def get_data2(self, form, energy_source):
        if energy_source == '':
            res =[]
            res.append({'magnetic_card': '', 'worker': '', 'date': '',  'balance': 0})
            return res
        
        res = []
        d = {'magnetic_card': '', 'worker': '', 'date': '',  'balance': 0}
        
        energy_source_id = self.pool.get('df.energy.source').search(self.cr, self.uid, [('name', '=', energy_source)])
        energy_source_obj = self.pool.get('df.energy.source').browse(self.cr, self.uid, energy_source_id)
        magnetic_card_id = self.pool.get('df.energy.magnetic.card').search(self.cr, self.uid, [('energy_source_id', '=', energy_source), ('active', '=', True)])
        magnetic_card = self.pool.get('df.energy.magnetic.card').browse(self.cr, self.uid, magnetic_card_id)
        
        for p in magnetic_card:
            d = {'magnetic_card': '', 'worker': '', 'date': '',  'balance': 0}
            d['magnetic_card'] = p.name
            d['worker'] = p.worker_id.name
            d['date'] = p.dates_expiration
            d['balance'] = p.current_balance
                
            res.append(d)            
       
        if res == []:
            res.append(d)
               
        return res

report_sxw.report_sxw('report.energy.magnetic.card.expiry', 'df.energy.magnetic.card', 'df_energy_magnetic_card/report/df_energy_magnetic_report_expiry.rml', parser=df_expiry, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

