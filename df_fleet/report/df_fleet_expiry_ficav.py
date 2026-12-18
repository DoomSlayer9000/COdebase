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
from report import report_sxw
from tools.translate import _

class df_expiry_ficav(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_expiry_ficav, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,                                  
        })
        
        
    def get_data(self, form):
        
        res = []
        d = {'regnno': '', 'model': '', 'nro_ficav': '',  'date': ''}
        date_start = form['date_start']
        date_end = form['date_end']
        
        vehicle_id = self.pool.get('fleet.vehicle').search(self.cr, self.uid, [('dates_expiration_ficav', '>=', date_start), ('dates_expiration_ficav', '<=', date_end)])
        if len(vehicle_id) == 0:
            raise osv.except_osv(_("Warning !"), _("No data to display."))
        
        vehicle = self.pool.get('fleet.vehicle').browse(self.cr, self.uid, vehicle_id)
        
        
        for v in vehicle:
            d = {'regnno': '', 'model': '', 'nro_ficav': '',  'date': ''}
            d['regnno'] = v.regnno
            d['model'] = v.model
            d['nro_ficav'] = v.number_file
            d['date'] = v.dates_expiration_ficav
                
            res.append(d)            
        
        if res == []:
            res.append(d)
        
        return res
        
        

        
    
report_sxw.report_sxw('report.df.fleet.expiry.ficav', 'df.energy.transport.routing.sheet', 'df_fleet/report/df_fleet_report_expiry_ficav.rml', parser=df_expiry_ficav, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

