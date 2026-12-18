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

class df_issue_base_by_channel_report(report_sxw.rml_parse):
    
    counter = 0
    total_counter = 0
    
    _name='df.issue.base.by.channel.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_base_by_channel_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'issue_data': self.get_issue_data,
            'group_data': self.get_group_data,
            'get_total_count':self.get_total_count,
            'inc_count':self.inc_count,
            'get_count':self.get_count,
            'get_channel':self.get_channel
        })  
        
    def get_group_data(self, form):        
        list_ = []       
        list_.append(form['channel_id'][0])
        
        to_return = self.pool.get('crm.case.channel').browse(self.cr, self.uid, list_)
        return to_return
        
    def get_issue_data(self, form ,channel_id):
       
        self.reset_count() 
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        issues_id = self.pool.get('df.issue.base').search(self.cr, self.uid, [('channel_id', '=', channel_id), ('date', '>=', initial_date), ('date', '<=', end_date)])
        issues = self.pool.get('df.issue.base').browse(self.cr, self.uid, issues_id)     
          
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
                    
    def reset_count(self):
        self.counter = 0
    
    def get_total_count(self):
        return self.total_counter  
    
    def get_channel(self, channel):            
        channel_dict = {
            'website': _("Web Site"),
            'phone': _("Phone"),
            'direct': _("Personal"),
            'e-mail': _("E-Mail")            
        }
        return channel_dict[channel]  
        
report_sxw.report_sxw('report.df.issue.base.by.channel.report', 'df.issue.base', 'df_suite/df_issue_base/report/df_issue_base_by_channel_report.rml', parser=df_issue_base_by_channel_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
