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

from df_issue_support import JasperDataParser
from jasper_reports import jasper_report
import pooler
import time, datetime
import base64
import os

class df_issue_support_by_product_jasper(JasperDataParser.JasperDataParser):
    def __init__(self, cr, uid, ids, data, context):
        super(df_issue_support_by_product_jasper, self).__init__(cr, uid, ids, data, context)

    def generate_data_source(self, cr, uid, ids, data, context):
        return 'records'

    def generate_parameters(self, cr, uid, ids, data, context):
        form = data['form']
        from_date = form['initial_date']
        to_date = form['end_date']
        return {
                    'from_date': from_date,
                    'to_date': to_date,        
                    'current_date': time.strftime('%Y-%m-%d'),  
                }

    def generate_properties(self, cr, uid, ids, data, context):
        return {}

    def generate_records(self, cr, uid, ids, data, context):         
        result=[]
        states_dict = {
            'draft': "Nuevo",
            'open': "En Progreso",
            'cancel': "Cancelado",
            'done': "Cerrado",
            'pending': "Pendiente"
        }
        form = data['form']
        from_date = form['initial_date']
        to_date = form['end_date']
        
        crit_list=[] # Create an empty list to use as a filter criteria in the orm.search method
        # Fill the above list with the parameters received from the wizard 
        if form['initial_date']:
            crit_list.append(('date', '>=', form['initial_date']))
        if form['end_date']:
            crit_list.append(('date', '<=', form['end_date']))
        if form['product_id']:
            crit_list.append(('product_id', '=', form['product_id'][0]))        
        if form['company_id']:
            crit_list.append(('company_id', '=', form['company_id'][0]))
               
        issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, crit_list)            
        issues = self.pool.get('df.issue.support').browse(self.cr, self.uid, issues_id)    
                
        for issue in issues:
            data={                               
                    'description': issue.description,   
                    'date': issue.date,
                    'company': issue.company_id.name,               
                    'partner': issue.partner_support_id.name,   
                    'product': issue.product_id.name_template,
                    'state': states_dict[issue.state],
                    'department': issue.section_id.name,                    
                }
            result.append(data)
        print result
        result = sorted(result, key=lambda d: (d['company'],d['product']))
        return result

jasper_report.report_jasper('report.df.issue.support.by.product.jasper.report', 'df.issue.support', parser=df_issue_support_by_product_jasper)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

