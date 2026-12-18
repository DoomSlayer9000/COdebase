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
from datetime import datetime, date, time, timedelta
from report import report_sxw
from df_hr import *

class df_hr_not_sc_4_04(report_sxw.rml_parse):
    """
        Desoft's solution to print the report of medical certificate.
    """  
    def __init__(self, cr, uid, name, context):
        super(df_hr_not_sc_4_04, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                  'cr': cr,
                                  'uid': uid,                                  
                                  'get_cause': self.get_cause,
                                  'get_hours_pay': self.get_hours_pay, 
                                  'get_hours': self.get_hours,
                                  'get_record':self.get_record,
                                  'get_days':self.get_days,
                                  'get_days_pay':self.get_days_pay,                               
                                  })
        
    def get_cause(self,obj_mc):
        """
         Return the cause of the medical certificate. 
        
        :param self: the self object of class Python,                       
        :param obj_mc: Object of the model.            
        
        :return: dictionary with
            * keys: Keys of disease, work_accident, common_accident
            * values: Value as appropriate
        
        """
        result = {}        
        if obj_mc.disease:
            result['disease'] = 'X'
            result['work_accident'] = '_'
            result['common_accident'] = '_'
        if obj_mc.work_accident:             
            result['work_accident'] = 'X'
            result['disease'] = '_'
            result['common_accident'] = '_'
        if obj_mc.accident and obj_mc.common:             
            result['common_accident'] = 'X'
            result['work_accident'] = '_'
            result['disease'] = '_' 
        return result 
    
    def get_hours_pay(self,cr,uid,start_date,end_date):
        """
         Return the quantity of hours of incidence by way of medical certificate between two dates. 
        
        :param self: the self object of class Python,                       
        :param cr: the current row, from the database cursor,
        :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.           
        :param start_date: Start date. 
        :param end_date: End date.            
        
        :return: Quantity of hours of incidence by way of medical certificate
        
        """
        result = 0.0
        cr.execute ("SELECT sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end)\
                        FROM public.df_hr_timesheet_incidence tsi \
                        WHERE tsi.date between %s and %s \
                          AND tsi.reason_code = 'CM'",(start_date,end_date))
        result = cr.fetchone()[0]
        return result  
        
    def get_hours(self,cr,uid,start_date,end_date):
         """
         Return the quantity of hours of incidence by way of 
         medical certificate and scarcity between two dates. 
        
        :param self: the self object of class Python,                       
        :param cr: the current row, from the database cursor,
        :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.           
        :param start_date: Start date. 
        :param end_date: End date.            
        
        :return: Quantity of hours of incidence by way of medical certificate and scarcity between two dates.
        
        """
         result = 0.0
         cr.execute ("SELECT sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end)\
                        FROM public.df_hr_timesheet_incidence tsi \
                        WHERE tsi.date between %s and %s \
                          AND tsi.reason_code in ('CM','CAR')",(start_date,end_date))
         result = cr.fetchone()[0]
         return result
     
    def get_days(self,cr,uid,start_date,end_date):
         """
         Return the quantity of days between two dates. 
        
        :param self: the self object of class Python,                       
        :param cr: the current row, from the database cursor,
        :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.           
        :param start_date: Start date. 
        :param end_date: End date.            
        
        :return: Quantity of days between two dates.
        
        """
         result = 0.0
         start_date = datetime.strptime(start_date,"%Y-%m-%d").date()
         end_date = datetime.strptime(end_date,"%Y-%m-%d").date()
         result = (end_date - start_date) + timedelta(days=1)
         return result.days
     
    def get_days_pay(self,cr,uid,end_date,cert):
        """
         Return the total of days to pay.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.         
         :param end_date: End date.                                 
         :param context: additional data from the view.
            
         :return: Total of days to pay.      
       """
        result = 0.0
        pay_from_tmp = datetime.strptime(cert.pay_from,"%Y-%m-%d")
        end_date = datetime.strptime(end_date,"%Y-%m-%d")
        working_schedule_id = self.pool.get('hr.employee').browse(cr,uid,cert.employee_id.id).working_schedule_id.id
        while pay_from_tmp.date() <= end_date.date():
           shift_ids =  df_hr_job_schedule.get_shift_date(self,cr,uid,working_schedule_id,str(pay_from_tmp.date()))                                                   
           if shift_ids:
               shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_ids[0])
               if shift.worked_time != 0:
                   result += 1
           pay_from_tmp  = pay_from_tmp + timedelta(days = 1)          
        return result 
     
    def get_record(self,cr,uid,obj_mc):
        """
         Return like record of certificate I medicate for the report from the starting date 
         of the certificate to this date end of the period.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.         
         :param obj_mc: Object of the model.                                 
        
            
         :return: List that at each position he has a dictionary with 
             * keys: Keys of start_date, end_date
             * values: Value as appropriate      
       """
        records = []        
        obj_pay_period = self.pool.get('df.hr.pay.period')
        obj_mc_date_start = datetime.strptime(obj_mc.start_date_certificate,"%Y-%m-%d").date()
        obj_mc_date_end = datetime.strptime(obj_mc.end_date_certificate,"%Y-%m-%d").date()
        if obj_pay_period:            
            cr.execute("SELECT id FROM public.df_hr_pay_period pp\
                       WHERE (pp.end_date >= %s AND pp.end_date < %s) OR (pp.start_date <= %s AND pp.end_date >= %s)",(obj_mc_date_start,obj_mc_date_end,obj_mc_date_start,obj_mc_date_end))
            
            pay_period = obj_pay_period.browse(cr,uid,cr.fetchone()[0])
            
            end_date = datetime.strptime(pay_period.end_date,"%Y-%m-%d")
            if end_date.date() < obj_mc_date_end:
                records.append({'start_date':str(obj_mc_date_start),'end_date':pay_period.end_date})
                end_date += timedelta(days=1)
                records.append({'start_date':str(end_date.date()),'end_date':str(obj_mc_date_end)})
            else:
                records.append({'start_date':str(obj_mc_date_start),'end_date':str(obj_mc_date_end)})
        else:
            records.append({'start_date':str(obj_mc_date_start),'end_date':str(obj_mc_date_end)})
        return records       
     
report_sxw.report_sxw('report.Not_sc_4_04',                    #nombre del reporte
                      'df.hr.subsidy.medical.certificate',                 #model de la cual se toman los datos del reporte 
                      'df_hr_subsidy/report/df_hr_not_sc_4_04.rml',    #direccion del reporte .rml
                      parser=df_hr_not_sc_4_04, header= 'internal landscape') #

