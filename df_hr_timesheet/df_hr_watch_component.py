#!/usr/bin/env python
#-*- coding: utf-8 -*-
'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
import re
import time
import datetime
import os
import df_hr_shift_resource_calendar_change
import df_hr_timesheet_account
import tools
import base64
from tempfile import TemporaryFile
from tools.translate import _
from df_hr_base.df_hr_utils import _check_unique

class df_hr_watch_type(osv.osv):
    """Electronic watch type. For example it could be finger prints"""

    _name = 'df.hr.watch.type'
    _description = 'Watch Type'
    _columns = {
        'name': fields.char('Type', size=32, required=True),
    }

    _constraints = [
        (_check_unique, 'The type must be unique!', ['name'])
    ]

    _sql_constraints = [
                        ('name_uniq', 'unique(name)', 'The type must be unique!'),
                       ]
df_hr_watch_type()

class df_hr_watch_role(osv.osv):
    """Watch role.For example it could be attendance control."""

    _name = 'df.hr.watch.role'
    _description = 'Watch Role'
    _columns = {
        'code': fields.char('Code', size=3,),
        'name': fields.char('Role', size=32, required=True),
    }

    def unlink(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['code'], context=context)
        for record in reads:
            code = record['code']
            if code and code in '1,2,3':
                raise osv.except_osv(_('Error'), _("You can not delete this function, it belongs to the application domain."))
        return super(df_hr_watch_role, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, values, context=None):
        if 'code' not in values:
            reads = self.read(cr, uid, ids, ['code'], context=context)
            for record in reads:
                code = record['code']
                if code and code in '1,2,3':
                    raise osv.except_osv(_('Error'), _("You can not modify this function, it belongs to the application domain."))
        return super(df_hr_watch_role, self).write(cr, uid, ids, values, context=context)


    _constraints = [
        (_check_unique, 'The role must be unique!', ['name'])
    ]

    _sql_constraints = [
                        ('name_uniq', 'unique(name)', 'The role must be unique!'),
                       ]
df_hr_watch_role()

class df_hr_watch(osv.osv):
    """This is the model of the electronic watch of the company."""

    _name = 'df.hr.watch'
    _description = 'Watch'
    _columns = {
        'code': fields.char('Code', size=16, required=True),
        'name': fields.char('Name', size=64, required=True),
        'location': fields.char('Location', size=256,),
        'type_id': fields.many2one('df.hr.watch.type', 'Type', required=True),
        'role_id': fields.many2one('df.hr.watch.role', 'Role', required=True),
        'company_id': fields.many2one('res.company', 'Company'),
    }

    _sql_constraints = [
                        ('code_uniq', 'unique(code)', 'The code must be unique!'),
    ]

    _defaults = {
                  'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.hr.fingerprint.watch', context=c),
    }

df_hr_watch()


