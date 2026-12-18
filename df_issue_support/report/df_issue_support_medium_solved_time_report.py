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

class df_issue_support_medium_solved_time_report(report_sxw.rml_parse):
    
    time = 0
    totaltimes = 0
    counter = 0
    totalcounter = 0
    
    _name='df.issue.support.avg.times.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_medium_solved_time_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'issue_data': self.get_issue_data,
            'get_result_time':self.get_result_time,
            'get_company':self.get_company,
            'get_all_medium':self.get_all_medium,
            'inc_time':self.inc_time,
            'get_time_medium':self.get_time_medium
        })
        
    def get_group_data(self, form):
        #list_ = [1,2]
        depts = ""
        list_ = []
        if form['section_id']:
            list_.append(form['section_id'][0])
        else:
            list_ = self.pool.get('crm.case.section').search(self.cr, self.uid,[]) 
         
        depts = self.pool.get('crm.case.section').browse(self.cr, self.uid, list_)    
        return depts
    
    def get_company(self, form):         
        if form['company_id']:
            return _("Company: ") + form['company_id'][1]
        else:        
            return "" 
        
    def get_issue_data(self, form , par_section_id):
        #par_section_id = form['section_id'][0]
        
        self.reset_time() 
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
#        
        crit_list=[] # Create an empty list to use as a filter criteria in the orm.search method
#         Fill the above list with the parameters received from the wizard 
        if form['initial_date']:
            crit_list.append(('date', '>=', form['initial_date']))
        if form['end_date']:
            crit_list.append(('date', '<=', form['end_date']))
        if form['company_id']:
            crit_list.append(('company_id', '=', form['company_id'][0]))
        if form['section_id']:
            crit_list.append(('section_id', '=', form['section_id'][0]))    
        crit_list.append(('state', '=', 'done'))
        
        issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid,crit_list)   
       
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)        
          
        if issues: 
            return issues
        else: 
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return
    
     
    def inc_time(self, value):
        self.time = self.time + value
        self.totaltimes = self.totaltimes + value
        self.counter = self.counter + 1
        self.totalcounter = self.totalcounter + 1

    def get_time_medium(self):
        return round(self.time / self.counter, 2)
                    
    def reset_time(self):
        self.time = 0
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
        
report_sxw.report_sxw('report.df.issue.support.medium.solved.time.report', 'df.issue.support', 'df_suite/df_issue_support/report/issue_support_medium_solved_time_report.rml', parser=df_issue_support_medium_solved_time_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

