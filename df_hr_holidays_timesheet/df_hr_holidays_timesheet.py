# -*- coding: utf-8 -*-
from osv import fields, osv
from df_hr_timesheet import df_hr_shift_resource_calendar_change
from datetime import datetime, timedelta
import time
from tools.translate import _

class df_hr_holidays_vacation_request(osv.osv):
    """
        Desoft's solution to manage the request of the vacations of the company employees
        that he inherits for extension of the class request on a vacation
    """
    _inherit = "df.hr.holidays.vacation.request"

    def holidays_timesheet(self, cr, uid, ids, context=None):
        """
            Creating the incidences in the attendance card, generated from the module of holidays
            for the requests of holidays of inevitable or planned type that be about to enjoy.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            return: ID of the register of the model.
        """
        id = super(df_hr_holidays_vacation_request, self).holidays_timesheet(cr, uid, ids)
        data_holiday = self.browse(cr, uid, ids)
        for record in data_holiday:
            if record.type == 'unp' or (record.type == 'pla' and record.to_enjoy == True):
                start = datetime.strptime(record.date_start,"%Y-%m-%d")
                end = datetime.strptime(record.date_end,"%Y-%m-%d")
                incidence_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                      [('employee_id','=',record.employee_id.id),('contract_id','=',record.employee_id.contract_id.id)])
                incidences=self.pool.get('df.hr.timesheet.incidence').browse(cr,uid,incidence_ids)
                for incidence in incidences:
                    if datetime.strptime(incidence.date,"%Y-%m-%d") >= start and datetime.strptime(incidence.date,"%Y-%m-%d") <= end:
                        self.pool.get('df.hr.timesheet.incidence').unlink(cr, uid, [incidence.id], context=context)
                reason = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','VAC')])
                company_id = self.pool.get('res.users')._get_company(cr,uid)
                contract_id = self.pool.get('hr.employee').read(cr,uid,record.employee_id.id,['contract_id'])['contract_id']
                work_day_off=False
                if contract_id:
                    job_id=self.pool.get('hr.contract').read(cr,uid,contract_id[0],['job_id'])['job_id']
                    if job_id:
                        work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
                while start <= end:
                    work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,record.employee_id.contract_id.id, str(start.date()))
                    if work_schedule_id:
                        shift_id=False
                        worked_time = 8.0
                        shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,record.employee_id.contract_id.id,str(start.date()))
                        if shift_id and shift_id[0]:
                            worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                            if worked_time != 0 or work_day_off:
                                self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                                'employee_id':record.employee_id.id,
                                                'contract_id':record.employee_id.contract_id.id,
                                                'reason_id':reason[0],
                                                'date':str(start.date()),
                                                'quantity_hour':worked_time}, context=context)
                    start+=timedelta(days=1)
        return id

    def set_to_draft(self, cr, uid, ids, context=None):
        """
             Overwrite the 'set_to_draft' method to obtain the generated incidences for the holidays request
             corresponding and it eliminates those of the card of attendance.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            return: ID of the register of the model.
        """
        id = super(df_hr_holidays_vacation_request, self).set_to_draft(cr, uid, ids, context=context)
        if not context:
            context = {}
        for id in ids:
            reads = self.read(cr, uid, id, ['date_start','date_end','employee_id'], context=context)
            contract_id = self.pool.get('hr.employee').browse(cr,uid,reads['employee_id'][0]).contract_id.id
            reason=self.pool.get('hr.action.reason').search(cr,uid,[('code','=','VAC')])
            incidence_del_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                [('employee_id','=',reads['employee_id'][0]),
                                                 ('contract_id','=',contract_id),
                                                 ('reason_id','=',reason[0]),
                                                 ('date','>=',reads['date_start']),
                                                 ('date','<=',reads['date_end'])])
            context['del_vac'] = True
            self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_del_ids,context=context)
        return id

    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        for id in ids:
            reads = self.read(cr, uid, id, ['date_start','date_end','employee_id'], context=context)
            reason=self.pool.get('hr.action.reason').search(cr,uid,[('code','=','VAC')])
            contract_id = self.pool.get('hr.employee').browse(cr,uid,reads['employee_id'][0]).contract_id.id
            incidence_del_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                [('employee_id','=',reads['employee_id'][0]),
                                                 ('contract_id','=',contract_id),
                                                 ('reason_id','=',reason[0]),
                                                 ('date','>=',reads['date_start']),
                                                 ('date','<=',reads['date_end'])])
            context['del'] = True
            self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_del_ids,context=context)
        return super(df_hr_holidays_vacation_request, self).unlink(cr, uid, ids, context=context)

    def get_total_days_to_discount(self, cr, uid, date_start, date_end, emp_id,context=None):
        """
             Overwrite the 'get_total_days_to_discount' method of the vacation request when the timesheet is installed.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the employee.
            :param context: additional data from the view.

            :return: Total from days to deduct
        """
        if emp_id:
            obj_emp = self.pool.get('hr.employee')
            contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
            work_time_daily = self.pool.get('hr.contract').read(cr,uid,contract_id,['work_time_daily'])['work_time_daily']
            start = datetime.strptime(date_start,"%Y-%m-%d")
            end = datetime.strptime(date_end,"%Y-%m-%d")
            worked_time = 0
            while start <= end:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id, str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time += self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                start+=timedelta(days=1)
            days_to_discount = worked_time/ work_time_daily
        else:
            days_to_discount = 0
        return days_to_discount

    def _get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id):
        """
            Overwrite the '_get_number_of_day_worker' method of the vacation request when the timesheet is installed.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the model employee
            :param context: additional data from the view.

            :return: Quantity of labored days between two dates for an employee

            """
        start = datetime.strptime(date_start,"%Y-%m-%d")
        end = datetime.strptime(date_end,"%Y-%m-%d")
        business_days = 0.0
        if emp_id:
            obj_emp = self.pool.get('hr.employee')
            contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
            if contract_id:
                job_id=self.pool.get('hr.contract').read(cr,uid,contract_id,['job_id'])['job_id']
                if job_id:
                    work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
            while start <= end:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id, str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                    if worked_time != 0 or work_day_off:
                        business_days += 1
                start+=timedelta(days=1)
        else:
            business_days = 0.0
        return business_days

