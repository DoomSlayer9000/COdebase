# -*- coding: utf-8 -*-
########################################################

import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime


class df_planning_report_5073_closed(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_planning_report_5073_closed, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
 #           'get_data3': self.get_data3,
 
        })
 
 
 
    def get_data(self,form):
        data = {}
 
        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
        sql = """ select year, month, name,row,um,column3,column4,column5,column6,column7,column8,column9,column10,column11,column12,column13,column14,column15,column16,column17
                  from df_energy_planning_5073 
                  where company_id = """ + str(company_id) + """ and year = """ + str(year) + " and month = " + str(month) + " Order by row "
#                 WHERE to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date >= %d"""%(date_start)% """" and to_char(date_trunc('day',df_energy_stock_receive.date),'YYYY-MM-DD')::date < %d"""%(date_end)
 
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))
        return data
 
    def get_data2(self,form):
        data = {}
  
        year = form['year']
        month = form['month']
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.energy.planning.monthly.plan')
        
        sql = """ select sum(column3) as column3,sum(column4)as column4,sum(column5)as column5,sum(column6)as column6,sum(column7)as column7,
                        sum(column8)as column8,sum(column9)as column9,sum(column10)as column10,sum(column11)as column11,sum(column12)as column12,
                        sum(column13)as column13,sum(column14)as column14,sum(column15)as column15,sum(column16)as column16,sum(column17)as column17
                  from df_energy_planning_5073 
                  Where  company_id = """ + str(company_id) + """ and year = """ + str(year) + " and month = " + str(month) +  " group by  year, month "
                
        self.cr.execute(sql)
        data = self.cr.dictfetchall()

        return data  
    
          
 
report_sxw.report_sxw('report.df.planning.report.5073.closed', 'df.energy.planning.monthly.plan', 'df_energy_planning/report/df_planning_report_5073_closed.rml', parser=df_planning_report_5073_closed, header="external")
 
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: