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

class df_issue_support_by_partner_report(report_sxw.rml_parse):
    
    counter = 0
    totalcounter = 0
    
    _name='df.issue.support.by.partner.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_by_partner_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'issue_data': self.get_issue_data,
            'get_partner':self.get_partner,
            'get_company':self.get_company,
            'gettotalcount':self.gettotalcount,
            'inccount':self.inccount,
            'getcount':self.getcount,
            'get_state':self.get_state
        })
        
    def get_group_data(self, form):
        #list = [1,2]
        list_ = []
        # Change form by active_ids to make the generic report
        list_.append(form['partner_id'][0])
        
        to_return = self.pool.get('res.partner').browse(self.cr, self.uid, list_)
        return to_return
        
    def get_issue_data(self, form):
        #par_partner_id = form['partner_id'][0]
        
        self.resetcount()
         
        crit_list=[] # Create an empty list to use as a filter criteria in the orm.search method
        # Fill the above list with the parameters received from the wizard 
        if form['initial_date']:
            crit_list.append(('date', '>=', form['initial_date']))
        if form['end_date']:
            crit_list.append(('date', '<=', form['end_date']))
        if form['partner_id']:
            crit_list.append(('partner_support_id', '=', form['partner_id'][0]))        
        if form['company_id']:
            crit_list.append(('company_id', '=', form['company_id'][0]))
        
        issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, crit_list)            
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)       
          
        if issues: 
            return issues
        else: 
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return 
        
    def get_partner(self, form):         
        if form['partner_id']:
            return _("Client: ") + form['partner_id'][1]
        else:        
            return "" 
        
    def get_company(self, form):         
        if form['company_id']:
            return _("Company: ") + form['company_id'][1]
        else:        
            return "" 
     
    def inccount(self):
        self.counter = self.counter + 1  
        self.totalcounter = self.totalcounter + 1   

    def getcount(self):
        return self.counter
                    
    def resetcount(self):
        self.counter = 0
    
    def gettotalcount(self):
        return self.totalcounter    
    
    def get_state(self, state):        
        
        states_dict = {
            'draft': _("New"),
            'open': _("In Progress"),
            'cancel': _("Cancelled"),
            'done': _("Closed"),
            'pending': _("Pending")
        }
        return states_dict[state]
        
report_sxw.report_sxw('report.df.issue.support.by.partner.report', 'df.issue.support', 'df_suite/df_issue_support/report/issue_support_by_partner_report.rml', parser=df_issue_support_by_partner_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

