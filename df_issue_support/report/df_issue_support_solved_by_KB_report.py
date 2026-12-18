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

class df_issue_support_solved_by_KB_report(report_sxw.rml_parse):
    
    counter = 0
    total_counter = 0
    issues = []
    partners_id = []
        
    _name='df.issue.support.solved.by.KB.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_solved_by_KB_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
#            'group_data':self.get_group_data,
            'issue_data': self.get_issue_data,
            'get_company':self.get_company,
            'get_total_count':self.get_total_count,
            'inc_count':self.inc_count,
            'get_issue_solution':self.get_issue_solution,
            'get_count':self.get_count
        })   
        
#    def get_group_data(self, form):          
#        initial_date = form['initial_date']
#        end_date = form['end_date']
#        s_order_ids = self.pool.get('df.issue.support.service.order').search(self.cr, 
#                                                                             self.uid, 
#                                                                             [('name', '=', "Respuesta dada por la Base de Conocimiento")])  
#               
#        for serv_order in self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, s_order_ids):
#            dict_to_store = {'id':serv_order.issue_support_id.id, 'partner':serv_order.issue_support_id.partner_support_id.id}
#            if dict_to_store not in self.issues:
#                if form['company_id']:
#                    if serv_order.issue_support_id.company_id.id == form['company_id'][0]:
#                        if serv_order.issue_support_id.date >= initial_date and serv_order.issue_support_id.date <= end_date:
#                            self.issues.append(dict_to_store)
#                            if serv_order.issue_support_id.partner_support_id.id not in self.partners_id:
#                                self.partners_id.append(serv_order.issue_support_id.partner_support_id.id)
#                else:
#                    if serv_order.issue_support_id.date >= initial_date and serv_order.issue_support_id.date <= end_date:
#                        self.issues.append(dict_to_store)
#                        if serv_order.issue_support_id.partner_support_id.id not in self.partners_id:
#                                self.partners_id.append(serv_order.issue_support_id.partner_support_id.id)
#                
#        to_return = self.pool.get('res.partner').browse(self.cr, self.uid, self.partners_id)
#        return to_return
        
#    def get_issue_data(self, form, partner_id):       
#        self.reset_count()
#        
#        issues_id = []
#        
#        for issue in self.issues:
#            if issue['partner'] == partner_id:
#                issues_id.append(issue['id'])
#                
#        issues_to_ret = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)  
#        
#        if issues_to_ret: 
#            return issues_to_ret
#        else: 
#            raise except_osv(_("""Error !"""),_('No available data to such criteria !!'))
#            return 
    def get_issue_data(self, form):       
        self.reset_count()
        initial_date = form['initial_date']
        end_date = form['end_date']
        issues_id = []
        
        s_order_ids = self.pool.get('df.issue.support.service.order').search(self.cr, 
                                                                             self.uid, 
                                                                             [('name', '=', "Respuesta dada por la Base de Conocimiento")],order='issue_support_id' ) #,order='issue_support_id.partner_support_id.id' 
               
        s=''       
        for serv_order in self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, s_order_ids):            
            if serv_order.issue_support_id.id not in issues_id:
                if form['company_id']:
                    if serv_order.issue_support_id.company_id.id == form['company_id'][0]:
                        if serv_order.issue_support_id.date >= initial_date and serv_order.issue_support_id.date <= end_date:
                            issues_id.append(serv_order.issue_support_id.id) 
                            s= s+ str(serv_order.issue_support_id.id) + ','   
                                                 
                else:
                    if serv_order.issue_support_id.date >= initial_date and serv_order.issue_support_id.date <= end_date:
                            issues_id.append(serv_order.issue_support_id.id)
                            s= s+ str(serv_order.issue_support_id.id) + ','
        s= s + '0'     
                
#        issues_to_ret = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)
         
#        tup = tuple(issues_id)
#        s = ",".join(tup)
        sql = """ SELECT   df_issue.ref,  res_partner.name as partner,   df_issue.description, 
                  product_product.name_template as product, res_users.name as user, df_issue.date, 
                  df_issue.solution_date, df_issue.solution_time, df_issue_support.id as id
                  FROM  public.df_issue_support, public.df_issue, public.res_partner, 
                        public.product_product, public.res_users
                  WHERE df_issue_support.partner_support_id = res_partner.id AND
                        df_issue_support.product_id = product_product.id AND
                        df_issue.id = df_issue_support.issue_support_id AND
                        df_issue.receives_id = res_users.id AND df_issue_support.id in (""" + s +  """) order by res_partner.name, product_product.name_template """ 
             
        
        self.cr.execute(sql)
        issues_to_ret = self.cr.dictfetchall()
        
        
        if issues_to_ret: 
            return issues_to_ret
        else: 
            raise except_osv(_("""Error !"""),_('No available data to such criteria !!'))
            return 
    
    
    def get_issue_solution(self, issue_id):   
        to_return = ""    
        issue = self.pool.get('df.issue.support').browse(self.cr, self.uid, issue_id)
        for resp in issue.response_ids:
            to_return += resp.name + "\n"
        return to_return
        
        
    def get_company(self, form):         
        if form['company_id']:
            return _("Company: ") + form['company_id'][1]
        else:        
            return "" 
     
    def inc_count(self):
        self.counter = self.counter + 1  
        self.total_counter = self.total_counter + 1   

    def get_count(self):
        return self.counter
                    
    def reset_count(self):
        self.counter = 0
    
    def get_total_count(self):
        return self.total_counter    
        
report_sxw.report_sxw('report.df.issue.support.solved.by.KB.report', 'df.issue.support', 'df_suite/df_issue_support/report/df_issue_support_solved_by_KB_report.rml', parser=df_issue_support_solved_by_KB_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

