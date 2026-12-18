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
from tools.translate import _
from report import report_sxw

class monthly_parser(report_sxw.rml_parse):
    
    months = {
                '01':"January", '02':"February", 
                '03':"March", '04': "April", 
                '05':"May", '06':"June", '07':"July", 
                '08':"August", '09':"September", 
                '10':"October", '11':"November", '12':"December"
            }
    
    def _get_month_name(self, month):        
        return _(self.months[month])
    
    def _get_job_name(self, job_id):
        job_pool = self.pool.get('hr.job')
        res = job_pool.name_get(self.cr, self.uid, [job_id],{})
        name = res[0][1]
        return name.split("/")
    
    def __init__(self, cr, uid, name, context=None):
        super(monthly_parser, self).__init__(cr, uid, name, context=context)
        self.job_pool = self.pool.get('hr.job')
        self.localcontext.update({
            'time': time,
            'get_month_name': self._get_month_name,
            'get_job_name': self._get_job_name
        })

report_sxw.report_sxw('report.Monthly_Maintenance_Plan', 'df.maintenance.plan', 'df_maintenance_plan/report/df_maintenance_plan_monthly_report.rml', parser=monthly_parser, header="False")
report_sxw.report_sxw('report.Maintenance_Labor_Needs', 'df.maintenance.plan', 'df_maintenance_plan/report/df_maintenance_labor_plan_report.rml', parser=monthly_parser, header="False")
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

