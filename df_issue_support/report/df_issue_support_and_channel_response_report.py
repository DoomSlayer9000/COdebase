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

class df_issue_support_and_channel_response_report(report_sxw.rml_parse):
    
    counter = 0
    total_counter = 0
    
    _name='df.issue.support.channel.response.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_support_and_channel_response_report, self).__init__(cr, 
                                                uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'issue_data': self.get_issue_data,
            'act_data': self.get_act_data,
            'get_total_count':self.get_total_count,
            'inc_count':self.inc_count,
            'get_count':self.get_count,
            'get_channel':self.get_channel
        })  
        
    def get_issue_data(self, form):       
         
        initial_date = form['initial_date']
        end_date = form['end_date']
        
        sql="""SELECT  issue.id FROM df_issue_support issue  
               WHERE issue.id in (
                      SELECT  issue_support_id FROM df_issue_support_service_order 
                )"""
        
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        id_list = []
        for element in data: 
            id_list.append(element['id'])
        
        issues_id = self.pool.get('df.issue.support').search(self.cr, 
            self.uid, [('date', '>=', initial_date), ('date', '<=', end_date),('id','in',id_list)])
         
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id) 
                         
        if issues:
            return issues
        else:
            raise except_osv(_('Report Message'),_('No available data to such criteria !!'))
            return 
    
    def get_act_data(self, issue):
        
        self.reset_count()
        res = []        
        
        channel_id = self.pool.get('crm.case.channel').search(self.cr, 
                                                              self.uid, [])
        order_id = self.pool.get('df.issue.support.service.order').search(self.cr, 
                                    self.uid, [('issue_support_id', '=', issue.id)])
        
        orders = self.pool.get('df.issue.support.service.order').browse(self.cr, self.uid, order_id)  
        
        base_order_ids = []
        for order_ in orders:
            base_order_ids.append(order_.issue_service_order_id["id"]) 
             
        for channel in self.pool.get('crm.case.channel').browse(self.cr,
                                                        self.uid, channel_id):
            
            list_channel = {'channel': '',  'amount': 0}
            
            activ = self.pool.get('df.issue.service.order.base.activity').search(self.cr, 
                                                                   self.uid, 
                            [('order_id', '=', base_order_ids), 
                             ('channel_response_id','=', channel.id)], 
                             count=True)
            if activ<>0:
                list_channel['channel'] = channel.name
                list_channel['amount'] = activ
                if not list_channel in res:
                    res.append(list_channel)   
                
        return res        
     
    def inc_count(self, value):
        self.counter = self.counter + value  
        self.total_counter = self.total_counter + value   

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
        
report_sxw.report_sxw('report.df.issue.support.channel.response.report', 
    'df.issue.support', 
    'df_suite/df_issue_support/report/df_issue_support_and_channel_response_report.rml', 
    parser=df_issue_support_and_channel_response_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
