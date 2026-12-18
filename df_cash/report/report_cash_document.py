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

count=0

class report_cash_document(report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context, count=0):
        super(report_cash_document, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_count' : self.get_count,
            'sum_count' : self.sum_count,
            'init_count' : self.init_count,
        })
        self.context = context.copy()
        
    
    def sum_count(self):
        global count
        count = count + 1 
        
    def get_count(self):
        global count
        return count
    
    def init_count(self):
        global count
        count = 0   
        
      

report_sxw.report_sxw('report.report_cash_document', 'df.cash.document', 'addons/df_cash/report/report_cash_document.rml', parser=report_cash_document, header='internal')


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:



