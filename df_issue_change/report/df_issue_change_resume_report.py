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
from tools.translate import _
from osv import osv
from osv.osv import except_osv

class df_issue_change_resume_report(report_sxw.rml_parse):
    
    _name='df.issue.change.resume.report'
    
    count=0
    total_accepted=0
    total_rejected=0
    minor_accepted=0
    significant_accepted=0
    total_urgent=0
    change_acceptance_rate=0
    approbation_medium_time=0
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_change_resume_report, self).__init__(cr, uid, name, context=context)
        
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
        
        self.localcontext.update({
            'time': time,
            'resume_data':self.get_issue_change_data,
            'count':self.get_count,
            'total_accepted':self.get_total_accepted,
            'total_rejected':self.get_total_rejected,
            'minor_accepted':self.get_minor_accepted,
            'significant_accepted':self.get_significant_accepted,
            'total_urgent':self.get_total_urgent,
            'change_acceptance_rate':self.get_change_acceptance_rate,
            'approbation_medium_time':self.get_approbation_medium_time            
    })
    
    def get_issue_change_data(self,form):
          
        #ret_values={'total_accepted':0,
        #              'total_rejected':0,
        #             'minor_accepted':0,
        #            'significant_accepted':0,
        #            'total_urgent':0,
        #           'change_acceptance_rate':0
        #           }        
        
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        issues_id = self.pool.get('df.issue.change.change').search(self.cr, self.uid, [ ('creation_date', '>=', initial_date), ('creation_date', '<=', end_date)])
        issues = self.pool.get('df.issue.change.change').browse(self.cr, self.uid, issues_id)        
        
        for r in issues:
            self.count= self.count + 1
            if r.state == 'accepted':self.total_accepted= self.total_accepted+1 
            if r.state == 'rejected':self.total_rejected= self.total_rejected+1 
            if r.clasification== 'significant':self.significant_accepted= self.significant_accepted+1  
            if r.clasification== 'minor':self.minor_accepted= self.minor_accepted+1
            if r.clasification== 'urgent': self.total_urgent=  self.total_urgent+1
        
        
        #ret_values['total_accepted']=total_accepted
        #ret_values['total_rejected']=total_rejected
        #ret_values['significant_accepted']=significant_accepted
        #ret_values['minor_accepted']=minor_accepted
        #ret_values['total_urgent']=total_urgent
        
        if issues: 
            return 0
        else: 
            raise except_osv(('Report Message'), 'No available data to such criteria !!')
            return  
        
    
    def get_count(self):
        return self.count
    
    def get_total_accepted(self):
        return self.total_accepted
    
    def get_total_rejected(self):
        return self.total_rejected
    
    def get_minor_accepted(self):
        return self.minor_accepted
    
    def get_significant_accepted(self):
        return self.significant_accepted
    
    def get_total_urgent(self):
        return self.total_urgent
    
    def get_change_acceptance_rate(self):
        return self.total_accepted - self.total_rejected
    
    def get_approbation_medium_time(self):
        return self.approbation_medium_time
    
   
    
    
report_sxw.report_sxw('report.df.issue.change.resume.report', 'df.issue.change.change', 'df_suite/df_issue_change/report/df_issue_change_resume_report.rml', parser=df_issue_change_resume_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

