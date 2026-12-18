'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import re
import time
import datetime
from datetime import date
from datetime import timedelta
import math
from df_hr import df_hr_job_schedule

class df_hr_resource_calendar_change(osv.osv):
    """Model for changes in the employee working schedules on a range of dates"""

    _name = "df.hr.resource.calendar.change"
    _description = "Resource calendar change"
    _rec_name = "calendar_id"
    _columns = {
        'date_start' : fields.date("Date Start"),
        'date_end' : fields.date("Date End"),
        'calendar_id' : fields.many2one("resource.calendar","Working Schedule",required=True),
        'employee_ids': fields.many2many('hr.employee','df_hr_timesheet_employee_calendar_relation','relation_id','employee_id','Employees'),
    }

    def create(self, cr, uid, vals, context=None):
        result = super(df_hr_resource_calendar_change, self).create(cr, uid, vals, context=context)
        date_start = vals['date_start']
        date_end = vals['date_end']
        employee_ids = vals['employee_ids'][0][2]
        for emp_id in employee_ids:
            contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
            if contract_id:
                contract_id = contract_id[0]
            for id in self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',date_start),('date','<=',date_end)],context = context):
                shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                try:
                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                except Exception, e:
                    error = _("There were errors on an employee attendance:\n%s")%e[1]
                    raise osv.except_osv('Error', error)
        return result

    def write(self, cr, uid, ids, vals, context=None):
        records = self.read(cr,uid,ids,['date_start','date_end','employee_ids','calendar_id'])
        super(df_hr_resource_calendar_change, self).write(cr, uid, ids,vals, context=context)
        for record in records:
            contract_ids = []
            for emp_id in record['employee_ids']:
                contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                if contract_id:
                    contract_ids.append(contract_id[0])
            calendar_id = record['calendar_id'][0]
            if 'calendar_id' in vals:
                calendar_id = vals['calendar_id']
                for id in self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','in',contract_ids),('employee_id','in',record['employee_ids']),('date','>=',record['date_start']),('date','<=',record['date_end'])],context = context):
                    shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                    try:
                        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                    except Exception, e:
                        error = _("There were errors on an employee attendance:\n%s")%e[1]
                        raise osv.except_osv('Error', error)
            date_start = datetime.datetime.strptime(record['date_start'],"%Y-%m-%d")
            if 'date_start' in vals:
                date_start_new = datetime.datetime.strptime(vals['date_start'],"%Y-%m-%d")
                if date_start < date_start_new:
                    for emp_id in record['employee_ids']:
                        contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                        if contract_id:
                            contract_id=contract_id[0]
                        for id in self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',date_start.date()),('date','<',date_start_new.date())]):
                            shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                            try:
                                self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                            except Exception, e:
                                error = _("There were errors on an employee attendance:\n%s")%e[1]
                                raise osv.except_osv('Error', error)
                else:
                    attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','in',contract_ids),('employee_id','in',record['employee_ids']),('date','>=',date_start_new.date()),('date','<',date_start.date())])
                    for id in attend_ids:
                        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                        try:
                            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                        except Exception, e:
                            error = _("There were errors on an employee attendance:\n%s")%e[1]
                            raise osv.except_osv('Error', error)
                date_start = date_start_new
            date_end = datetime.datetime.strptime(record['date_end'],"%Y-%m-%d")
            if 'date_end' in vals:
                date_end_new = datetime.datetime.strptime(vals['date_end'],"%Y-%m-%d")
                if date_end > date_end_new:
                    for emp_id in record['employee_ids']:
                        contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                        if contract_id:
                            contract_id=contract_id[0]
                        attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>',date_end_new.date()),('date','<=',date_end.date())])
                        for id in attend_ids:
                            shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                            try:
                                self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                            except Exception, e:
                                error = _("There were errors on an employee attendance:\n%s")%e[1]
                                raise osv.except_osv('Error', error)
                else:
                    attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','in',contract_ids),('employee_id','in',record['employee_ids']),('date','>',date_end.date()),('date','<=',date_end_new.date())])
                    for id in attend_ids:
                        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                        try:
                            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                        except Exception, e:
                            error = _("There were errors on an employee attendance:\n%s")%e[1]
                            raise osv.except_osv('Error', error)
            if 'employee_ids' in vals:
                employee_ids_old = record['employee_ids']
                employee_ids_new = vals['employee_ids'][0][2]
                setA = set(employee_ids_old)
                setB = set(employee_ids_new)
                setC = setA - setB
                emp_ids = [a for a in setC]
                for emp_id in emp_ids:
                    contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                    if contract_id:
                        contract_id=contract_id[0]
                    attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',date_start.date()),('date','<=',date_end.date())])
                    for id in attend_ids:
                        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                        try:
                            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                        except Exception, e:
                            error = _("There were errors on an employee attendance:\n%s")%e[1]
                            raise osv.except_osv('Error', error)
                setC = setB - setA
                emp_ids = [a for a in setC]
                for emp_id in emp_ids:
                    contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                    if contract_id:
                        contract_id=contract_id[0]
                    attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',date_start.date()),('date','<=',date_end.date())])
                    for id in attend_ids:
                        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                        try:
                            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                        except Exception, e:
                            error = _("There were errors on an employee attendance:\n%s")%e[1]
                            raise osv.except_osv('Error', error)
        return True

    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        reads = self.read(cr, uid, ids, ['employee_ids','date_start','date_end'])
        super(df_hr_resource_calendar_change, self).unlink(cr, uid, ids, context=context)
        for read in reads:
            emp_list = read['employee_ids']
            date_start = read['date_start']
            date_end = read['date_end']
            if emp_list:
                for emp_id in emp_list:
                    contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                    if contract_id:
                        contract_id=contract_id[0]
                    attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',date_start),('date','<=',date_end)])
                    for id in attendance_ids:
                        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                        try:
                            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
                        except Exception, e:
                            error = _("There were errors on an employee attendance:\n%s")%e[1]
                            raise osv.except_osv('Error', error)
                    status_changed = self.pool.get('hr.employee').read(cr,uid,emp_id,['status_changed'])['status_changed']
                    self.pool.get('hr.employee').write(cr,uid,[emp_id],{'status_changed': not status_changed}, context=context)
        return True

    def check_employees(self, cr, uid, ids, context=None):
        for obj in self.browse(cr,uid,ids):
           if not obj.employee_ids:
               return False
        return True

    def check_dates(self, cr, uid, ids, context=None):
        for obj in self.browse(cr,uid,ids):
           if obj.date_start and obj.date_end:
               date_start = datetime.datetime.strptime(obj.date_start,"%Y-%m-%d")
               date_end =  datetime.datetime.strptime(obj.date_end,"%Y-%m-%d")
               return True if date_start < date_end else False
        return True

    def check_overlapp(self, cr, uid, ids, context=None):
        main_obj = self.browse(cr,uid,ids[0])
        rel_ids = self.pool.get('df.hr.resource.calendar.change').search(cr,uid,[('id','!=',ids[0])])
        if rel_ids:
            if main_obj.date_start and main_obj.date_end:
                date_start = datetime.datetime.strptime(main_obj.date_start,"%Y-%m-%d")
                date_end =  datetime.datetime.strptime(main_obj.date_end,"%Y-%m-%d")
                for obj in self.browse(cr,uid,rel_ids):
                    if obj.date_start and obj.date_end:
                       start = datetime.datetime.strptime(obj.date_start,"%Y-%m-%d")
                       end =  datetime.datetime.strptime(obj.date_end,"%Y-%m-%d")
                       if (date_start >= start and  date_start <= end) or (date_end >= start and  date_end <= end) or\
                          (end >= date_start and  end <= date_end) or (start >= date_start and start <= date_end):
                            reads_1 = self.read(cr, uid, ids[0], ['employee_ids'])
                            reads_2 = self.read(cr, uid, obj.id, ['employee_ids'])
                            setA = set(reads_1['employee_ids'])
                            setB = set(reads_2['employee_ids'])
                            setC = setA & setB
                            return False if setC else True
        return True

    _constraints = [
        (check_employees, 'You must set at least one employee.', []),
        (check_dates, 'The start date must be lower than the end date.', []),
        (check_overlapp, 'There are employees who have another calendar change in the same rank of dates. The employee can not have several calendar changes in the same period of time.', []),
    ]

    _defaults = {
       'date_start':lambda *a: time.strftime("%Y-%m-%d"),
    }

