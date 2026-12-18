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
from osv import osv
from osv.osv import except_osv

class df_issue_support_by_department_report(report_sxw.rml_parse):
    
    counter = 0
    totalcounter = 0   
    
    _name = 'df.issue.support.by.department.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_by_department_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,            
            'issue_data':self.get_issue_data,
            'gettotalcount':self.gettotalcount,
            'get_company_data':self.get_company_data,
            'get_section_data':self.get_section_data,
            'get_so':self.get_so,
            'inccount':self.inccount,
            'getcount':self.getcount,
            'get_result':self.get_result
        })
   
    def get_issue_data(self, form):         
                
        self.resetcount() 
                
        crit_list=[] # Create an empty list to use as a filter criteria in the orm.search method
        # Fill the above list with the parameters received from the wizard 
        if form['initial_date']:
            crit_list.append(('date', '>=', form['initial_date']))
        if form['end_date']:
            crit_list.append(('date', '<=', form['end_date']))
        if form['section_id']:
            crit_list.append(('section_id', '=', form['section_id'][0]))        
        if form['company_id']:
            crit_list.append(('company_id', '=', form['company_id'][0]))
        if form['partner_id']:
            crit_list.append(('partner_support_id', '=', form['partner_id'][0]))    
        if form['product_id']:
            crit_list.append(('product_id', '=', form['product_id'][0])) 
       
        issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, crit_list)
            
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)        
          
        if issues: 
            return issues
        else: 
            raise except_osv(_('Report Message'), _('No available data to such criteria !!'))
            return  
    
    def get_so(self, support):         
        order_id = self.pool.get('df.issue.support.service.order').search(self.cr, 
                                    self.uid, [('issue_support_id', '=', support.id)])
        
        orders = self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, order_id)  
        return orders
    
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
     
    def inccount(self):
        self.counter = self.counter + 1  
        self.totalcounter = self.totalcounter + 1   

    def getcount(self):
        return self.counter
                    
    def resetcount(self):
        self.counter = 0
    
    def gettotalcount(self):
        return self.totalcounter    
    
    def get_result(self, result):        
        result_dict = {
            'solved': _("Solved"),
            'partially': _("Partially Solved"),
            'unsolved': _("Unsolved")          
        }
        return result_dict[result]
        

report_sxw.report_sxw('report.df.issue.support.by.department.report', 'df.issue.support', 'df_suite/df_issue_support/report/issue_support_by_department_report.rml', parser=df_issue_support_by_department_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

