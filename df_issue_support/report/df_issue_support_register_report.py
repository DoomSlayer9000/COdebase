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
from osv.osv import except_osv
from openerp.tools.translate import _

class df_issue_support_register_report(report_sxw.rml_parse):
    
    counter = 0
    totalcounter = 0
    
    _name='df.issue.support.register.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_register_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'issue_data': self.get_issue_data,
            'get_total_count':self.get_total_count,
            'get_count':self.get_count,
            'get_order_state':self.get_order_state
        })   
        
    def get_issue_data(self, form):
       
        crit_list=[] # Create an empty list to use as a filter criteria in the orm.search method
        # Fill the above list with the parameters received from the wizard 
        if form['initial_date']:
            crit_list.append(('date', '>=', form['initial_date']))
        if form['end_date']:
            crit_list.append(('date', '<=', form['end_date']))
        if form['section_id']:
            crit_list.append(('section_id', '=', form['section_id'][0]))
        if form['partner_id']:
            crit_list.append(('partner_support_id', '=', form['partner_id'][0]))    
        if form['product_id']:
            crit_list.append(('product_id', '=', form['product_id'][0])) 
        if form['company_id']:
            crit_list.append(('company_id', '=', form['company_id'][0]))
                
        ids = self.pool.get('df.issue.support').search(self.cr, self.uid, crit_list)        
        my_ids = []
        if form['state']:
            so_ids = self.pool.get('df.issue.support.service.order').search(self.cr, self.uid, [])
            for so in self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, so_ids):
                if so.issue_support_id.id in ids and so.so_result == form['state']:  
                    my_ids.append(so.issue_support_id.id)                
        else:
            my_ids=ids
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, my_ids)  
        
        if issues:
            self.total_counter=len(issues) 
            return issues
        else: 
            raise except_osv(_("""Error !"""),_('No available data to such criteria !!'))
            return 
    
     
    def get_order_state(self, state):       
        states_dict = {
            'solved': _('Solved'),
            'partially': _('Partially Solved'),
            'unsolved': _('Unsolved'),
        }
        return states_dict[state]

    def get_count(self):
        return self.counter 
    
    def get_total_count(self):
        return self.total_counter    
        
report_sxw.report_sxw('report.df.issue.support.register.report', 'df.issue.support', 'df_suite/df_issue_support/report/df_issue_support_register_report.rml', parser=df_issue_support_register_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: