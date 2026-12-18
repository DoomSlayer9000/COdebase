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

class df_issue_change_by_classification_report(report_sxw.rml_parse):
    
    _name='df.issue.change.by.classification.report'
    
    counter = 0        
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_change_by_classification_report, self).__init__(cr, uid, name, context=context)
        
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
        
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'get_data': self.get_data,            
            'inc_count':self.inc_count,
            'get_count':self.get_count,
            'get_classif':self.get_classif,   
            'get_state':self.get_state,  
            'get_type':self.get_type,             
        })
        
    def get_group_data(self, form):
        #list = [1,2]
        list_ = []
        # Change form by active_ids to make the generic report
        list_.append(form['classification'])
                
        return list_
        
    def get_data(self, form , classification):
                
        self.reset_count() 
        initial_date = form['initial_date']
        end_date = form['end_date'] 
        changes_id = self.pool.get('df.issue.change.change').search(self.cr, self.uid, [('clasification', '=', classification), ('creation_date', '>=', initial_date), ('creation_date', '<=', end_date)])
        changes = self.pool.get('df.issue.change.change').browse(self.cr, self.uid, changes_id)        
          
        if changes: 
            return changes
        else: 
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return 
    
     
    def inc_count(self):
        self.counter = self.counter + 1        

    def get_count(self):
        return self.counter
                    
    def reset_count(self):
        self.counter = 0 
    def get_classif(self, classif):            
        classif_dict = {
            'urgent': _('Urgent'),
            'significant': _('Significant'),
            'standard': _('Standard'),
            'minor': _('Minor')          
        }
        return classif_dict[classif] 
    
    def get_state(self, state):            
        state_dict = {
            'registered': _('Registered'),
            'accepted': _('Accepted'),
            'rejected': _('Rejected'),
            'closed': _('Closed')         
        }
        return state_dict[state] 
    
    def get_type(self, type_):            
        type_dict = {
            'improvement': _('Improvement'),
            'defect': _('Defect')                   
        }
        return type_dict[type_]     
        
report_sxw.report_sxw('report.df.issue.change.by.classification.report', 'df.issue.change.change', 'df_suite/df_issue_change/report/df_issue_change_by_classification_report.rml', parser=df_issue_change_by_classification_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

