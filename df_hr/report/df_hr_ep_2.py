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


class ep_2(report_sxw.rml_parse):
    count = 0
    desc = 0   
    def __init__(self, cr, uid, name, context):
        super(ep_2, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                  'cr':self.cr,
                                  'uid':self.uid,
                                  'get_movement':self.get_movement,
                                  'get_value_movement':self.get_value_movement,
                                  'get_no':self.get_no,                                  
                                  })
        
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
        return result
    
    def get_no(self):
        result = {}
        if self.desc <= self.count:
            self.desc = self.desc + 1
            result['no'] = self.desc
        return result
            
        
     
report_sxw.report_sxw('report.EP_2',                    #nombre del reporte
                      'hr.employee',                 #model de la cual se toman los datos del reporte 
                      'df_hr/report/df_hr_ep_2.rml',    #direccion del reporte .rml
                      parser=ep_2, header= 'internal landscape') #

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

