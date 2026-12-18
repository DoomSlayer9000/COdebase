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

class df_planning_fuel_plan(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_planning_fuel_plan, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,
            'get_data2': self.get_data2,                           
        })
        
        
    def get_data(self, form):
        res = []
        year = form['year']
        d = {'energy_source': ''}
        
        planning_monthly_id = self.pool.get('df.energy.planning.monthly.plan').search(self.cr, self.uid, [('year', '=', year)])        
        if len(planning_monthly_id) == 0:
            raise osv.except_osv(_("Warning !"), _("No data to display."))
        
        planning_monthly = self.pool.get('df.energy.planning.monthly.plan').browse(self.cr, self.uid, planning_monthly_id)
        
        for p in planning_monthly:
            d = {'energy_source': ''}
            if res == []:
                d['energy_source'] = p.type_id.name
                res.append(d)
            else: 
                d['energy_source'] = p.type_id.name               
                if res.count(d) == 0:
                    res.append(d)
                
                
                            
        
        if res == []:
            res.append(d)
               
        return res
        
    def get_data2(self, form, energy_source):
        year = form['year']
        month = 1
        
        if energy_source == '':
            res =[]
            res.append({'activity': '', 'um': '', 'n_january': 0,  'c_january': 0, 'i_january': 0, 
                        'n_february': 0,  'c_february': 0, 'i_february': 0,
                        'n_march': 0,  'c_march': 0, 'i_march': 0,
                        'n_april': 0,  'c_april': 0, 'i_april': 0,
                        'n_may': 0,  'c_may': 0, 'i_may': 0,
                        'n_june': 0,  'c_june': 0, 'i_june': 0,
                        'n_july': 0,  'c_july': 0, 'i_july': 0,
                        'n_august': 0,  'c_august': 0, 'i_august': 0,
                        'n_september': 0,  'c_september': 0, 'i_september': 0,
                        'n_october': 0,  'c_october': 0, 'i_october': 0,
                        'n_november': 0,  'c_november': 0, 'i_november': 0,
                        'n_december': 0,  'c_december': 0, 'i_december': 0,
                        'n_total': 0,  'c_total': 0, 'i_total': 0})
            return res
        
        res = []
        
        energy_source_type_id = self.pool.get('df.energy.type').search(self.cr, self.uid, [('name', '=', energy_source)])
        energy_source_type_obj = self.pool.get('df.energy.type').browse(self.cr, self.uid, energy_source_type_id)
        planning_id = self.pool.get('df.energy.planning.monthly.plan').search(self.cr, self.uid, [('type_id', '=', energy_source_type_obj[0].id)])
        planning = self.pool.get('df.energy.planning.monthly.plan').browse(self.cr, self.uid, planning_id)
        activity = []
        for p in planning:
            if activity.count(p.activity_id) == 0:
                activity.append(p.activity_id)
            
        
        
        for a in activity:
            d = {'activity': '', 'um': '', 'n_january': 0,  'c_january': 0, 'i_january': 0, 
                        'n_february': 0,  'c_february': 0, 'i_february': 0,
                        'n_march': 0,  'c_march': 0, 'i_march': 0,
                        'n_april': 0,  'c_april': 0, 'i_april': 0,
                        'n_may': 0,  'c_may': 0, 'i_may': 0,
                        'n_june': 0,  'c_june': 0, 'i_june': 0,
                        'n_july': 0,  'c_july': 0, 'i_july': 0,
                        'n_august': 0,  'c_august': 0, 'i_august': 0,
                        'n_september': 0,  'c_september': 0, 'i_september': 0,
                        'n_october': 0,  'c_october': 0, 'i_october': 0,
                        'n_november': 0,  'c_november': 0, 'i_november': 0,
                        'n_december': 0,  'c_december': 0, 'i_december': 0,
                        'n_total': 0,  'c_total': 0, 'i_total': 0}
            
            
            d['activity'] = a.name
            d['um'] = a.um.name
            
            
            while month <= 12:
                planning_id = self.pool.get('df.energy.planning.monthly.plan').search(self.cr, self.uid, [('year', '=', year), ('month', '=', month), ('type_id', '=', energy_source_type_obj[0].id), ('activity_id', '=', a.id)])
                planning = self.pool.get('df.energy.planning.monthly.plan').browse(self.cr, self.uid, planning_id)
                if month == 1:
                    if len(planning) != 0:
                        d['n_january'] = planning[0].activity_plan
                        d['c_january'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_january'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 2:
                    if len(planning) != 0:
                        d['n_february'] = planning[0].activity_plan
                        d['c_february'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_february'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 3:
                    if len(planning) != 0:
                        d['n_march'] = planning[0].activity_plan
                        d['c_march'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_march'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 4:
                    if len(planning) != 0:
                        d['n_april'] = planning[0].activity_plan
                        d['c_april'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_april'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 5:
                    if len(planning) != 0:
                        d['n_may'] = planning[0].activity_plan
                        d['c_may'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_may'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 6:
                    if len(planning) != 0:
                        d['n_june'] = planning[0].activity_plan
                        d['c_june'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_june'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 7:
                    if len(planning) != 0:
                        d['n_july'] = planning[0].activity_plan
                        d['c_july'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_july'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 8:
                    if len(planning) != 0:
                        d['n_august'] = planning[0].activity_plan
                        d['c_august'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_august'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 9:
                    if len(planning) != 0:
                        d['n_september'] = planning[0].activity_plan
                        d['c_september'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_september'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 10:
                    if len(planning) != 0:
                        d['n_october'] = planning[0].activity_plan
                        d['c_october'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_october'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 11:
                    if len(planning) != 0:
                        d['n_november'] = planning[0].activity_plan
                        d['c_november'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_november'] = planning[0].consume_plan/planning[0].activity_plan
                elif month == 12:
                    if len(planning) != 0:
                        d['n_december'] = planning[0].activity_plan
                        d['c_december'] = planning[0].consume_plan
                        if planning[0].activity_plan != 0:
                            d['i_december'] = planning[0].consume_plan/planning[0].activity_plan
                month +=1
                
            
            d['n_total'] = d['n_january'] + d['n_february']+ d['n_march'] + d['n_april'] + d['n_may'] + d['n_june'] + d['n_july'] + d['n_august'] + d['n_september'] + d['n_october'] + d['n_november'] + d['n_december']
            d['c_total'] = d['c_january'] + d['c_february']+ d['c_march'] + d['c_april'] + d['c_may'] + d['c_june'] + d['c_july'] + d['c_august'] + d['c_september'] + d['c_october'] + d['c_november'] + d['c_december']
            if  d['c_total'] !=0:
                d['i_total'] = d['n_total'] / d['c_total']
            
            res.append(d)            
        if res:
            return res

report_sxw.report_sxw('report.df.planning.report.fuel.plan', 'df.energy.planning.monthly.plan', 'df_energy_planning/report/df_planning_report_fuel_plan.rml', parser=df_planning_fuel_plan, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