class df_hr_watch_component(osv.osv):
    """The purpose of this model is to handle incidences and attendances in shifts of employees."""

    _name = 'df.hr.watch.component'
    _description = 'Watch Component'
    _columns = {
        'name': fields.char("Name", size = 64,),
        'file': fields.binary('File'),
    }

    def import_file(self, cr, uid, ids, context=None):
        """Import employees electronic marks from a selected file"""

        if context is None:
            context = {}
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        read = self.pool.get('res.company').read(cr,uid,company_id,['id_card_length','use_watches_control_attendance','use_id_card'])
        code_lenght = read['id_card_length']
        use_watches_control_attendance = read['use_watches_control_attendance']
        use_id_card = read['use_id_card']
        if use_watches_control_attendance:
            import_data = self.browse(cr, uid, ids)[0]
            fileobj = TemporaryFile('w+')
            if not import_data.file:
                raise osv.except_osv(_('Error'), _("You must select a file!"))

            fileobj.write(base64.decodestring(import_data.file))
            fileobj.seek(0)
            line = fileobj.readline().strip().replace('"','').replace(' ', '')
            line = line.replace("\"","")
            line = line.replace("\n","")
            line = line.replace("\r","")
            while line:
                if code_lenght and re.match("\d+:\d{6,}:\d{6,}:\d+:\d{"+str(code_lenght)+"}",line):
                    line = line.split(":")
                    watch_id = self.pool.get('df.hr.watch').search(cr,uid,[('code','=',line[0])])
                    employee_id = None
                    if use_id_card:
                        employee_id = self.pool.get('hr.employee').search(cr,uid,[('otherid','=',line[4])],context=context)
                    else:
                        employee_id = self.pool.get('hr.employee').search(cr,uid,[('code','=',line[4])],context=context)
                    year = time.strftime("%Y-%m-%d").split("-")[0][0:-2]
                    date_time = datetime.datetime(int(year+line[1][0:2]),int(line[1][2:4]),int(line[1][4:6]),
                                                int(line[2][0:2]),int(line[2][2:4]),int(line[2][4:6]))
                    if watch_id and employee_id and date_time:
                        if not self.pool.get("df.hr.timesheet.electronic.mark").search(cr,uid,[('employee_id','=',employee_id[0]),('watch_id','=',watch_id[0]),('date_time','=',str(date_time))]):
                            self.pool.get("df.hr.timesheet.electronic.mark").create(cr, uid, {'employee_id':employee_id[0],
                                                                                              'watch_id':watch_id[0],
                                                                                              'date_time':date_time}, context=context)
                    line = fileobj.readline().strip().replace('"','').replace(' ', '')
                else: raise osv.except_osv(_('Error'), _("The selected file doesn't contain the correct format of marks."))
            fileobj.close()
            self.analize_electronic_marks(cr, uid, context)
            self.process_attendances(cr,uid,context)
        else: raise osv.except_osv(_('Error'), _("The company doesn't use mark watch."))
        return {}

    def read_electronic_mark(self,cr,uid,ids=None,fields=None, arg=None, context=None):
        """Update electronic marks from a file located in a configured path"""

        company_id = self.pool.get('res.users')._get_company(cr,uid)
        use_watches_control_attendance = self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance']
        if use_watches_control_attendance:
            use_id_card =self.pool.get('res.company').read(cr,uid,company_id,['use_id_card'])['use_id_card']
            watch_files_path=self.pool.get('res.company').read(cr,uid,company_id,['watch_files_path'])['watch_files_path']
            mark_files=[]
            if watch_files_path:
                mark_files=os.listdir(watch_files_path)
            today_mark=time.strftime("%Y-%m-%d").split("-")[1]+time.strftime("%Y-%m-%d").split("-")[2]
            mark_file=False
            for file in mark_files:
                if re.match(".*"+today_mark+".*\.DAT",file):
                    mark_file=file
                    break
            if mark_file:
                f=open(watch_files_path+"/"+mark_file)
                while True:
                    mark=f.readline()
                    if not mark:
                        break
                    mark=mark.replace("\"","")
                    mark=mark.replace("\n","")
                    mark=mark.replace("\r","")
                    code_lenght=self.pool.get('res.company').read(cr,uid,company_id,['id_card_length'])['id_card_length']
                    if code_lenght and re.match("\d+:\d{6,}:\d{6,}:\d+:\d{"+str(code_lenght)+"}",mark):
                        mark=mark.split(":")
                        watch_id=self.pool.get('df.hr.watch').search(cr,uid,[('code','=',mark[0])],context=context)
                        if use_id_card:
                            employee_id=self.pool.get('hr.employee').search(cr,uid,[('otherid','=',mark[4])],context=context)
                        else:
                            employee_id = self.pool.get('hr.employee').search(cr,uid,[('code','=',mark[4])],context=context)
                        year=time.strftime("%Y-%m-%d").split("-")[0][0:-2]
                        date_time=datetime.datetime(int(year+mark[1][0:2]),int(mark[1][2:4]),int(mark[1][4:6]),
                                                    int(mark[2][0:2]),int(mark[2][2:4]),int(mark[2][4:6]))
                        if watch_id and employee_id and date_time:
                            if not self.pool.get("df.hr.timesheet.electronic.mark").search(cr,uid,[('employee_id','=',employee_id[0]),('watch_id','=',watch_id[0]),('date_time','=',str(date_time))]):
                                self.pool.get("df.hr.timesheet.electronic.mark").create(cr, uid, {'employee_id':employee_id[0],
                                                                                                  'watch_id':watch_id[0],
                                                                                                  'date_time':date_time}, context=context)
                self.analize_electronic_marks(cr, uid, context)

    def generate_attendances(self,cr,uid,employee_id,end,context=None):
        """Employee attendances generator, it starts from the last created attendances
        and finishes on the end date parameter.
        :param employee_id: ID of the employee.
        :param end: Date that will stop generating employee attendances."""

        contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'],context=context)['contract_id']
        if contract_id:
            working_calendar_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr, uid,contract_id[0],time.strftime("%Y-%m-%d"))
            if working_calendar_id:
                contract_reads = self.pool.get('hr.contract').read(cr,uid,contract_id[0],['date_start','date_end'])
                date_start = contract_reads['date_start']
                date_start=datetime.datetime.strptime(date_start,"%Y-%m-%d")
                date_end= contract_reads['date_end']
                if date_end:
                    if end < date_end:
                        date_end=datetime.datetime.strptime(end,"%Y-%m-%d")
                    else:
                        date_end=datetime.datetime.strptime(date_end,"%Y-%m-%d")
                else:
                    date_end=datetime.datetime.strptime(end,"%Y-%m-%d")

                timesheet_attendance_obj = self.pool.get('df.hr.timesheet.attendance')
                last_attendance = timesheet_attendance_obj.search(cr,uid,[('contract_id','=',contract_id[0]),('employee_id','=',employee_id),('date','<=',date_end)], limit=1, order="date desc")
                if last_attendance:
                   date = timesheet_attendance_obj.read(cr,uid,last_attendance[0],['date'])['date']
                   date_start = datetime.datetime.strptime(date,"%Y-%m-%d") + datetime.timedelta(days=1)

                if date_start <= date_end:
                    attendance_type=self.pool.get('resource.calendar').read(cr,uid,working_calendar_id,['type'])['type']
                    company_id = self.pool.get('res.users')._get_company(cr,uid)
                    cr.execute("SELECT now()")
                    today_date = cr.fetchone()[0]
                    today_date = datetime.datetime(today_date.year,today_date.month,today_date.day)
                    while date_start<=date_end:
                        processed=False
                        date=time.strftime("%Y-%m-%d",(date_start.year,date_start.month,date_start.day,0,0,0,0,0,0))
                        account_id = self.pool.get('df.hr.timesheet.employee.account').get_employee_account_date(cr,uid,contract_id[0],date)
                        if account_id:
                            if date <= str(today_date) and (attendance_type=='f' or not self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance']):
                                processed=True
                            worked_time = timesheet_attendance_obj._get_worked_hours_date(cr,uid,contract_id[0],date)
                            attendance_id = timesheet_attendance_obj.create(cr,uid,{
                                                                                       'employee_id': employee_id,
                                                                                       'contract_id': contract_id[0],
                                                                                       'account_id': account_id,
                                                                                       'date': date,
                                                                                       'worked_time': worked_time,
                                                                                       'processed': processed},
                                                                                        context)
                            incidence_ids=[]
                            timesheet_incidence_obj = self.pool.get('df.hr.timesheet.incidence')
                            incidence_ids = timesheet_incidence_obj.search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id[0]),('date','=',date)])
                            if incidence_ids:
                                timesheet_incidence_obj.write(cr,uid,incidence_ids,{'attendance_id':attendance_id},context)
                        date_start+=datetime.timedelta(days=1)

    def generate_attendances_range(self,cr,uid,employee_id,start,end,context=None):
        """
        Employee attendances generator, it starts from the start date parameter
        and finishes on the end date parameter.
        :param employee_id: ID of the employee.
        :param start: Date that will begin generating employee attendances.
        :param end: Date that will stop generating employee attendances.
        """

        contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'],context=context)['contract_id']
        if contract_id:
            working_calendar_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr, uid,contract_id[0],time.strftime("%Y-%m-%d"))
            if working_calendar_id:
                contract_id = contract_id[0]
                date_start=datetime.datetime.strptime(start,"%Y-%m-%d")
                date_end=datetime.datetime.strptime(end,"%Y-%m-%d")
                if date_start <= date_end:
                    attendance_type=self.pool.get('resource.calendar').read(cr,uid,working_calendar_id,['type'])['type']
                    company_id = self.pool.get('res.users')._get_company(cr,uid)
                    cr.execute("SELECT now()")
                    today_date = cr.fetchone()[0]
                    today_date = datetime.datetime(today_date.year,today_date.month,today_date.day)
                    while date_start<=date_end:
                        processed=False
                        date=time.strftime("%Y-%m-%d",(date_start.year,date_start.month,date_start.day,0,0,0,0,0,0))
                        account_id = self.pool.get('df.hr.timesheet.employee.account').get_employee_account_date(cr,uid,contract_id,date)
                        if account_id:
                            if date <= str(today_date) and (attendance_type=='f' or not self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance']):
                                processed=True
                            worked_time = self.pool.get('df.hr.timesheet.attendance')._get_worked_hours_date(cr,uid,contract_id,date)
                            attendance_id = self.pool.get('df.hr.timesheet.attendance').create(cr,uid,{
                                                                                       'employee_id': employee_id,
                                                                                       'contract_id': contract_id,
                                                                                       'account_id': account_id,
                                                                                       'date': date,
                                                                                       'worked_time': worked_time,
                                                                                       'processed': processed},
                                                                                        context)
                            incidence_ids=[]
                            incidence_ids = self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id[0]),('date','=',date)])
                            if incidence_ids:
                                self.pool.get('df.hr.timesheet.incidence').write(cr,uid,incidence_ids,{'attendance_id':attendance_id},context)
                        date_start+=datetime.timedelta(days=1)

    def analize_electronic_marks(self,cr,uid,context=None):
        """
        Analyzes electronic marks to update marks of arrival and departure in the employee's card attendance.
        """

        cr.execute("SELECT now()")
        today_date = cr.fetchone()[0]
        today_date=time.strftime("%Y-%m-%d  %H:%M:%S",(today_date.year,today_date.month,today_date.day,0,0,0,0,0,0))

        timesheet_electronic_mark_obj = self.pool.get('df.hr.timesheet.electronic.mark')
        employee_obj = self.pool.get('hr.employee')
        resource_calendar_obj = self.pool.get('resource.calendar')
        watch_obj = self.pool.get('df.hr.watch')
        res_calendar_attendance_obj = self.pool.get('resource.calendar.attendance')
        timesheet_attendance_obj = self.pool.get('df.hr.timesheet.attendance')

        marks=timesheet_electronic_mark_obj.search(cr,uid,[('processed','=',False),('date_time','<=',today_date)])
        for mark_id in marks:
            mark=timesheet_electronic_mark_obj.read(cr,uid,mark_id,['watch_id','employee_id','date_time'])
            employee_reads = employee_obj.read(cr,uid,mark['employee_id'][0],['contract_id','status'])
            contract_id = False
            if employee_reads.get('contract_id',False):
                contract_id=employee_reads['contract_id'][0]
            if employee_reads['status'] not in ['not_hired','in_hiring']:
                working_calendar_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr, uid,contract_id,mark['date_time'].split(' ')[0])
                if working_calendar_id:
                    attendance_type=resource_calendar_obj.read(cr,uid,working_calendar_id,['type'])['type']
                    watch_record = watch_obj.browse(cr,uid,mark['watch_id'][0])
                    if attendance_type=='m' and watch_record.role_id.code and watch_record.role_id.code=='1':

                        mark_datetime=datetime.datetime.strptime(mark['date_time'],"%Y-%m-%d %H:%M:%S")
                        today=mark_datetime.date()
                        yesterday= today - datetime.timedelta(days=1)

                        shift_today = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,time.strftime("%Y-%m-%d",(today.year,today.month,today.day,0,0,0,0,0,0)))
                        shift_yesterday = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,time.strftime("%Y-%m-%d",(yesterday.year,yesterday.month,yesterday.day,0,0,0,0,0,0)))

                        if shift_yesterday:
                            shift_times=res_calendar_attendance_obj.read(cr,uid,shift_yesterday[0],['hour_from','worked_time','time_out'])
                        shift=shift_today[0]
                        date=time.strftime("%Y-%m-%d",(today.year,today.month,today.day,0,0,0,0,0,0))
                        if shift_yesterday and shift_times['hour_from']+shift_times['worked_time']+(float(shift_times['time_out'])/60.0) > 24.0:
                            shift=shift_yesterday[0]
                            date=time.strftime("%Y-%m-%d",(yesterday.year,yesterday.month,yesterday.day,0,0,0,0,0,0))
                        self.generate_attendances(cr,uid,mark['employee_id'][0],date,context)
                        attendance=timesheet_attendance_obj.search(cr,uid,[('employee_id','=',mark['employee_id'][0]),('contract_id','=',contract_id),('shift_id','=',shift),('date','=',date)])
                        if attendance:
                            processed=False
                            attendance_reads = timesheet_attendance_obj.read(cr,uid,attendance[0],['in_mark_id', 'out_mark_id'])
                            in_mark=attendance_reads['in_mark_id']
                            out_mark=attendance_reads['out_mark_id']
                            if not in_mark:
                                timesheet_attendance_obj.write(cr,uid,[attendance[0]],{'in_mark_id':mark_id,
                                                                                              'processed': processed}, context=context)
                            else:
                                in_datetime=timesheet_electronic_mark_obj.read(cr,uid,in_mark[0],['date_time'])['date_time']
                                in_datetime=datetime.datetime.strptime(in_datetime,"%Y-%m-%d %H:%M:%S")
                                if mark_datetime < in_datetime:
                                    if not out_mark:
                                        timesheet_attendance_obj.write(cr,uid,[attendance[0]],{'out_mark_id':in_mark[0],
                                                                                                      'in_mark_id':mark_id,
                                                                                                      'processed': processed}, context=context)
                                    else:
                                        timesheet_attendance_obj.write(cr,uid,[attendance[0]],{'in_mark_id':mark_id,
                                                                                                      'processed': processed}, context=context)
                                else:
                                    if not out_mark:
                                            timesheet_attendance_obj.write(cr,uid,[attendance[0]],{'out_mark_id':mark_id,
                                                                                                          'processed': processed}, context=context)
                                    else:
                                        out_datetime=timesheet_electronic_mark_obj.read(cr,uid,out_mark[0],['date_time'])['date_time']
                                        out_datetime=datetime.datetime.strptime(out_datetime,"%Y-%m-%d %H:%M:%S")
                                        if mark_datetime > out_datetime:
                                            timesheet_attendance_obj.write(cr,uid,[attendance[0]],{'out_mark_id':mark_id,
                                                                                                          'processed': processed}, context=context)
            timesheet_electronic_mark_obj.write(cr,uid,mark_id,{'processed': True, 'contract_id': contract_id}, context=context)

    def process_attendances(self,cr,uid,ids=None,context=None):
        """
        Analyzes employee's attendances looking for incidence of time worked, according to
        electronic marks and work time.
        """

        company_id = self.pool.get('res.users')._get_company(cr,uid)
        if self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance']:
            self.analize_electronic_marks(cr,uid,context)

        cr.execute("SELECT now()")
        today_date = cr.fetchone()[0]
        today_date = datetime.datetime(today_date.year,today_date.month,today_date.day,today_date.hour,today_date.minute,today_date.second)
        today=time.strftime("%Y-%m-%d",(today_date.year,today_date.month,today_date.day,0,0,0,0,0,0))

        for employee_id in self.pool.get('hr.employee').search(cr,uid,[],context=context):
            self.generate_attendances(cr,uid,employee_id,today,context)
            attendances=self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('employee_id','=',employee_id),('processed','=',False),('date','<=',today)])
            for attendance in attendances:
                reads=self.pool.get('df.hr.timesheet.attendance').read(cr,uid,attendance,['employee_id','contract_id','shift_id','date','in_mark_id','out_mark_id','incidence_ids'])
                worked_time=self.pool.get('resource.calendar.attendance').read(cr,uid,reads['shift_id'][0],['worked_time'])['worked_time'] if reads['shift_id'] else 0
                if worked_time>0:
                    date=datetime.datetime.strptime(reads['date'],"%Y-%m-%d")
                    hour_to= self.pool.get('resource.calendar.attendance').read(cr,uid,reads['shift_id'][0],['hour_to'])['hour_to']
                    minutes=0
                    if (hour_to%float(int(hour_to)))>0:
                        minutes=int(60.0*(hour_to%float(int(hour_to))))
                    out_time=datetime.datetime(date.year,date.month,date.day,int(hour_to),minutes,0)
                    if today_date>=out_time:
                        codes=['VAC','LM','CM','RSM','LSS','CAR','MM1','MM2','MA','IL','IL60','S70']
                        if not self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('attendance_id','=',attendance),('reason_code','in',codes)]):
                            if reads['incidence_ids']:
                                for incidence in self.pool.get('df.hr.timesheet.incidence').browse(cr,uid,reads['incidence_ids']):
                                    if incidence.reason_code=='IMP':
                                        self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,[incidence.id], context=context)
                            date=datetime.datetime.strptime(reads['date'],"%Y-%m-%d")
                            hour_from=self.pool.get('resource.calendar.attendance').read(cr,uid,reads['shift_id'][0],['hour_from'])['hour_from']
                            minutes=0
                            if (hour_from%float(int(hour_from)))>0:
                                minutes=int(60.0*(hour_from%float(int(hour_from))))
                            in_time=datetime.datetime(date.year,date.month,date.day,int(hour_from),minutes,0)
                            hour_to= self.pool.get('resource.calendar.attendance').read(cr,uid,reads['shift_id'][0],['hour_to'])['hour_to']
                            time_out=self.pool.get('resource.calendar.attendance').read(cr,uid,reads['shift_id'][0],['time_out'])['time_out']
                            if hour_from +worked_time+(float(time_out)/60.0) > 24.0:
                                date+=datetime.timedelta(days=1)
                            minutes=0
                            if (hour_to%float(int(hour_to)))>0:
                                minutes=int(60.0*(hour_to%float(int(hour_to))))
                            out_time=datetime.datetime(date.year,date.month,date.day,int(hour_to),minutes,0)
                            rest_time=self.pool.get('resource.calendar.attendance').read(cr,uid,reads['shift_id'][0],['rest_time'])['rest_time']
                            minutes=0
                            if (rest_time%float(int(rest_time)))>0:
                                minutes=int(60.0*(rest_time%float(int(rest_time))))
                            rest_time=datetime.datetime(date.year,date.month,date.day,int(rest_time),minutes,0)
                            reason_id=self.pool.get('hr.action.reason').search(cr,uid,[('code','=','IMP')])[0]
                            if not reads['in_mark_id'] or not reads['out_mark_id']:
                                self.pool.get('df.hr.timesheet.incidence').create(cr,uid,{'employee_id': reads['employee_id'][0],
                                                                                          'contract_id': reads['contract_id'][0],
                                                                                          'attendance_id': attendance,
                                                                                          'date': reads['date'],
                                                                                          'reason_id': reason_id,
                                                                                          'quantity_hour': worked_time},
                                                                                  context)
                            else:
                                in_mark=self.pool.get('df.hr.timesheet.electronic.mark').read(cr,uid,reads['in_mark_id'][0],['date_time'])['date_time']
                                in_mark=datetime.datetime.strptime(in_mark,"%Y-%m-%d %H:%M:%S")
                                out_mark=self.pool.get('df.hr.timesheet.electronic.mark').read(cr,uid,reads['out_mark_id'][0],['date_time'])['date_time']
                                out_mark=datetime.datetime.strptime(out_mark,"%Y-%m-%d %H:%M:%S")
                                diference=0
                                if in_mark>in_time and in_mark<out_time:
                                    if in_mark <= rest_time:
                                        diference=(in_mark-in_time).seconds
                                    elif in_mark <= rest_time + datetime.timedelta(minutes=time_out):
                                        diference=(rest_time-in_time).seconds
                                    else:
                                        out_rest=rest_time + datetime.timedelta(minutes=time_out)
                                        diference=((rest_time-in_time).seconds+(in_mark-out_rest).seconds)
                                if out_mark < out_time and out_mark>in_time:
                                    if out_mark >= rest_time + datetime.timedelta(minutes=time_out):
                                        diference+=(out_time-out_mark).seconds
                                    elif out_mark >= rest_time:
                                        out_rest=rest_time + datetime.timedelta(minutes=time_out)
                                        diference+=(out_time-out_rest).seconds
                                    else:
                                        out_rest=rest_time + datetime.timedelta(minutes=time_out)
                                        diference+=((rest_time-out_mark).seconds+(out_time-out_rest).seconds)
                                quantity_hour=0
                                if diference>0:
                                    quantity_hour=float(diference)/3600.0
                                    if quantity_hour>worked_time:
                                        quantity_hour=worked_time
                                elif out_mark<=in_time or in_mark>=out_time:
                                    quantity_hour=worked_time
                                if quantity_hour>0:
                                    self.pool.get('df.hr.timesheet.incidence').create(cr,uid,{'employee_id': reads['employee_id'][0],
                                                                                              'contract_id': reads['contract_id'][0],
                                                                                              'attendance_id': attendance,
                                                                                              'date': reads['date'],
                                                                                              'reason_id': reason_id,
                                                                                              'quantity_hour': quantity_hour},
                                                                                      context)

                        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[attendance],{'processed': True},context)
                else:self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[attendance],{'processed': True},context)

    def process_employee_attendances(self,cr,uid,employee_id,context=None):
        """
        Analyzes employee attendances looking for incidence of time worked, according to
        electronic marks and work time.
        :param employee_id: ID of the employee.
        """

        if self.pool.get('hr.employee').read(cr,uid,employee_id,['status'],context=context)['status'] != 'not_hired':

            company_id = self.pool.get('res.users')._get_company(cr,uid)
            if self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'], context=context)['use_watches_control_attendance']:
                self.analize_electronic_marks(cr,uid,context)

            cr.execute("SELECT now()")
            today_date = cr.fetchone()[0]
            today_date = datetime.datetime(today_date.year,today_date.month,today_date.day,today_date.hour,today_date.minute,today_date.second)
            today=time.strftime("%Y-%m-%d",(today_date.year,today_date.month,today_date.day,0,0,0,0,0,0))
            self.generate_attendances(cr,uid,employee_id,today,context)

            timesheet_attendance_obj = self.pool.get('df.hr.timesheet.attendance')
            res_calendar_attendance_obj = self.pool.get('resource.calendar.attendance')
            timesheet_incidence_obj = self.pool.get('df.hr.timesheet.incidence')
            action_reason_obj = self.pool.get('hr.action.reason')
            timesheet_electronic_mark_obj = self.pool.get('df.hr.timesheet.electronic.mark')

            attendances = timesheet_attendance_obj.search(cr,uid,[('employee_id','=',employee_id),('processed','=',False),('date','<=',today)], context=context)
            for attendance in attendances:
                reads = timesheet_attendance_obj.read(cr,uid,attendance,['employee_id','contract_id','shift_id','date','in_mark_id','out_mark_id','incidence_ids'], context=context)
                worked_time = res_calendar_attendance_obj.read(cr,uid,reads['shift_id'][0],['worked_time'], context=context)['worked_time'] if reads['shift_id'] else 0
                if worked_time>0:
                    date=datetime.datetime.strptime(reads['date'],"%Y-%m-%d")
                    hour_to = res_calendar_attendance_obj.read(cr,uid,reads['shift_id'][0],['hour_to'], context=context)['hour_to']
                    minutes=0
                    if (hour_to%float(int(hour_to)))>0:
                        minutes=int(60.0*(hour_to%float(int(hour_to))))
                    out_time=datetime.datetime(date.year,date.month,date.day,int(hour_to),minutes,0)
                    if today_date>=out_time:
                        codes=['VAC','LM','CM','RSM','LSS','CAR','MM1','MM2','MA','IL','IL60','S70']
                        if not timesheet_incidence_obj.search(cr,uid,[('attendance_id','=',attendance),('reason_code','in',codes)], context=context):
                            if reads['incidence_ids']:
                                to_unlink = []
                                for incidence in timesheet_incidence_obj.read(cr,uid,reads['incidence_ids'], ['reason_code'], context=context):
                                    if incidence.get('reason_code',False)=='IMP':
                                        to_unlink.append(incidence['id'])
                                if to_unlink:
                                    timesheet_incidence_obj.unlink(cr,uid,to_unlink,context=context)
                            date=datetime.datetime.strptime(reads['date'],"%Y-%m-%d")

                            calendar_attendance_reads = res_calendar_attendance_obj.read(cr,uid,reads['shift_id'][0],['hour_from','hour_to','time_out','rest_time'], context=context)
                            hour_from = calendar_attendance_reads['hour_from']
                            minutes=0
                            if (hour_from%float(int(hour_from)))>0:
                                minutes=int(60.0*(hour_from%float(int(hour_from))))
                            in_time=datetime.datetime(date.year,date.month,date.day,int(hour_from),minutes,0)
                            hour_to = calendar_attendance_reads['hour_to']
                            time_out = calendar_attendance_reads['time_out']
                            if hour_from +worked_time+(float(time_out)/60.0) > 24.0:
                                date+=datetime.timedelta(days=1)
                            minutes=0
                            if (hour_to%float(int(hour_to)))>0:
                                minutes=int(60.0*(hour_to%float(int(hour_to))))
                            out_time=datetime.datetime(date.year,date.month,date.day,int(hour_to),minutes,0)
                            rest_time = calendar_attendance_reads['rest_time']
                            minutes=0
                            if (rest_time%float(int(rest_time)))>0:
                                minutes=int(60.0*(rest_time%float(int(rest_time))))
                            rest_time=datetime.datetime(date.year,date.month,date.day,int(rest_time),minutes,0)
                            reason_id = action_reason_obj.search(cr,uid,[('code','=','IMP')], context=context)[0]
                            if not reads['in_mark_id'] or not reads['out_mark_id']:
                                timesheet_incidence_obj.create(cr,uid,{'employee_id': reads['employee_id'][0],
                                                                                          'contract_id': reads['contract_id'][0],
                                                                                          'attendance_id': attendance,
                                                                                          'date': reads['date'],
                                                                                          'reason_id': reason_id,
                                                                                          'quantity_hour': worked_time},
                                                                                  context)
                            else:
                                in_mark = timesheet_electronic_mark_obj.read(cr,uid,reads['in_mark_id'][0],['date_time'], context=context)['date_time']
                                in_mark = datetime.datetime.strptime(in_mark,"%Y-%m-%d %H:%M:%S")
                                out_mark = timesheet_electronic_mark_obj.read(cr,uid,reads['out_mark_id'][0],['date_time'], context=context)['date_time']
                                out_mark = datetime.datetime.strptime(out_mark,"%Y-%m-%d %H:%M:%S")
                                diference=0
                                if in_mark>in_time and in_mark<out_time:
                                    if in_mark <= rest_time:
                                        diference=(in_mark-in_time).seconds
                                    elif in_mark <= rest_time + datetime.timedelta(minutes=time_out):
                                        diference=(rest_time-in_time).seconds
                                    else:
                                        out_rest=rest_time + datetime.timedelta(minutes=time_out)
                                        diference=((rest_time-in_time).seconds+(in_mark-out_rest).seconds)
                                if out_mark < out_time and out_mark>in_time:
                                    if out_mark >= rest_time + datetime.timedelta(minutes=time_out):
                                        diference+=(out_time-out_mark).seconds
                                    elif out_mark >= rest_time:
                                        out_rest=rest_time + datetime.timedelta(minutes=time_out)
                                        diference+=(out_time-out_rest).seconds
                                    else:
                                        out_rest=rest_time + datetime.timedelta(minutes=time_out)
                                        diference+=((rest_time-out_mark).seconds+(out_time-out_rest).seconds)
                                quantity_hour=0
                                if diference>0:
                                    quantity_hour=float(diference)/3600.0
                                    if quantity_hour>worked_time:
                                        quantity_hour=worked_time
                                elif out_mark<=in_time or in_mark>=out_time:
                                    quantity_hour=worked_time
                                if quantity_hour>0:
                                    timesheet_incidence_obj.create(cr,uid,{'employee_id': reads['employee_id'][0],
                                                                                              'contract_id': reads['contract_id'][0],
                                                                                              'attendance_id': attendance,
                                                                                              'date': reads['date'],
                                                                                              'reason_id': reason_id,
                                                                                              'quantity_hour': quantity_hour},
                                                                                      context)

                        timesheet_attendance_obj.write(cr,uid,[attendance],{'processed': True},context)
                else:
                    timesheet_attendance_obj.write(cr,uid,[attendance],{'processed': True},context)

df_hr_watch_component()
