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

class df_issue_problem_medium_solved_time_report(report_sxw.rml_parse):
    
    time = 0
    totaltimes = 0
    counter = 0
    totalcounter = 0
    
    _name='df.issue.problem.medium.solved.time.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_problem_medium_solved_time_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,            
            'problem_data': self.get_problem_data,
            'get_result_time':self.get_result_time,
            'get_all_medium':self.get_all_medium,
            'inc_time':self.inc_time,
            'get_time_medium':self.get_time_medium
        })
           
    def get_problem_data(self, form):
        
        self.reset_time() 
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        problems_id = self.pool.get('df.issue.problem').search(self.cr, self.uid, [('creation_date', '>=', initial_date), ('creation_date', '<=', end_date), ('state', '=', 'closed')])
        problems = self.pool.get('df.issue.problem').browse(self.cr, self.uid, problems_id)        
          
        if problems: 
            return problems
        else: 
            raise except_osv((_('Report Message') ),_('No available data to such criteria !!'))
            return 
    
     
    def inc_time(self, value):
        self.time = self.time + value  
        self.totaltimes = self.totaltimes + value   
        self.counter = self.counter + 1  
        self.totalcounter = self.totalcounter + 1 

    def get_time_medium(self):
        return self.time / self.counter
                    
    def reset_time(self):
        self.time = 0
        self.counter = 0
    
    def get_all_medium(self):
        return self.totaltimes / self.totalcounter    
    
    def get_result_time(self, creation_date, closed_date):
        date_from = creation_date
        date_to = closed_date
        
        if date_from and date_to:
            from_dt = datetime.strptime(date_from, '%Y-%m-%d %H:%M:%S')
            to_dt = datetime.strptime(date_to, '%Y-%m-%d %H:%M:%S')
            timedelta = to_dt - from_dt
            diff_day = timedelta.days + float(timedelta.seconds) / 86400
            diff_hours = diff_day * 24

        return diff_hours
        
report_sxw.report_sxw('report.df.issue.problem.medium.solved.time.report', 'df.issue.problem', 'df_suite/df_issue_problem/report/problem_medium_solved_time_report.rml', parser=df_issue_problem_medium_solved_time_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