df_hr_holidays_vacation_request()

class df_hr_holidays_vacation_planning(osv.osv):
    """
        Desoft's solution to manage the planning of the vacations of the company employees
        that he inherits for extension of the class planning on a vacation
    """
    _inherit = "df.hr.holidays.vacation.planning"

    def get_total_days_to_discount(self, cr, uid, date_start, date_end, emp_id,context=None):
        """
             Overwrite the 'get_total_days_to_discount' method of the vacation planning when the timesheet is installed.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the employee.
            :param context: additional data from the view.

            :return: Total from days to deduct
        """
        start = datetime.strptime(date_start,"%Y-%m-%d")
        end = datetime.strptime(date_end,"%Y-%m-%d")
        business_days = 0.0
        if emp_id:
            obj_emp = self.pool.get('hr.employee')
            contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
            work_time_daily = self.pool.get('hr.contract').read(cr,uid,contract_id,['work_time_daily'])['work_time_daily']
            worked_time = 0
            while start <= end:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id, str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time += self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                start+=timedelta(days=1)
            days_to_discount = worked_time/ work_time_daily
        else:
            days_to_discount = 0
        return days_to_discount

    def _get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id):
        """
            Overwrite the '_get_number_of_day_worker' method of the vacation planning when the timesheet is installed.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the model employee

            :return: Quantity of labored days between two dates for an employee

            """
        start = datetime.strptime(date_start,"%Y-%m-%d")
        end = datetime.strptime(date_end,"%Y-%m-%d")
        business_days = 0.0
        if emp_id:
            obj_emp = self.pool.get('hr.employee')
            contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
            if contract_id:
                job_id=self.pool.get('hr.contract').read(cr,uid,contract_id,['job_id'])['job_id']
                if job_id:
                    work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
            while start <= end:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id, str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                    if worked_time != 0 or work_day_off:
                        business_days += 1
                start+=timedelta(days=1)
        else:
            business_days = 0.0
        return business_days

df_hr_holidays_vacation_planning()

class df_hr_timesheet_incidence(osv.osv):
    """
        Desoft's solution to manage the employee's absences in a work shift
        that he inherits for extension of the class Incidences to verify
        that a generated incidence from the module of holidays cannot be modified
        nor eliminated but it is through the same module.
    """
    _inherit = 'df.hr.timesheet.incidence'

    def write(self, cr, uid, ids,vals, context=None):
        reads = self.read(cr, uid, ids, ['reason_code','employee_id','date','attendance_id'])
        for read in reads:
            if 'attendance_id' not in vals or not vals['attendance_id']:
                 if read['reason_code'] and read['reason_code'] == 'VAC':
                    list_ids = self.pool.get('df.hr.holidays.vacation.request').search(cr,uid,[('employee_id','=',read['employee_id'][0]),('date_start','<=',read['date']),('date_end','>=',read['date'])])
                    if list_ids:
                        raise osv.except_osv(_('Error'),_("You can't modify the incidence because it was created by a holidays request!"))
        return super(df_hr_timesheet_incidence, self).write(cr, uid, ids,vals, context=context)

    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        reads = self.read(cr, uid, ids, ['reason_code','employee_id','date','attendance_id'])
        for read in reads:
            if read['attendance_id']:
                if read['reason_code'] and read['reason_code'] == 'VAC':
                    list_ids = self.pool.get('df.hr.holidays.vacation.request').search(cr,uid,[('employee_id','=',read['employee_id'][0]),('date_start','<=',read['date']),('date_end','>=',read['date'])])
                    if list_ids and 'del' not in context:
                        raise osv.except_osv(_('Error'),_("You can't remove the incidence because it was created by a holidays request!"))
        return super(df_hr_timesheet_incidence, self).unlink(cr, uid, ids, context=context)

df_hr_timesheet_incidence()

class df_hr_holidays_timesheet(osv.osv):
    """
        Solution of Desoft to manage the date of incorporation to the center for a request of holidays
        when the timesheet module is installed.
    """
    _name = 'df.hr.holidays.timesheet'

    def get_coalesce_holidays(self,cr,uid,end_date,employee_id):
        """
             Return the date from incorporation the center for a request of holidays.

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param end_date: End date.
             :param employee_id: ID of the employee or False.

            :return: Date from incorporation the center in format string.

        """
        if end_date:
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
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id, str(date_coalesce.date()))
                if work_schedule_id:
                    shift_id=False
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,str(date_coalesce.date()))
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

df_hr_holidays_timesheet()
