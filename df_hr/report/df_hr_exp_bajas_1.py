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
from datetime import datetime, date, time
from report import report_sxw


class exp_bajas_1(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(exp_bajas_1, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                    'cr':self.cr,
                                    'uid':self.uid,
                                    'get_title':self.get_title,
                                    'get_marital':self.get_marital,                                    
                                  })
    
    def get_title(self,cr,uid,employee_id):
        
        result = {}
        obj_employee = self.pool.get('hr.employee')        
        emp_profession_ids = obj_employee.read(cr,uid,employee_id,['profession_ids'])['profession_ids']
        
        obj_emp_profession = self.pool.get('df.hr.employee.profession')
              
        for profession in obj_emp_profession.browse(cr,uid,emp_profession_ids): 
            if profession.base_title:
                obj_acad_title = self.pool.get('df.hr.classifier.academic.title')
                name = obj_acad_title.read(cr,uid,profession.academic_title_id.id,['name'])
                result['name'] = str(name['name'])
                year = profession.date_record[0:4]
                result['year'] = year                 
                break              
        return result
    
    def get_marital(self,cr,uid,employee_id):
        
        result = {}
        obj_employee = self.pool.get('hr.employee')        
        emp_marital = obj_employee.read(cr,uid,employee_id,['marital'])['marital']
        
        
     
report_sxw.report_sxw('report.Exp_bajas_1',                    #nombre del reporte
                      'hr.employee',                 #model de la cual se toman los datos del reporte 
                      'df_hr/report/df_hr_exp_bajas_1.rml',    #direccion del reporte .rml
                      parser=exp_bajas_1, header= 'internal landscape') #

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

