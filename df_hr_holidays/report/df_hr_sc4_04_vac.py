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


class df_hr_sc4_04_vac(report_sxw.rml_parse):
      
    def __init__(self, cr, uid, name, context):
        super(df_hr_sc4_04_vac, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                  'cr': cr,
                                  'uid': uid, 
                                  'get_coalesce': self.get_coalesce,
                                  'get_record':self.get_record,                                                                
                                  })
        
    def get_coalesce(self,cr,uid,end_date,employee_id):
        result = {}
        obj_holidays_timesheet = self.pool.get('df.hr.holidays.timesheet')
        if obj_holidays_timesheet:
           date = obj_holidays_timesheet.get_coalesce_holidays(cr,uid,end_date,employee_id)
           div = date.split('/')
           result['day'] = div[0] 
           result['month'] = div[1]
           result['year'] = div[2]  
        elif end_date:
            date_coalesce = datetime.strptime(end_date, '%Y-%m-%d')+timedelta(days=1)
            date = False
            obj_emp = self.pool.get('hr.employee')
            obj_contract = self.pool.get('hr.contract')
            while(date==False):                
                contract_id = obj_emp.read(cr,uid,employee_id,['contract_id'])['contract_id'][0] 
                work_day_off=False
                if contract_id:
                    job_id=obj_contract.read(cr,uid,contract_id,['job_id'])['job_id']
                    if job_id:
                        work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off'] 
                    read = obj_contract.read(cr,uid,contract_id,['working_hours'])                
                    work_schedule_id = read['working_hours'][0]                
                    shift_id = df_hr_job_schedule.get_shift_date(self,cr, uid, work_schedule_id, str(date_coalesce.date()), context=None)
                    if shift_id and shift_id[0]:
                            worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']   
                            if worked_time != 0 or work_day_off:
                                date_coalesce = date_coalesce.date()
                                date = True
                else:
                    date_coalesce = date_coalesce + timedelta(days=1)
            result['day'] = str(date_coalesce.day) 
            result['month'] = str(date_coalesce.month)
            result['year'] = str(date_coalesce.year)
        else:
            return False
        return result
    
    def get_record(self,cr,uid,hol):
        records = []        
        obj_pay_period = self.pool.get('df.hr.pay.period')
        hol_date_start = datetime.strptime(hol.date_start,"%Y-%m-%d").date()
        hol_date_end = datetime.strptime(hol.date_end,"%Y-%m-%d").date()
        if obj_pay_period:            
            cr.execute("SELECT id FROM public.df_hr_pay_period pp\
                       WHERE (pp.end_date >= %s AND pp.end_date < %s) OR (pp.start_date <= %s AND pp.end_date >= %s)",(hol_date_start,hol_date_end,hol_date_start,hol_date_end))
            
            pay_period = obj_pay_period.browse(cr,uid,cr.fetchone()[0])
            
            end_date = datetime.strptime(pay_period.end_date,"%Y-%m-%d")
            if end_date.date() < hol_date_end:
                records.append({'start_date':str(hol_date_start),'end_date':pay_period.end_date})
                end_date += timedelta(days=1)
                records.append({'start_date':str(end_date.date()),'end_date':str(hol_date_end)})
            else:
                records.append({'start_date':str(hol_date_start),'end_date':str(hol_date_end)})
        else:
            records.append({'start_date':str(hol_date_start),'end_date':str(hol_date_end)})
        return records
     
report_sxw.report_sxw('report.Not_sc4_04_vac',                    #nombre del reporte
                      'df.hr.holidays.vacation.request',                 #model de la cual se toman los datos del reporte 
                      'df_hr_holidays/report/df_hr_sc4_04_vac.rml',    #direccion del reporte .rml
                      parser=df_hr_sc4_04_vac, header= 'internal landscape') #

