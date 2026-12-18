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

#class df_hour_exceeded_view(osv.osv):
#    _name = "df.hour.exceeded.view"
#    _description = ""
#    _auto = False
#    _columns = {
#                'company_id': fields.char('Company', size=128),
#                'contract_id': fields.integer('Contract_id'),
#                'product_id': fields.integer('Product_id'),
#                'client': fields.char('Client', size=128),
#                'product': fields.char('Product', size=128),  
#                'contract_hour': fields.float('Contract_hour'),
#                'real_hour': fields.float('Real_hour'),
#                'date': fields.datetime('Date'),
#    }
#    def init(self, cr):
#        tools.drop_view_if_exists(cr, 'df_hour_exceeded_view')
#
#        cr.execute("""
#                create or replace view df_hour_exceeded_view as (
#                   SELECT distinct
#                      df_contract.company_id company_id,
#                      df_contract.id contract_id, 
#                      df_contract_detail_line.line_id product_id,   
#                      res_partner.name client,
#                      product_product.name_template product,
#                       df_contract_detail_line.contract_hour contract_hour, 
#                       public.df_issue.solution_time real_hour, 
#                       public.df_issue.date date
#                     
#                    FROM 
#                      public.df_contract, 
#                      public.df_contract_detail_line, 
#                      public.df_issue_configuration, 
#                      public.res_partner, 
#                      public.product_product, 
#                      public.df_issue_support, 
#                      public.df_issue
#                    WHERE 
#                      df_contract.id = df_contract_detail_line.line_id AND
#                      df_contract.partner_id = res_partner.id AND
#                      df_contract.id = df_issue_support.contract_id AND
#                      df_contract_detail_line.line_product = product_product.id AND
#                      df_issue_configuration.contract_type_id = df_contract.contract_type_id and public.df_issue.solution_time>0
#                      
#                    Order by contract_id, product_id
#
#                  )  
#                  """)
#                
#df_hour_exceeded_view()


class df_issue_support_hours_exceeded_contract_report(report_sxw.rml_parse):
       
    _name='df.issue.support.hours.exceeded.contract.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_hours_exceeded_contract_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'issue_data': self.get_issue_data,
            'get_company':self.get_company,
        })  
        
            
    def get_company(self, form):         
        if form['company_id']:
            return _("Company: ") + form['company_id'][1]
        else:        
            return "" 
              
                
    def get_issue_data(self, form):
       
        
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        period = form['period'] 
        
        
            
        
        current_date=time.strftime('%Y-%m-%d')
#        conf_ids=self.pool.get('df.issue.configuration').search(self.cr,self.uid, [] , context=[])
#        conf_obj=self.pool.get('df.issue.configuration').browse(self.cr,self.uid,conf_ids, context={})[0]
        
        
        
        conf_ids=self.pool.get('df.issue.configuration').search(self.cr,self.uid, [] , context=None)
        contract_type=self.pool.get('df.issue.configuration').browse(self.cr,self.uid,conf_ids, context={})[0]
        contract_type_ids=[attr.id for attr in contract_type.contract_type_id]

#       conf_obj['contract_type_id']['id']        
        
        if form['company_id']:
            company_id = form['company_id'][0]
            contract_ids=self.pool.get('df.contract').search(self.cr, self.uid,
                        [ ('contract_type_id.id','in',contract_type_ids),
                         ('validity_date','>=',current_date),
                         ('company_id','=',company_id)], context=[])
        else:
            contract_ids=self.pool.get('df.contract').search(self.cr, self.uid,
                        [ ('contract_type_id.id','in',contract_type_ids),
                         ('validity_date','>=',current_date)], context=[])
#        partner_ids=[contract.partner_id.id for contract in
#                 self.pool.get('df.contract').browse(cr, uid, 
#                                                        contract_ids,context)]
        lista_obj=[]
        for contract in self.pool.get('df.contract').browse(self.cr, self.uid, contract_ids,context=[]):
                      
            # get line_details_ids
            for line in contract.lines_ids: 
                d = {}                                
                # Obteniendo los id de la incidencia que se han hecho para ese contrato
                issue_ids=self.pool.get('df.issue.support').search(self.cr, self.uid,
                                     [('date','>=',initial_date),
                                      ('date','<=',end_date),
                                ('contract_id', '=', contract['id']),
                                ('product_id', '=', line.line_product.id)])               
                
                
                sum_tiem_real =0
                for issue in self.pool.get('df.issue.support').browse(self.cr, self.uid, issue_ids,context=[]):
                    #Get id of service order of support issue
                    order_ids=self.pool.get('df.issue.support.service.order').search(self.cr, self.uid,
                                     [('issue_support_id','=',issue['id']),
                                      ('so_result','=','solved')]) 
                   
                    order_ = self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, 
                                                                                     order_ids,context=[])
                    
                    order = self.pool.get('df.issue.service.order.base').browse(self.cr, self.uid, 
                                                                                     order_[0].issue_service_order_id.id,context=[])
                    if 'name' in order:
                        if order['name'] == "Respuesta dada por la Base de Conocimiento":  
                            sum_tiem_real += issue['solution_time']
                        else:                
                            act_ids=self.pool.get('df.issue.service.order.base.activity').search(self.cr, self.uid,
                                                                                   [('order_id','=',order['id']),('solved','=',True),
                                                                                     ('done', '=', True)])
                            for activ in self.pool.get('df.issue.service.order.base.activity').browse(self.cr, self.uid, 
                                                                                     act_ids,context=[]):
                                sum_tiem_real += activ['time_in_hours']
               
                if period == 'monthly':
                    hour_contract = line.quantity/12
                else:
                    hour_contract = line.quantity
                  
                           
                if sum_tiem_real > hour_contract:
                    d['client'] = contract.partner_id.name
                    d['product'] = line.line_product.name_template
                    d['quantity'] = round(hour_contract,2)                      
                    d['real_hour'] = round(sum_tiem_real,2)
                    d['exceedes_hour'] = round(sum_tiem_real - hour_contract,2)
                    obj = d
                    lista_obj.append(obj)     
#        
#        sql = """ select company_id, contract_id, product_id, client,
#                       product, contract_hour, real_hour, date 
#                       from df_hour_exceeded_view  """ 
#        
#        
#        self.cr.execute(sql)
#        data = self.cr.dictfetchall()
#        if len(data) == 0:
#            raise osv.except_osv(_("Warning !"), _("No data to display."))  
        
        return lista_obj
        
        
#        if form['company_id']:
#            issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, [('channel_id', '=', channel_id),                                                                                     
#                                                                                     ('date', '>=', initial_date), 
#                                                                                     ('date', '<=', end_date), 
#                                                                                     ('company_id', '=', form['company_id'][0])])   
#        else:         
#            issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, [('channel_id', '=', channel_id),                                                                                     
#                                                                                     ('date', '>=', initial_date), 
#                                                                                     ('date', '<=', end_date)])               
        
    
    
        
report_sxw.report_sxw('report.df.issue.support.hours.exceeded.contract.report', 'df.issue.support', 'df_suite/df_issue_support/report/df_issue_support_hour_exceeded_report.rml', parser=df_issue_support_hours_exceeded_contract_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
