# -*- coding: utf-8 -*-
'''
Created on 06/11/2014
 
@author: sandor
'''

import time
import datetime
from report import report_sxw


class df_hr_occupational_cat(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_hr_occupational_cat, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time, 
            'get_data': self.get_data,
            'get_is_extended': self.get_is_extended,
            'get_qty_by_cat': self.get_qty_by_cat,
            'get_subtotal': self.get_subtotal,
            'get_extra_intraining_by_cat': self.get_extra_intraining_by_cat,
            'get_total_extra_intraining': self.get_total_extra_intraining,
            'get_grand_total_by_cat': self.get_grand_total_by_cat,
            'grand_total': self.grand_total ,  
            'total': self.total
        })
        self.temp_table = []     # stores the result of a query executed in the method get_data
        self.extra_intraining = { 'EJE':0,'DIS':0,'DIR':0,'TEC':0,'ADM':0,'SER':0,'OPR':0 }
        self.sub_totals = { 'EJE':0,'DIS':0,'DIR':0,'TEC':0,'ADM':0,'SER':0,'OPR':0 }
        self.total = 0

    def get_data(self):
        self.cr.execute(" \
                            SELECT \
                               dpt.name, \
                               SUM(job.no_occupied_job) AS sub_total \
                            FROM  \
                               hr_department AS dpt LEFT JOIN hr_job AS job on (job.department_id = dpt.id) \
                               LEFT JOIN df_hr_position AS pos on (job.position_id = pos.id) \
                            WHERE pos.is_training = False \
                            GROUP BY dpt.name \
                            ORDER BY dpt.name \
        ")
        departments = self.cr.dictfetchall()
          
        self.cr.execute(" \
                            SELECT \
                               dpt.name AS department, \
                               octg.code AS cod_cat_ocup, \
                               SUM(job.no_occupied_job) AS quantity \
                            FROM  \
                               hr_department AS dpt LEFT JOIN hr_job AS job on (job.department_id = dpt.id) \
                               LEFT JOIN df_hr_classifier_occupational_category AS octg on (job.occupational_cat_id = octg.id) \
                               LEFT JOIN df_hr_position AS pos on (job.position_id = pos.id) \
                            WHERE pos.is_training = False \
                            GROUP BY department,cod_cat_ocup \
                            ORDER BY department \
        ") 
        self.temp_table = self.cr.dictfetchall()  
        
        if self.localcontext['data']['extended'][0]['extended']: 
            # if the parameter @extended provided by the wizard is True
            # compute how many extra employees in training has been assigned to the company
            self._compute_extra_intraining()
            
        self._compute_subtotals()

        return departments 
    
    def _compute_subtotals(self):
        for vals in self.temp_table:
            self.sub_totals[vals['cod_cat_ocup']] += vals['quantity']
        return

    def _compute_extra_intraining(self):
        self.cr.execute(" \
                            SELECT \
                                octg.code AS cod_cat_ocup , \
                                SUM (job.no_occupied_job - job.no_approved_job) AS extra \
                            FROM hr_job AS job LEFT JOIN df_hr_position AS pos ON (job.position_id = pos.id) \
                            LEFT JOIN df_hr_classifier_occupational_category AS octg ON (job.occupational_cat_id = octg.id) \
                            WHERE pos.is_training = True  and (job.no_occupied_job > job.no_approved_job)\
                            GROUP BY octg.code \
                        ")              
        result = self.cr.dictfetchall()
        for rw in result:
            self.extra_intraining[rw['cod_cat_ocup']] = rw['extra']  
        return
    
    def get_is_extended(self):
        return self.localcontext['data']['extended'][0]['extended']
    
    def get_qty_by_cat(self, departm, ocup_cat):
        for vals in self.temp_table:
            if (vals['department'] == departm and vals['cod_cat_ocup'] == ocup_cat):
                return vals['quantity']
        return 0     
    
    def get_subtotal(self, ocup_cat):
        return self.sub_totals[ocup_cat]

    def total(self):
        for sub_tot in self.sub_totals.values():
            self.total += sub_tot
        return self.total
    
    def get_extra_intraining_by_cat(self, ocup_cat):
        return self.extra_intraining[ocup_cat]
    
    def get_total_extra_intraining(self):
        intr_exd_tot = 0
        for qnty in self.extra_intraining.values():
            intr_exd_tot += qnty
        self.total += intr_exd_tot
        return intr_exd_tot

    def get_grand_total_by_cat(self, ocup_cat):
        return self.sub_totals[ocup_cat] + self.extra_intraining[ocup_cat]

    def grand_total(self):
        return self.total
    
    
report_sxw.report_sxw('report.occupational_cat_report',           #report name
                      'hr.department',                      # report model  
                      'addons/df_hr/report/df_hr_occupational_cat.rml',  # address of the report (.rml)
                      parser=df_hr_occupational_cat, header=True) 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
