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
import tools
from report import report_sxw
from osv import osv
from osv import fields
from osv.osv import except_osv
from openerp.tools.translate import _


class df_visits_planned_view(osv.osv):
    _name = "df.visits.planned.view"
    _description = ""
    _auto = False
    _columns = {
                'company': fields.char('Company', size=128),
                'partner': fields.char('Client', size=128),
                'company_id': fields.integer('ID'),
                'partner_id': fields.integer('ID'),
                'product_id': fields.integer('ID'),
                'product': fields.char('Product', size=128),                
                'date': fields.datetime('Date'),
                'id': fields.integer('ID'),
                'state': fields.char('state', size=128),
               
                
    }
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_visits_planned_view')

        cr.execute("""
                create or replace view df_visits_planned_view as (
                   SELECT DISTINCT res_company.name as company, 
                          res_partner.name as partner,
                          res_company.id as company_id, 
                          res_partner.id as partner_id, 
                          product_product.id as product_id, 
                          product_product.name_template as product, 
                          df_issue_visits_planned.date_planned as date,
                          df_issue_visits_planned.id,
                          df_issue_visits_planned.state
                          
                    FROM 
                      public.res_company, 
                      public.res_partner, 
                      public.df_issue_visits_planned, 
                      public.product_product
                    WHERE 
                      res_company.id = res_partner.company_id AND
                      res_partner.id = df_issue_visits_planned.partner_id AND
                      df_issue_visits_planned.product_id = product_product.id
                    order by res_company.name, 
                      res_partner.name, 
                      product_product.name_template
                  )  
                  """)
                
df_visits_planned_view()



class df_issue_planned_visits_by_partner_report(report_sxw.rml_parse):
       
    _name='report.df.issue.planned.visits.by.partner.report'
 
    def __init__(self, cr, uid, name, context=None):
             
        cr.execute("""
                create or replace view df_visits_planned_view as (
                   SELECT DISTINCT res_company.name as company, 
                          res_partner.name as partner,
                          res_company.id as company_id, 
                          res_partner.id as partner_id, 
                          product_product.id as product_id, 
                          product_product.name_template as product, 
                          df_issue_visits_planned.date_planned as date,
                          df_issue_visits_planned.id,
                          df_issue_visits_planned.state
                          
                    FROM 
                      public.res_company, 
                      public.res_partner, 
                      public.df_issue_visits_planned, 
                      public.product_product
                    WHERE 
                      res_company.id = res_partner.company_id AND
                      res_partner.id = df_issue_visits_planned.partner_id AND
                      df_issue_visits_planned.product_id = product_product.id
                    order by res_company.name, 
                      res_partner.name, 
                      product_product.name_template
                  )  
                  """)
                
        
        
        super(df_issue_planned_visits_by_partner_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_visit_data': self.get_visit_data,
            #'get_company':self.get_company,
#            'group_data': self.get_group_data,
        })            
               
