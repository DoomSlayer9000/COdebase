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

class df_issue_version_by_classification_report(report_sxw.rml_parse):
    
    _name='df.issue.version.by.classification.report'
    counter = 0        
        
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_version_by_classification_report, self).__init__(cr, uid, name, context=context)
        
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
            'get_classification':self.get_classification,
            'get_state':self.get_state,            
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
        versions_id = self.pool.get('df.issue.change.version').search(self.cr, self.uid, [('classification', '=', classification), ('start_date', '>=', initial_date), ('start_date', '<=', end_date)])
        versions = self.pool.get('df.issue.change.version').browse(self.cr, self.uid, versions_id)        
          
        if versions: 
            return versions
        else: 
            raise except_osv(_('Report Message'), _('No available data to such criteria !!'))
            return 
    
     
    def inc_count(self):
        self.counter = self.counter + 1        

    def get_count(self):
        return self.counter
                    
    def reset_count(self):
        self.counter = 0 
        
    def get_classification(self, classification):
        classification_dict = {
            'major_edition': _("Major Edition"),
            'minor_edition': _("Minor Edition")
        }
        return classification_dict[classification]
    
    def get_state(self, state):            
        state_dict = {
            'draft': _('Draft'),
            'registered': _('Registered'),
            'validated': _('Validated'),
            'in_development': _('In Development'),
            'reverted': _('Reverted'),
            'closed': _('Closed')         
        }
        return state_dict[state]     
        
report_sxw.report_sxw('report.df.issue.version.by.classification.report', 'df.issue.change.version', 'df_suite/df_issue_change/report/df_issue_version_by_classification_report.rml', parser=df_issue_version_by_classification_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

