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


class ep_1(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(ep_1, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                    'cr': cr,
                                    'uid': uid,
                                    'get_mother_name': self.get_mother_name,
                                    'get_father_name': self.get_father_name,
                                    'get_birthday':self.get_birthday,
                                    'get_gender':self.get_gender,
                                    'get_scholarly_level':self.get_scholarly_level,
                                    'get_family':self.get_family,
                                    
                                  })
        
    def get_mother_name(self,cr,uid,employee_id):
        result = ''
        obj_kinship = self.pool.get('df.hr.employee.kinship')
        obj_relative = self.pool.get('df.hr.classifier.employee.relative') 
        family_ids = self.pool.get('hr.employee').read(cr,uid, employee_id, ['family_ids'])['family_ids']
        for fam in family_ids: 
            relative_id = obj_kinship.read(cr,uid,fam,['relative_id'])['relative_id']
            if relative_id[1] == 'Madre':
                if result == '':
                    result = str(obj_kinship.read(cr,uid,fam,['name'])['name'])  
                else:
                    result = result + ',' + str(obj_kinship.read(cr,uid,fam,['name'])['name'])
        return result
    
    def get_father_name(self,cr,uid,employee_id):
        result = ''
        obj_kinship = self.pool.get('df.hr.employee.kinship')
        obj_relative = self.pool.get('df.hr.classifier.employee.relative') 
        family_ids = self.pool.get('hr.employee').read(cr,uid, employee_id, ['family_ids'])['family_ids']
        for fam in family_ids: 
            relative_id = obj_kinship.read(cr,uid,fam,['relative_id'])['relative_id']
            if relative_id[1] == 'Padre':
                if result == '':
                    result = str(obj_kinship.read(cr,uid,fam,['name'])['name'])  
                else:
                    result = result + ',' + str(obj_kinship.read(cr,uid,fam,['name'])['name'])
        return result
    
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
    
    def get_scholarly_level(self,cr,uid,employee_id):       
        result = {}
        obj_employee = self.pool.get('hr.employee')
        obj_scholarly_level = self.pool.get('df.hr.classifier.scholarly.level') 
        scholarly_level_id = self.pool.get('hr.employee').read(cr,uid, employee_id, ['scholarly_level_id'])['scholarly_level_id']
        if scholarly_level_id[0]:
            code = obj_scholarly_level.read(cr,uid,scholarly_level_id[0],['code'])['code']
            if code: 
                if code == 'sg':
                    result['sg'] = 'X' 
                if code == 'ng':
                    result['ng'] = 'X'
                if code == 'dg':
                    result['dg'] = 'X'  
        return result  
    
    def get_family(self,cr,uid,family_id):
        result = {} 
        read = self.pool.get('df.hr.employee.kinship').read(cr,uid,family_id,['birthday','connivance'])            
        result['day'] = read['birthday'][8:10]
        result['month'] = read['birthday'][5:7]
        result['year'] = read['birthday'][0:4]
        if read['connivance']:
            result['connivance'] = 'X'
        else:
            result['no']  = 'X'                     
        return result    
        
     
report_sxw.report_sxw('report.EP_1',                    #nombre del reporte
                      'hr.employee',                 #model de la cual se toman los datos del reporte 
                      'df_hr/report/df_hr_ep_1.rml',    #direccion del reporte .rml
                      parser=ep_1, header= 'internal landscape') #

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

