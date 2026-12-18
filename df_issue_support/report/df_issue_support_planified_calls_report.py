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

class df_issue_support_planified_calls_report(report_sxw.rml_parse):
    
    counter = 0
    totalcounter = 0
    
    _name='df.issue.support.planified.calls.report'
    
    def __init__(self, cr, uid, name, context=None):
       
        super(df_issue_support_planified_calls_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_implied_companies':self.get_implied_companies,            
            'get_data': self.get_data,
            'get_company':self.get_company,
            'get_total_count':self.get_total_count,
            'inc_count':self.inc_count,
            'get_count':self.get_count
        })
                    
    def get_implied_companies(self,form):
        
        implied_companies_ids =[]
        initial_date_param = form['initial_date']
        end_date_param = form['end_date'] 
        if form['company_id']:
            
            phone_calls_id = self.pool.get('df.issue.phonecalls.planned').search(self.cr, self.uid, [('date', '>=', initial_date_param), 
                                                                                     ('date', '<=', end_date_param), 
                                                                                     ('company_id', '=', form['company_id'][0])])   
        else:         
            phone_calls_id = self.pool.get('df.issue.phonecalls.planned').search(self.cr, self.uid, [('date', '>=', initial_date_param),('date', '<=', end_date_param)]) 
        
        phone_calls = self.pool.get('df.issue.phonecalls.planned').browse(self.cr, self.uid, phone_calls_id)    
        for call in phone_calls:
            if call.company_id not in implied_companies_ids: 
                implied_companies_ids.append(call.company_id)
        
        implied_companies =  self.pool.get('res.company').browse(self.cr, self.uid, implied_companies_ids)   
        return implied_companies                                                                        
    
    def get_data(self, form, param):        
        
        self.reset_count() 
        initial_date_param = form['initial_date']
        end_date_param = form['end_date'] 
        
        phone_calls_id = self.pool.get('df.issue.phonecalls.planned').search(self.cr, self.uid, [('date', '>=', initial_date_param), 
                                                                                     ('date', '<=', end_date_param), 
                                                                                     ('company_id', '=', param)])   
               
        row_data = {}
        phone_calls = self.pool.get('df.issue.phonecalls.planned').browse(self.cr, self.uid, phone_calls_id)     
        for phone_call in phone_calls:
            if phone_call.partner_id.name not in row_data:   
                dict = {'planned':0, 'done':0, 'name':phone_call.partner_id.name}             
                row_data[phone_call.partner_id.name] = dict
            row_data[phone_call.partner_id.name]['planned'] += 1;
            if phone_call.state == 'done':
                row_data[phone_call.partner_id.name]['done'] += 1;             
        
        temp = []
        for key, value in row_data.iteritems():            
            temp.append(value)                  
       
        if temp: 
            return temp
        else: 
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return 
    
    def get_company(self, form):         
        
        if form['company_id']:
            return _("Company: ") + form['company_id'][1]
        else:        
            return "" 
     
    def inc_count(self):
        self.counter = self.counter + 1  
        self.totalcounter = self.totalcounter + 1   

    def get_count(self):
        return self.counter
                    
    def reset_count(self):
        self.counter = 0
    
    def get_total_count(self):
        return self.totalcounter    
            
report_sxw.report_sxw('report.df.issue.support.planified.calls.report', 'df.issue.support', 'df_suite/df_issue_support/report/df_issue_support_planified_calls_report.rml', parser=df_issue_support_planified_calls_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

