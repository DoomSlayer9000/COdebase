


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

class df_issue_support_by_verified_service(report_sxw.rml_parse):
    
    counter = 0
    totalcounter = 0
    
    _name='df.issue.support.by.verified.service.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_by_verified_service, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'issue_data': self.get_issue_data,
            'get_company':self.get_company,
            'get_total_count':self.get_total_count,
            'inc_count':self.inc_count,
            'get_count':self.get_count
        })   
        
    def get_issue_data(self, form):
       
        self.reset_count() 
        initial_date = form['initial_date']
        end_date = form['end_date']
        s_verification_ids = self.pool.get('df.issue.service.verification').search(self.cr, self.uid, [('date', '>=', initial_date), ('date', '<=', end_date)])  
        issues_id = []     
        for verif in self.pool.get('df.issue.service.verification').browse(self.cr, self.uid, s_verification_ids):
            if verif.service_order_id.issue_support_id.id not in issues_id:
                if form['company_id']:
                    if verif.service_order_id.issue_support_id.company_id.id == form['company_id'][0]:
                        issues_id.append(verif.service_order_id.issue_support_id.id)
                else:
                    issues_id.append(verif.service_order_id.issue_support_id.id)
                
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)  
        
        if issues: 
            return issues
        else: 
            raise except_osv(_("""Error !"""),_('No available data to such criteria !!'))
            return 
        
    def get_company(self, form):         
        if form['company_id']:
            return "Company: " + form['company_id'][1]
        else:        
            return "" 
     
    def inc_count(self):
        self.counter = self.counter + 1  
        self.total_counter = self.total_counter + 1   

    def get_count(self):
        return self.counter
                    
    def reset_count(self):
        self.counter = 0
    
    def get_total_count(self):
        return self.total_counter    
        
report_sxw.report_sxw('report.df.issue.support.by.verified.service.report', 'df.issue.support', 'df_suite/df_issue_support/report/df_issue_support_by_verified_service_report.rml', parser=df_issue_support_by_verified_service, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: