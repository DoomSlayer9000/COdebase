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

class df_fleet_delivery_control_hr(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_fleet_delivery_control_hr, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,                                  
        })
        
        
    def get_data(self, form):
        res = []
        d = {'nro': '', 'date': '', 'worker': '',  'regnno': '', 'return_date': '', 'canceled': ''}
        date_start = form['date_start']
        date_end = form['date_end']
        
        routing_sheet_id = self.pool.get('df.energy.transport.routing.sheet').search(self.cr, self.uid, [('delivery_date', '>=', date_start), ('delivery_date', '<=', date_end)])
        routing_sheet = self.pool.get('df.energy.transport.routing.sheet').browse(self.cr, self.uid, routing_sheet_id)
        
        if len(routing_sheet) == 0:
            raise osv.except_osv(_("Warning !"), _("No data to display.")) 
        
        for r in routing_sheet:
            d = {'nro': '', 'date': '', 'worker': '',  'regnno': '', 'return_date': '', 'canceled': ''}
            d['nro'] = r.name
            d['date'] = r.delivery_date
            d['worker'] = r.received_id.name
            d['regnno'] = r.vehicle_id.regnno
            d['return_date'] = r.return_date
            if r.canceled == True: 
                d['canceled'] = 'Cancelada'
            else:
                d['canceled'] = ''
            
            res.append(d)            
        
        if res == []:
            res.append(d)
        return res

        
    
report_sxw.report_sxw('report.df.fleet.delivery.control.hr', 'df.energy.transport.routing.sheet', 'df_fleet/report/df_fleet_report_delivery_control_hr.rml', parser=df_fleet_delivery_control_hr, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

