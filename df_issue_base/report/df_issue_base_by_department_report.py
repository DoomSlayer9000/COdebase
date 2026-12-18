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
from openerp.tools.translate import _
from osv import fields,osv
from osv.osv import except_osv
from openerp.osv.fields import datetime

class df_issue_base_by_department_report(report_sxw.rml_parse):   
    
    counter = 0
    total_counter = 0    
    
    _name='df.issue.base.by.department.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_base_by_department_report, self).__init__(cr, uid,
                                                        name, context=context)
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'issue_data':self.get_issue_data,
            'get_total_count':self.get_total_count,
            'inc_count':self.inc_count,
            'get_count':self.get_count,
            'get_state':self.get_state
        })
        
    def get_group_data(self, form):
       
        list_ = []
        list_.append(form['section_id'][0])
        
        depts = self.pool.get('crm.case.section').browse(self.cr, self.uid,
                                                       list_)
        return depts
        
    def get_issue_data(self, form , section_id):
                
        self.resetcount() 
        initial_date_ = form['initial_date']        
        end_date_ = form['end_date'] 
        issues_id = self.pool.get('df.issue.base').search(self.cr,
            self.uid, [('section_id', '=', section_id),
            ('date', '>=', initial_date_), ('date', '<=', end_date_)])
        issues = self.pool.get('df.issue.base').browse(self.cr, self.uid,
                                                          issues_id)        
          
        if issues: 
            return issues
        else: 
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return  
    
     
    def inc_count(self):
        self.counter = self.counter + 1  
        self.total_counter = self.total_counter + 1   

    def get_count(self):
        return self.counter
                    
    def resetcount(self):
        self.counter = 0
    
    def get_total_count(self):
        return self.total_counter 

    def get_state(self, state):
        states_dict = {
            'draft': _("New"),
            'open': _("In Progress"),
            'cancel': _("Cancelled"),
            'done': _("Closed"),
            'pending': _("Pending")
        }        
        return states_dict[state]
        

report_sxw.report_sxw('report.df.issue.base.by.department.report',
      'df.issue.base',
      'df_suite/df_issue_base/report/df_issue_base_by_department_report.rml',
      parser=df_issue_base_by_department_report, header="external")