df_hr_resource_calendar_change()

def get_employee_calendar_date(self,cr, uid,contract_id, date, context=None):
    '''
        This function returns the working schedule of the employee in a specific date
        :param contract_id: ID of the employee contract
        :param date: date
        :returns: working schedule id
        :rtype: int
    '''
    contract_record = self.pool.get('hr.contract').browse(cr,uid,contract_id,context=context)
    employee_id = contract_record.employee_id.id
    default_calendar_id = contract_record.working_hours.id if contract_record.working_hours else False
    resource_calendar_change_obj = self.pool.get('df.hr.resource.calendar.change')
    calendar_changes_ids = resource_calendar_change_obj.search(cr,uid,[('date_start','<=',date),('date_end','>=',date)],context = context)
    if calendar_changes_ids:
        for obj in resource_calendar_change_obj.browse(cr,uid,calendar_changes_ids,context=context):
            for emp in obj.employee_ids:
                if employee_id == emp.id:
                    return obj.calendar_id.id
    return default_calendar_id

def get_employee_calendar_rank_dates(self,cr, uid,contract_id, date_start,date_end, context=None):
    '''
        This function returns the working schedules of the employee in a specific rank of dates
        :param contract_id: ID of the employee contract
        :param date_start: start date of the rank
        :param date_end: end date of the rank
        :returns: list of working schedules id
        :rtype: list
    '''

    date_start = datetime.datetime.strptime(date_start,'%Y-%m-%d')
    date_end = datetime.datetime.strptime(date_end,'%Y-%m-%d')
    calendar_ids = []
    calendar_id = get_employee_calendar_date(self,cr,uid,contract_id, str(date_start.date()))
    if calendar_id:
        calendar_ids.append(calendar_id)
    date_start = date_start + timedelta(days=1)
    while date_start <= date_end:
        calendar_id_tmp = get_employee_calendar_date(self,cr,uid,contract_id, str(date_start.date()))
        if not calendar_ids:
            calendar_id = calendar_id_tmp
        if calendar_id and calendar_id_tmp and calendar_id != calendar_id_tmp:
            calendar_ids.append(calendar_id_tmp)
            calendar_id = calendar_id_tmp
        date_start = date_start + timedelta(days=1)
    return calendar_ids

