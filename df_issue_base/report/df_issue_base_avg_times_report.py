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

class df_issue_base_avg_times_report(report_sxw.rml_parse):
    
    response_time = 0
    solution_time = 0
    close_time = 0
    totaltimes = 0
    counter = 0
    totalcounter = 0
    
    _name='df.issue.base.avg.times.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_base_avg_times_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'issue_data': self.get_issue_data,
            'get_result_time':self.get_result_time,
            'get_all_medium':self.get_all_medium,
            'inc_time':self.inc_time,
            'get_response_time_medium':self.get_response_time_medium,
            'get_solution_time_medium':self.get_solution_time_medium,
            'get_close_time_medium':self.get_close_time_medium
        })
        
    def get_group_data(self, form):
        #list_ = [1,2]
        list_ = []
        
        list_.append(form['section_id'][0])
        depts = self.pool.get('crm.case.section').browse(self.cr, self.uid, list_)
        return depts
        
    def get_issue_data(self, form , par_section_id):
        #par_section_id = form['section_id'][0]
        
        self.reset_time() 
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        issues_id = self.pool.get('df.issue.base').search(self.cr, self.uid, [('section_id', '=', par_section_id), ('date', '>=', initial_date), ('date', '<=', end_date), ('state', '=', 'done')])
        issues = self.pool.get('df.issue.base').browse(self.cr, self.uid, issues_id)        
          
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

        return diff_hours
        
report_sxw.report_sxw('report.df.issue.base.avg.times.report', 'df.issue.base', 'df_suite/df_issue_base/report/df_issue_base_avg_times_report.rml', parser=df_issue_base_avg_times_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

