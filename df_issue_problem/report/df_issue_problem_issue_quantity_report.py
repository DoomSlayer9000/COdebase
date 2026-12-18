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

class df_issue_problem_issue_quantity_report(report_sxw.rml_parse):
    
    issue_counter = 0
    total_issue_counter = 0
    counter = 0
    total_counter = 0
    
    _name='df.issue.problem.issue.quantity.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_problem_issue_quantity_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'problem_data': self.get_problem_data,
            'get_issue_avg':self.get_issue_avg,
            'inc_count':self.inc_count,
            'get_avg':self.get_avg,
            'get_state':self.get_state
        })
        
    def get_group_data(self, form):
        #list = [1,2]
        list_ = []
        #TODO Change form assign to active_ids to solve the generic report problem         
        list_.append(form['state'])
                
        return list_
        
    def get_problem_data(self, form , state):
       
        self.reset_count() 
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
                      
        problems_id = self.pool.get('df.issue.problem').search(self.cr, self.uid, [('creation_date', '>=', initial_date), ('creation_date', '<=', end_date), ('state', '=', state)])
        problems = self.pool.get('df.issue.problem').browse(self.cr, self.uid, problems_id)
                                                            
        if problems:
            return problems
        else:
            raise except_osv(_('Report Message'), _('No available data to such criteria !!'))
            return
    
     
    def inc_count(self, value):
        self.counter = self.counter + 1  
        self.total_counter = self.total_counter + 1 
        self.issue_counter += value  
        self.total_issue_counter += value  

    def get_avg(self, value):
        return self.issue_counter / self.counter
                    
    def reset_count(self):
        self.counter = 0
        self.issue_counter = 0
    
    def get_issue_avg(self):
        return self.total_issue_counter / self.total_counter  
    
    def get_state(self, state):            
        state_dict = {
            'active': _('Active'),
            'error': _('Known error'),
            'closed': _('Closed')                
        }
        return state_dict[state]     
        
report_sxw.report_sxw('report.df.issue.problem.issue.quantity.report', 'df.issue.problem', 'df_suite/df_issue_problem/report/problem_issue_quantity_report.rml', parser=df_issue_problem_issue_quantity_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

