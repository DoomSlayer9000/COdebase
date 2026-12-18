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

class df_issue_problem_by_category_report(report_sxw.rml_parse):
    
    counter = 0
    totalcounter = 0
    
    _name='df.issue.problem.by.category.report'
    
    def __init__(self, cr, uid, name, context=None):
        super(df_issue_problem_by_category_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'group_data':self.get_group_data,
            'problem_data': self.get_problem_data,
            'get_totalcount':self.get_totalcount,
            'inc_count':self.inc_count,
            'get_count':self.get_count,
            'get_type':self.get_type,
        })
        
    def get_group_data(self, form):
        #list = [1,2]
        list_ = []
        #TODO Change form assign to active_ids to solve the generic report problem         
        list_.append(form['product_id'][0])
        
        to_return = self.pool.get('product.product').browse(self.cr, self.uid, list_)
        return to_return
        
    def get_problem_data(self, form , product_id):
       
        self.reset_count() 
        initial_date = form['initial_date'] 
        end_date = form['end_date'] 
        issues_id = self.pool.get('df.issue.support').search(self.cr, self.uid, [('product_id', '=', product_id)])
                
        problems_id = self.pool.get('df.issue.problem').search(self.cr, self.uid, [('creation_date', '>=', initial_date), ('creation_date', '<=', end_date)])
        
        to_ret = []
        
        for prob in self.pool.get('df.issue.problem').browse(self.cr, self.uid, problems_id):
            for prob_issue in prob.issues_ids:
                if prob_issue.id in issues_id:
                    if prob not in to_ret:
                        to_ret.append(prob)
                                                
        if to_ret:
            return to_ret
        else:
            raise except_osv(_('Report Message' ),_('No available data to such criteria !!'))
            return
    
     
    def inc_count(self):
        self.counter = self.counter + 1  
        self.totalcounter = self.totalcounter + 1   

    def get_count(self):
        return self.counter
                    
    def reset_count(self):
        self.counter = 0
    
    def get_totalcount(self):
        return self.totalcounter
    
    def get_type(self, type_):            
        type_dict = {
            'improvement': _('Improvement'),
            'defect': _('Defect')                   
        }
        return type_dict[type_]       
        
report_sxw.report_sxw('report.df.issue.problem.by.category.report', 'df.issue.problem', 'df_suite/df_issue_problem/report/problem_by_category_report.rml', parser=df_issue_problem_by_category_report, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

