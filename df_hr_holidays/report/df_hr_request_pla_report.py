#-*- coding:utf-8 -*-
import time
from osv import osv
from report import report_sxw
from datetime import datetime, date, timedelta
import addons
from df_hr import *
from df_hr_timesheet import df_hr_shift_resource_calendar_change

class df_hr_request_pla_report(report_sxw.rml_parse):
    """
        Desoft's solution to print the report of request of planned holidays.
    """
    def __init__(self, cr, uid, name, context=None):
        super(df_hr_request_pla_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                  'cr': cr,
                                  'uid': uid,
                                  'get_start_date': self.get_start_date,
                                  'get_end_date': self.get_end_date,
                                  'get_coalesce': self.get_coalesce,
                                  'get_reporting_date': self.get_reporting_date,
                                  'get_business_days': self.get_business_days,
        })

    def get_start_date(self,start_date):
        """
             Return the starting date of the report separated in year, month and day.

            :param self: the self object of class Python,
            :param start_date: Start date.

            :return: dictionary with
                * keys: Keys of year, month, day
                * values: Value as appropriate

        """
        date_start = datetime.strptime(start_date, '%Y-%m-%d')
        res ={}
        res['year'] =date_start.year
        res['month']=date_start.month
        res['day']=date_start.day
        if res:
            return res
        else:
            return False

    def get_end_date(self,end_date):
        """
             Return the end date of the report separated in year, month and day.

            :param self: the self object of class Python,
            :param end_date: End date.

            :return: dictionary with
                * keys: Keys of year, month, day
                * values: Value as appropriate

        """
        date_end = datetime.strptime(end_date, '%Y-%m-%d')
        res ={}
        res['year'] =date_end.year
        res['month']=date_end.month
        res['day']=date_end.day
        if res:
            return res
        else:
            return False

    def get_reporting_date(self,reporting_date):
        """
             Return the reporting date of the report separated in year, month and day.

            :param self: the self object of class Python,
            :param end_date: End date.

            :return: dictionary with
                * keys: Keys of year, month, day
                * values: Value as appropriate

        """
        date_reporting = datetime.strptime(reporting_date, '%Y-%m-%d')
        res ={}
        res['year'] =date_reporting.year
        res['month']=date_reporting.month
        res['day']=date_reporting.day
        if res:
            return res
        else:
            return False

    def get_coalesce(self,cr,uid,end_date,employee_id):
        """
             Return the date from incorporation the center.

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param end_date: End date.
             :param employee_id: ID of the employee.

            :return: Date from incorporation the center in format string.

        """
        obj_holidays_timesheet = self.pool.get('df.hr.holidays.timesheet')
        if obj_holidays_timesheet:
           return obj_holidays_timesheet.get_coalesce_holidays(cr,uid,end_date,employee_id)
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
            return str(date_coalesce.day) + '/' + str(date_coalesce.month) + '/' + str(date_coalesce.year)
        else:
            return False

    def get_business_days(self,cr,uid,date_start,date_end,company_id):
        """
             Return the working days between the date start and the date end

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param date_start: Start date.
             :param end_date: End date.
             :param company_id: ID of the company.

            :return: Working days between the date start and the date end.

        """
        if date_start and date_end:
            date_start = datetime.strptime(date_start,"%Y-%m-%d")
            date_end = datetime.strptime(date_end,"%Y-%m-%d")
            business_days = self.pool.get('res.company').workable_days_amount(cr,uid,company_id,date_start.year,date_start,date_end)
            return business_days
        else:
            return False

dir = addons.get_module_path("df_hr_holidays")+'/report/df_hr_holidays_pla_report.rml'
report_sxw.report_sxw('report.df_hr_request_pla_report',          #nombre del reporte
                      'df.hr.holidays.vacation.request',                        #model de la cual se toman los datos del reporte
                      dir,                                  #direccion del reporte .rml
                      parser=df_hr_request_pla_report)
