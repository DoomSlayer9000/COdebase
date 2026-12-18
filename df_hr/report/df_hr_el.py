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


class el(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(el, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                    'cr': cr,
                                    'uid': uid,                                    
                                    'get_birthday':self.get_birthday,
                                    'get_gender':self.get_gender,
                                    'get_base_title':self.get_base_title,
                                    'get_movement':self.get_movement,
                                    'get_value_movement':self.get_value_movement,
                                    'get_other_payment':self.get_other_payment,
                                    'get_no':self.get_no, 
                                  })
            
    def get_birthday(self,cr,uid,employee_id): 
        result = {}              
        birthday = self.pool.get('hr.employee').read(cr,uid, employee_id, ['birthday'])['birthday']
        result['day'] = birthday[8:10]
        result['month'] = birthday[5:7]
        result['year'] = birthday[0:4]
        return result
    
    def get_gender(self,cr,uid,employee_id):
        result = {}
        gender = self.pool.get('hr.employee').read(cr,uid, employee_id, ['gender'])['gender']
        if gender == 'female':
            result['fem'] = 'X'
        if gender == 'male':
            result['mal'] = 'X'
        return result
    
    def get_base_title(self,cr,uid,employee_id):
        result = {}
        obj_profession = self.pool.get('df.hr.employee.professions')
        proffesions_ids = obj_profession.search(cr,uid,[('employee_id','=',employee_id),('base_title','=',True)])
        if proffesions_ids:
            obj_proff = obj_profession.browse(cr,uid,proffesions_ids[0])
            result['name'] = obj_proff.academic_title_id.name
            result['day']= obj_proff.date_record[8:10]
            result['month']= obj_proff.date_record[5:7]
            result['year']= obj_proff.date_record[0:4]
        return result 
    
    def get_movement(self,cr,uid,employee_id):
        result = []
        obj_mov = self.pool.get('df.hr.payroll.movement')
        movement_ids = obj_mov.search(cr,uid,[('employee_id','=',employee_id),('type_id.code','in',['1','2'])], order='id')
        self.count = 0
        self.desc = 0
        for mov in movement_ids:
            self.count = self.count +1
            result.append(mov)
        return result
    
    def get_value_movement(self,cr,uid,mov_id):
        result = {}
        obj_mov = self.pool.get('df.hr.payroll.movement').browse(cr,uid,mov_id)
        day = obj_mov.date[8:10]
        month = obj_mov.date[5:7]
        year = obj_mov.date[0:4]       
        if obj_mov.type_id.code == '1':            
            result['alta']={'day':day, 'month':month,'year':year}            
        elif obj_mov.type_id.code == '2':
            result['baja']={'day':day, 'month':month,'year':year}
        result['company']=obj_mov.employee_id.company_id.name
        result['position']=obj_mov.position_id
        result['oc']=obj_mov.occupational_cat_id
        result['ge']= obj_mov.salarial_group_id
        result['bs']=obj_mov.basic_salary
        result['ss']=obj_mov.salary_scale_id
        return result
    
    def get_other_payment(self,cr,uid,mov_id):        
        total = 0
        obj_mov = self.pool.get('df.hr.payroll.movement').browse(cr,uid,mov_id)             
        other_payment_ids = obj_mov.other_payment_ids        
        for record in other_payment_ids:
            total = total + record.amount
        return total
    
    def get_no(self):
        result = {}
        if self.desc <= self.count:
            self.desc = self.desc + 1
            result['no'] = self.desc
        return result     
        
     
report_sxw.report_sxw('report.EL',                    #nombre del reporte
                      'hr.employee',                 #model de la cual se toman los datos del reporte 
                      'df_hr/report/df_hr_el.rml',    #direccion del reporte .rml
                      parser=el, header= 'internal landscape') #

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