def get_employee_calendar_rank_dates_dict(self,cr, uid,contract_id, date_start,date_end, context=None):
    '''
        This function returns the working schedules and its rank dates of the employee in a specific rank of dates
        :param contract_id: ID of the employee contract
        :param date_start: start date of the rank
        :param date_end: end date of the rank
        :returns: a list of tuples of three positions (working schedule list,start date, end date)
        :rtype: list
    '''

    calendar_ids = get_employee_calendar_rank_dates(self,cr,uid,contract_id,date_start,date_end)
    result = []
    date_start = datetime.datetime.strptime(date_start,'%Y-%m-%d')
    date_end = datetime.datetime.strptime(date_end,'%Y-%m-%d')
    if not calendar_ids:
        return [(None,date_start.date(), date_end.date())]
    if len(calendar_ids) == 1:
        result.append((calendar_ids[0],date_start.date(), date_end.date()))
    else:
        date_tmp_star = date_start
        cont = 0
        while date_tmp_star <= date_end:
            calendar_id = get_employee_calendar_date(self,cr,uid,contract_id, str(date_tmp_star.date()))
            if calendar_id:
                calendar_id_tmp = calendar_id
                while calendar_id == calendar_id_tmp and date_tmp_star <= date_end:
                     date_tmp_star = date_tmp_star + timedelta(days=1)
                     calendar_id_tmp = get_employee_calendar_date(self,cr,uid,contract_id, str(date_tmp_star.date()))
                if date_tmp_star != date_start:
                    date_tmp_star = date_tmp_star - timedelta(days=1)
                    result.append((calendar_ids[cont],date_start.date(),date_tmp_star.date()))
                    date_start = date_tmp_star + timedelta(days=1)
                else:
                    result((calendar_ids[cont],date_start.date(),date_start.date()))
                    date_start = date_tmp_star
                cont += 1
            date_tmp_star = date_tmp_star + timedelta(days=1)
    return result

def get_employee_shift_date(self,cr, uid,contract_id, date, context=None):
    '''
       This function return the shift that an employee must work in the given date
       :param contract_id: ID of the employee contract
       :param date: date
       :returns: the shift id
       :rtype: int
    '''
    work_schedule_id = get_employee_calendar_date(self,cr,uid,contract_id,date)
    return df_hr_job_schedule.get_shift_date(self,cr,uid,work_schedule_id,date) if work_schedule_id else None

def get_employee_list_shift(self,cr, uid,shift_id, context=None):
    '''
       This function returns the employees who must work on the given shift
       :param shift_id: ID of the shift
       :returns: the employee's IDs
       :rtype: list
    '''
    cr.execute("select distinct h.calendar_id from df_hr_horary_shift h where h.shift_id = %s",(str(shift_id),))
    result = cr.fetchall()
    calendar_ids = [r[0] for r in result]
    emp_ids = []
    if calendar_ids:
        cr.execute("select distinct e.id from hr_employee e where e.status not in ('not_hired','in_hiring') \
                    and e.working_schedule_id in %s",(tuple(calendar_ids),))
        result = cr.fetchall()
        emp_ids = [r[0] for r in result]
    return emp_ids

class hr_employee(osv.osv):
    _inherit = 'hr.employee'

    def _get_contract_employees(self, cr, uid, ids, context=None):
        emp_ids = []
        for read in self.read(cr, uid,ids,['employee_id']):
            emp_ids.append(read['employee_id'][0])
        return emp_ids

    def _get_working_schedule(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            contract_id = self.read(cr,uid,id,['contract_id'],context=context)['contract_id']
            if contract_id:
                res[id] = get_employee_calendar_date(self,cr,uid,contract_id[0],time.strftime("%Y-%m-%d"))
            else:
                res[id] = False
        return res

    def _get_calendar_employees(self, cr, uid, ids, context=None):
        emp_ids = []
        for read in self.pool.get('df.hr.resource.calendar.change').read(cr, uid,ids,['employee_ids']):
            return read['employee_ids']
        return emp_ids

    _columns = {
         'working_schedule_id': fields.function(_get_working_schedule, string='Working Schedule', type='many2one', relation="resource.calendar", help='Working Schedule',
                                       store={
                                              'hr.contract': (_get_contract_employees, ['state', 'reference_contract','working_hours'], 10),
                                              'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted','status_changed'], 10),
                                              'df.hr.resource.calendar.change': (_get_calendar_employees, ['calendar_id','date_start','date_end','employee_ids'], 10),
                                             }
                                      ),
    }

hr_employee()
