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
import tools
from osv import fields,osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime

class df_energy_stock_consumption_ccost(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_energy_stock_consumption_ccost, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data1': self.get_data1,
            'get_lines': self.get_lines,
            'get_lines2': self.get_lines2,
            
                   
            
        })
        
    def get_data(self,form):
        data = {}
                
        sql = """ SELECT distinct  df_energy_stock_consume_lines.ccost_id, account_analytic_account.name
               FROM df_energy_stock_consume_lines
                JOIN account_analytic_account ON df_energy_stock_consume_lines.ccost_id = account_analytic_account.id
                JOIN df_energy_stock_consume ON df_energy_stock_consume_lines.consume_id = df_energy_stock_consume.id
                WHERE df_energy_stock_consume.date >= '""" + form['date_start'] + "' and df_energy_stock_consume.date < '"  + form['date_end'] + "'"
                        

        
        self.cr.execute(sql)
        
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_("Warning !"), _("No data to display."))  
        
        return data
    
    def get_data1(self,form, ccost_id):
        data = {}
                
             
        sql = """ SELECT distinct  df_energy_stock_consume_lines.ccost_id, account_analytic_account.name, 
               df_energy_stock_consume.energy_source_id, df_energy_source.name as energy_name
               FROM df_energy_stock_consume_lines
               JOIN account_analytic_account ON df_energy_stock_consume_lines.ccost_id = account_analytic_account.id 
               JOIN df_energy_stock_consume ON df_energy_stock_consume_lines.consume_id = df_energy_stock_consume.id
               JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id 
               WHERE df_energy_stock_consume.date >= '""" + form['date_start'] + "' and df_energy_stock_consume.date < '"  + form['date_end'] +  """' 
                    and df_energy_stock_consume_lines.ccost_id = """ + str(ccost_id) 
     

        
        self.cr.execute(sql)
        
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(("Warning !"), ("No data to display."))  
        
        return data
    
    
    def get_lines(self,form,ccost_id, energy_id):
        data = {}
                
         
        sql = """ SELECT df_energy_stock_consume.date, df_energy_stock_consume.number, df_energy_stock_consume_lines.amount,
                df_energy_stock_consume_lines.consume_id,
                Case when df_energy_stock_consume.consume_type = 'D' then 'Directo'
                     when df_energy_stock_consume.consume_type = 'I' then 'Indirecto'
                     when df_energy_stock_consume.consume_type = 'O' then 'Otras salidas'
                end as consume_type 
                FROM df_energy_stock_consume_lines
                JOIN df_energy_stock_consume ON df_energy_stock_consume_lines.consume_id = df_energy_stock_consume.id 
                JOIN df_energy_activities_company ON df_energy_stock_consume_lines.activity_id = df_energy_activities_company.id
                JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id
                JOIN account_analytic_account ON df_energy_stock_consume_lines.ccost_id = account_analytic_account.id 
                WHERE df_energy_stock_consume.date >= '""" + form['date_start'] + "' and df_energy_stock_consume.date < '"  + form['date_end'] + """' 
                       and df_energy_stock_consume_lines.ccost_id = """ + str(ccost_id) + " and df_energy_stock_consume.energy_source_id = " +  str(energy_id)
              
        
        self.cr.execute(sql)
        
        data = self.cr.dictfetchall()
        return data
    
    def get_lines2(self,form,ccost_id, energy_id):
        data = {}
                
           
        sql = """ SELECT sum(df_energy_stock_consume_lines.amount) as amount
                FROM df_energy_stock_consume_lines
                JOIN df_energy_stock_consume ON df_energy_stock_consume_lines.consume_id = df_energy_stock_consume.id 
                JOIN df_energy_activities_company ON df_energy_stock_consume_lines.activity_id = df_energy_activities_company.id
                JOIN df_energy_source ON df_energy_stock_consume.energy_source_id = df_energy_source.id
                JOIN account_analytic_account ON df_energy_stock_consume_lines.ccost_id = account_analytic_account.id 
                WHERE df_energy_stock_consume.date >= '""" + form['date_start'] + "' and df_energy_stock_consume.date < '"  + form['date_end'] + """' 
                       and df_energy_stock_consume_lines.ccost_id = """ + str(ccost_id) + " and df_energy_stock_consume.energy_source_id = " +  str(energy_id) 
        
        self.cr.execute(sql)
        
        data = self.cr.dictfetchall()
        return data
     
                    

report_sxw.report_sxw('report.df.energy.stock.consumption.ccost', 'df.energy.stock.consume', 'df_energy_stock/report/energy_stock_consumption_ccost.rml', parser=df_energy_stock_consumption_ccost, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

