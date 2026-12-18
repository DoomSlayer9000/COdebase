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
from datetime import datetime
from osv.osv import except_osv
from openerp.tools.translate import _

class df_issue_support_avg_times_report(report_sxw.rml_parse):
    
    response_time = 0
    solution_time = 0
    close_time = 0
    totaltimes = 0
    counter = 0
    totalcounter = 0
    
    _name='df.issue.support.avg.times.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_avg_times_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,            
            'issue_data': self.get_issue_data,
            'get_result_time':self.get_result_time,
            'get_all_medium':self.get_all_medium,
            'get_company_data':self.get_company_data,
            'get_section_data':self.get_section_data,
            'get_product_data':self.get_product_data,
            'get_responsible_data':self.get_responsible_data,
            'inc_time':self.inc_time,
            'get_response_time_medium':self.get_response_time_medium,
            'get_solution_time_medium':self.get_solution_time_medium,
            'get_close_time_medium':self.get_close_time_medium
        })
        
    def get_company_data(self, form):
        to_return = _("Company: ") + "-"              
        if form['company_id']:
            to_return = _("Company: ") + form['company_id'][1] + "\n"              
        return to_return 
    
    def get_section_data(self, form):
        to_return = _("Department: ") + "-"
        if form['section_id']:
            to_return = _("Department: ") + form['section_id'][1] + "\n"             
        return to_return 
    
    def get_product_data(self, form):
        to_return = _("Product: ") + "-"
        if form['product_id']:
            to_return = _("Product: ") + form['product_id'][1] + "\n"
        return to_return
    
    def get_responsible_data(self, form):
        to_return = _("Responsible: ") + "-"  
        if form['responsible_id']:
            to_return = _("Responsible: ") + form['responsible_id'][1] + "\n" 
        return to_return
    
    def get_issue_data(self, form):       
        self.reset_time() 
        
        crit_list=[] # Create an empty list to use as a filter criteria in the orm.search method
        # Fill the above list with the parameters received from the wizard 
        if form['initial_date']:
            crit_list.append(('solution_date', '>=', form['initial_date']))
        if form['end_date']:
            crit_list.append(('solution_date', '<=', form['end_date']))
        if form['section_id']:
            crit_list.append(('section_id', '=', form['section_id'][0]))         
        if form['product_id']:
            crit_list.append(('product_id', '=', form['product_id'][0])) 
        if form['company_id']:
            crit_list.append(('company_id', '=', form['company_id'][0]))
        
        crit_list.append(('state', '=', 'done'))
         
        issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, crit_list)        
        issues_by_res = []
        
        if form['responsible_id']:       
            for issue_id in issues_id:            
                order_id = self.pool.get('df.issue.support.service.order').search(self.cr, 
                                        self.uid, [('issue_support_id', '=', issue_id)])        
                orders = self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, order_id)
                for order in orders: 
                    if order.responsible_employee_id.id == form['responsible_id'][0]:
                        issues_by_res.append(issue_id)
        else:
            issues_by_res = issues_id
                      
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_by_res)    
        if issues: 
            return issues
        else: 
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return
    
     
    def inc_time(self, response_time_par,solution_time_par, close_time_par):
        self.response_time = self.response_time + response_time_par
        self.solution_time = self.solution_time + solution_time_par
        self.close_time = self.close_time + close_time_par
      
        self.counter = self.counter + 1
        self.totalcounter = self.totalcounter + 1

    def get_response_time_medium(self):
        return round(self.response_time / self.counter, 2)
    
    def get_solution_time_medium(self):
        return round(self.solution_time / self.counter, 2)
    
    def get_close_time_medium(self):
        return round(self.close_time / self.counter, 2)
                    
    def reset_time(self):
        self.response_time = 0
        self.solution_time = 0
        self.close_time = 0
        self.counter = 0
    
    def get_all_medium(self):
        return round(self.totaltimes / self.totalcounter, 2)   
    
    def get_result_time(self, issue_date, solved_date):
        date_from = issue_date
        date_to = solved_date
        
        if date_from and date_to:
            from_dt = datetime.strptime(date_from, '%Y-%m-%d %H:%M:%S')
            to_dt = datetime.strptime(date_to, '%Y-%m-%d %H:%M:%S')
            timedelta = to_dt - from_dt
            diff_day = timedelta.days + float(timedelta.seconds) / 86400
            diff_hours = diff_day * 24

        return round(diff_hours, 2)
        
report_sxw.report_sxw('report.df.issue.support.avg.times.report', 'df.issue.base', 'df_suite/df_issue_base/report/df_issue_support_avg_times_report.rml', parser=df_issue_support_avg_times_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

