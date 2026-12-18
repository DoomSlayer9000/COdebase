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
from osv import osv
from osv.osv import except_osv

class df_issue_base_service_order_print(report_sxw.rml_parse):
    
    
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_base_service_order_print, self).__init__(cr, uid,
                                                        name, context=context)
        self.localcontext.update({
            'time': time,
            
            'issue_data':self.get_issue_data,
            
        })
        
    
        
    def get_issue_data(self, form):
                
        par_id=form[id]
        issues_id = self.pool.get('df.issue.base.service.order').search(self.cr,
            self.uid, [par_id])
        issues = self.pool.get('df.issue.base.service.order').browse(self.cr, self.uid,
                                                          issues_id)        
          
        if issues: 
            return issues
        else: 
            raise except_osv(_('Report Message'),
                             'No available data to such criteria !!')
            return  
    
     
  
        

report_sxw.report_sxw('report.df.issue.base.service.order.print',
      'df.issue.base.service.order',
      'df_suite/df_issue_base/report/df_issue_base_service_order_print.rml',
      parser=df_issue_base_service_order_print, header="external")


