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

class df_issue_support_by_channel_report(report_sxw.rml_parse):
    
    counter = 0
    total_counter = 0
    company_name = ''
    channel_name = ''
    contador = True
    
    _name='df.issue.support.by.channel.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_by_channel_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'issue_data': self.get_issue_data,
            'group_data': self.get_group_data,
            'get_total_count':self.get_total_count,
            'get_company':self.get_company,
            'inc_count':self.inc_count,
            'get_count':self.get_count,
            'get_channel':self.get_channel,
            'get_state':self.get_state,
            'get_company_name':self.get_company_name,
            'get_contador':self.get_contador,
            'save_company':self.save_company,
            'set_contador':self.set_contador
        })  
        
    def get_group_data(self, form):        
        v_initial_date = ""
        v_end_date = ""
        v_company_id = ""
        v_channel_id = ""
        
        if form['initial_date']:
            v_initial_date = "AND df_issue.date > to_date('"+ str(form['initial_date'])+"','YYYY-MM-DD')"
        if form['end_date']:
            v_end_date = " AND df_issue.date < to_date('"+ str(form['end_date']) +"','YYYY-MM-DD')" 
        if form['company_id'] :
            v_company_id = " AND res_company.id = " + str(form['company_id'][0])
        if form['channel_id'] :
            v_channel_id = " AND df_issue.channel_id = " + str(form['channel_id'][0])
                   
        sqlcompany = """ SELECT   res_company.id as company_id, res_company.name AS company
                  FROM  public.df_issue_support, public.df_issue,   public.res_partner, 
                        public.res_company,  public.crm_case_channel,  public.crm_case_section
                 WHERE  df_issue_support.partner_support_id = res_partner.id AND
                        df_issue.id = df_issue_support.issue_support_id AND  df_issue.company_id = res_company.id AND  
                        df_issue.section_id = crm_case_section.id AND crm_case_channel.id = df_issue.channel_id """ + v_initial_date + v_end_date + v_company_id + v_channel_id + """ ORDER BY res_company.name, crm_case_channel.name """ 
             
        self.cr.execute(sqlcompany)
        data_company = self.cr.dictfetchall()
        return data_company
    
    def get_company(self, form):         
        if form['company_id']:
            return "Company: " + form['company_id'][1]
        else:        
            return "" 
                
    def get_issue_data(self, form):
       
        self.reset_count() 
               
        v_initial_date = ""
        v_end_date = ""
        v_company_id = ""
        v_channel_id = ""
        if form['initial_date']:
            v_initial_date = "AND df_issue.date > to_date('"+ str(form['initial_date'])+"','YYYY-MM-DD')"
        if form['end_date']:
            v_end_date = " AND df_issue.date < to_date('"+ str(form['end_date']) +"','YYYY-MM-DD')" 
        if form['company_id'] :
            v_company_id = " AND res_company.id = " + str(form['company_id'][0])
          
        if form['channel_id'] :
            v_channel_id = " AND df_issue.channel_id = " + str(form['channel_id'][0])
        

        sql = """ SELECT   res_company.id as company_id, res_company.name AS company,  crm_case_channel.name AS channel, 
                           df_issue.description as description, crm_case_section.name AS section, 
                           res_partner.name AS partner,  df_issue.date as date,  df_issue.solution as solution, df_issue.state as state
                  FROM  public.df_issue_support, public.df_issue,   public.res_partner, 
                        public.res_company,  public.crm_case_channel,  public.crm_case_section
                 WHERE  df_issue_support.partner_support_id = res_partner.id AND
                        df_issue.id = df_issue_support.issue_support_id AND  df_issue.company_id = res_company.id AND  
                        df_issue.section_id = crm_case_section.id AND crm_case_channel.id = df_issue.channel_id """ + v_initial_date + v_end_date + v_company_id + v_channel_id + """ ORDER BY res_company.name, crm_case_channel.name """ 
             
        
        self.cr.execute(sql)
        issues = self.cr.dictfetchall()  
                                                                                  
#        if form['company_id']:
#            issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, [('channel_id', '=', channel_id),                                                                                     
#                                                                                     ('date', '>=', initial_date), 
#                                                                                     ('date', '<=', end_date), 
#                                                                                     ('company_id', '=', form['company_id'][0])])   
#        else:         
#            issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, [('channel_id', '=', channel_id),                                                                                     
#                                                                                     ('date', '>=', initial_date), 
#                                                                                     ('date', '<=', end_date)])
#        
#        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)     
          
        if issues:
            return issues
        else:
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return  
    
     
    def save_company(self,par):
        self.company_name = par  
        self.contador = True
    
    def get_company_name(self,par):
        return par
    
    def set_contador(self,par):
        self.contador = par  
        
    def get_contador(self, parchannel, parcompany):
        if self.company_name == parcompany and self.channel_name == parchannel:
            return 'False'
        else:
            self.company_name = parcompany
            self.channel_name = parchannel
            return 'True'
                 
     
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
    
    def get_state(self, state):        
        
        states_dict = {
            'draft': _("New"),
            'open': _("In Progress"),
            'cancel': _("Cancelled"),
            'done': _("Closed"),
            'pending': _("Pending")
        }
        return states_dict[state]
        
report_sxw.report_sxw('report.df.issue.support.by.channel.report', 'df.issue.support', 'df_suite/df_issue_support/report/df_issue_support_by_channel_report.rml', parser=df_issue_support_by_channel_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
