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

class df_issue_change_version_resume_report(report_sxw.rml_parse):
    _name='df.issue.change.version.resume.report'
    count=0
    ret_values={}
    
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_change_version_resume_report, self).__init__(cr, uid, name, context=context)
        
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
        
        self.localcontext.update({
            'time': time,
            'resume_data':self.get_issue_change_data,
            'get_element':self.get_element,
            
                     
    })
    
    def get_issue_change_data(self,form):
          
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        issues_id = self.pool.get('df.issue.change.version').search(self.cr, self.uid, [ ('start_date', '>=', initial_date), ('start_date', '<=', end_date)])
        issues = self.pool.get('df.issue.change.version').browse(self.cr, self.uid, issues_id)        
        
        self.ret_values={'count':0,'major_edition':0,'minor_edition':0,'reverted':0,'media_time':0,'total_deployments':0}
        
        for r in issues:
            self.ret_values['count']= self.ret_values['count'] + 1
            if r.classification == 'major_edition':self.ret_values['major_edition']= self.ret_values['major_edition'] +1 
            if r.classification == 'minor_edition':self.ret_values['minor_edition']= self.ret_values['minor_edition'] +1
            if r.state == 'reverted':self.ret_values['reverted']= self.ret_values['reverted'] +1
            if r.deployment_ids:
                for d in r.deployment_ids:
                    self.ret_values['total_deployments']=self.ret_values['total_deployments']+1
                    
            
        
        #ret_values['total_accepted']=total_accepted
        #ret_values['total_rejected']=total_rejected
        #ret_values['significant_accepted']=significant_accepted
        #ret_values['minor_accepted']=minor_accepted
        #ret_values['total_urgent']=total_urgent
        
        if issues: 
            return 0
        else: 
            raise except_osv(_('Report Message'), _('No available data to such criteria !!'))
            return  
        
    
    def get_element(self,index):
        var = self.ret_values[index]
        return var
    
    
    
    
   
    
    
report_sxw.report_sxw('report.df.issue.change.version.resume.report', 'df.issue.change.version', 'df_suite/df_issue_change/report/df_issue_change_version_resume_report.rml', parser=df_issue_change_version_resume_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