#    def inc_count(self):
#        self.counter = self.counter + 1  
#        self.totalcounter = self.totalcounter + 1   
#
#    def get_count(self):
#        return self.counter
#                    
#    def reset_count(self):
#        self.counter = 0
#    
#    def get_total_count(self):
#        return self.totalcounter  
#            
#    def get_company(self, form):         
#        if form['company_id']:
#            return _("Company: ") + form['company_id'][1]
#        else:        
#            return "" 
              
                
    def get_visit_data(self, form):
       
        partner_id3 = ""
        partner_id1 = ""
        partner_id2 = ""
        initial_date3 = ""
        initial_date1 = ""
        initial_date2 = ""
        end_date3 = ""
        end_date1 = ""
        end_date2 = ""
        company_id3 = ""
        company_id1 = ""
        company_id2 = ""
             
              
        if form['partner_id']:
            partner_id3 = " AND v3.partner_id = " + str(form['partner_id'])
            partner_id1 = " AND v1.partner_id = " + str(form['partner_id'])
            partner_id2 = " AND v2.partner_id = " + str(form['partner_id'])
        if form['company_id'] :
            company_id3 = " AND v3.company_id = " + str(form['company_id'][0])
            company_id1 = " AND v1.company_id = " + str(form['company_id'][0])
            company_id2 = " AND v2.company_id = " + str(form['company_id'][0])
        if form['initial_date']:
            initial_date3 = " v3.date > to_date('"+ str(form['initial_date'])+"','YYYY-MM-DD')"
            initial_date1 = " v1.date > to_date('"+ str(form['initial_date'])+"','YYYY-MM-DD')"
            initial_date2 = " v2.date > to_date('"+ str(form['initial_date'])+"','YYYY-MM-DD')"
        if form['end_date']:
            end_date3 = " AND v3.date < to_date('"+ str(form['end_date']) +"','YYYY-MM-DD')"        
            end_date1 = " AND v1.date < to_date('"+ str(form['end_date']) +"','YYYY-MM-DD')"
            end_date2 = " AND v2.date < to_date('"+ str(form['end_date']) +"','YYYY-MM-DD')"
        
           
        
        
        
        
        sqlcompany = """ SELECT DISTINCT company, company_id
                FROM 
                  df_visits_planned_view  v1 WHERE """ + initial_date1 + end_date1 +  partner_id1 +  company_id1
        
        self.cr.execute(sqlcompany)
        data_company = self.cr.dictfetchall()
        
        if len(data_company) == 0:
            raise osv.except_osv(_("Warning !"), _("No data to display."))
        else :
            lista_obj = [] 
            total_general = 0
            total_general_realizado = 0
            for  element in data_company:
                company_id3 = " AND v3.company_id = " + str(element['company_id'])
                company_id1 = " AND v1.company_id = " + str(element['company_id'])
                company_id2 = " AND v2.company_id = " + str(element['company_id'])
                sql = """ SELECT DISTINCT company,
                  partner,  
                  product, 
                  product_id,
                  partner_id,
                  company_id,
                  (SELECT count(id)  FROM  df_visits_planned_view  v2 WHERE v1.company_id = v2.company_id AND v1.partner_id = v2.partner_id 
                  AND v1.product_id = v2.product_id AND """ + initial_date2 + end_date2 +partner_id2 + company_id2 + """) as total, 
                 (SELECT count(id)  FROM  df_visits_planned_view  v3 WHERE v1.company_id = v3.company_id AND v1.partner_id = v3.partner_id 
                  AND v1.product_id = v3.product_id AND v3.state = 'held' AND """ + initial_date3 + end_date3 +partner_id3 + company_id3 + """) as realized
                FROM 
                  df_visits_planned_view  v1 WHERE """ + initial_date1 + end_date1 +  partner_id1 +  company_id1
        
                self.cr.execute(sql)
                data = self.cr.dictfetchall()
                total = 0
                realized = 0
                cont = 0
                for  element in data:
                    d = {}
                    if cont == 0:                     
                        d['company'] = element['company']
                    else: 
                        d['company'] = ''
 
                    d['tipo']=''
                    d['partner'] = element['partner']
                    d['product'] = element['product']
                    d['total'] = element['total']
                    d['realized']= element['realized']
                    lista_obj.append(d)
                    total += element['total']
                    realized += element['realized']
                    
                    cont += 1
                    if cont == 11:
                        cont = 0                 

#               Total                
                d = {}
                d['tipo']='t'
                d['company'] = 'Total'
                d['partner'] = ''
                d['product'] = ''
                d['total'] = total
                d['realized']= realized
                lista_obj.append(d)
                total_general += total
                total_general_realizado += realized
          
#        Total General
        d = {}
        d['tipo']='t'
        d['company'] = 'Total General'
        d['partner'] = ''
        d['product'] = ''
        d['total'] = total_general
        d['realized']= total_general_realizado
        lista_obj.append(d)
        return lista_obj
        
     
report_sxw.report_sxw('report.df.issue.planned.visits.by.partner.report', 'df.issue.visits.planned', 'df_suite/df_issue_support/report/df_issue_planned_visits_by_partner_report.rml', parser=df_issue_planned_visits_by_partner_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

