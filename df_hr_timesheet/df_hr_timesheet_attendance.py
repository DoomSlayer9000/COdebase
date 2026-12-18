'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import re
import df_hr
import time
import datetime
import os
import df_hr_shift_resource_calendar_change
from dateutil import relativedelta

MONTHS = [('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'),
         ('5', 'May'), ('6', 'June'), ('7', 'July'), ('8', 'August'), ('9', 'September'),
         ('10', 'October'), ('11', 'November'), ('12', 'December')]

DICT_MONTHS ={'January':1, 'February':2, 'March':3, 'April':4,'May':5,'June':6,'July':7,'August':8,'September':9,
              'October':10, 'November':11, 'December':12}

class df_hr_timesheet_attendance(osv.osv):
    """For store data of the employee shift like worked time, electronics marks and incidences."""

    _name = 'df.hr.timesheet.attendance'
    _description = 'Attendance'
    _rec_name = 'employee_id'

    def _use_watch(self, cr, uid, ids, field_name=None, args=None, context=None):
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        res = {}.fromkeys(ids,self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance'])
        return res

    def _get_name_day(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for read in self.read(cr,uid,ids,['date']):
            res[read['id']] = None
            if read['date']:
                date = read['date']
                date = datetime.datetime.strptime(date, "%Y-%m-%d")
                res[read['id']] = date.strftime("%a")
        return res

    def _get_attendance_from_incidence(self,cr,uid,ids,context=None):
        attendance=[]
        for id in ids:
            read = self.pool.get('df.hr.timesheet.incidence').read(cr,uid,id,['attendance_id'])
            attendance.append(read['attendance_id'][0] if read['attendance_id'] else None)
        return attendance

    def _get_attendance_from_nocturnal(self,cr,uid,ids,context=None):
        attendance=[]
        for id in ids:
            read = self.pool.get('df.hr.nocturnal.report').read(cr,uid,id,['attendance_id'])
            attendance.append(read['attendance_id'][0] if read['attendance_id'] else None)
        return attendance

    def _get_worked_hours_date(self, cr, uid, contract_id,date):
        shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,date)
        worked_time = 0.0
        if shift_id and shift_id[0]:
            worked_time_shift = self.pool.get('resource.calendar.attendance')._function_worked_time_shift(cr,uid,[shift_id[0]])[shift_id[0]]
            worked_time = worked_time_shift
            not_worked_time = 0.0
            incidence_ids = self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('contract_id','=',contract_id),('date','=',date)])
            if incidence_ids:
                for incidence_id in incidence_ids:
                    incidence_code = self.pool.get('df.hr.timesheet.incidence').read(cr,uid,incidence_id,['reason_code'])['reason_code']
                    if incidence_code and incidence_code in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                        not_worked_time = worked_time_shift
                        break
                    not_worked_time += self.pool.get('df.hr.timesheet.incidence').read(cr,uid,incidence_id,['quantity_hour'])['quantity_hour']
                worked_time -= not_worked_time
        return worked_time

    def _get_data(self, cr, uid, ids, field_name=None, args=None, context=None):
        """This method helps to capture principal data of the attendance."""

        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user_id = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user_id.context_lang})

        res = {}

        company_id = self.pool.get('res.users')._get_company(cr,uid)
        reads = self.pool.get('res.company').read(cr,uid,company_id,['pay_extra_hours','pay_nocturnity'])

        pay_extra_hours = reads['pay_extra_hours']
        pay_nocturnity = reads['pay_nocturnity']

        for id in ids:
            res[id] = {'incidences':None,'shift_id':None,
                       'worked_time':0.0,'extra_hour_id':None,
                       'nocturnal_report':0.0
                       }
            attendance = self.read(cr,uid,id,['employee_id','date','in_mark_id','out_mark_id','contract_id'])
            employee_id = attendance['employee_id'][0]
            contract_id = attendance['contract_id'][0]
            read = self.pool.get('hr.employee').read(cr,uid,employee_id,['nocturnal_pay'])
            nocturnal_pay = read['nocturnal_pay']
            date = attendance['date']
            horary_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id,date)
            shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,attendance['date'])
            if shift_id:
                horary_type = self.pool.get('resource.calendar').read(cr,uid,horary_id,['type'])['type']

                worked_time_shift = 0.0
                #List of incidences of the date
                incidence_ids = self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id),('date','=',date)])

                #Shift ID of the day
                res[id]['shift_id'] = shift_id[0]
                worked_time = 0.0
                flag = True
                #Check the shift
                if res[id]['shift_id']:
                    worked_time_shift = self.pool.get('resource.calendar.attendance')._function_worked_time_shift(cr,uid,[res[id]['shift_id']])[res[id]['shift_id']]
                    worked_time = worked_time_shift
                    not_worked_time = 0
                    if incidence_ids:
                        for incidence_id in incidence_ids:
                            reason_id = self.pool.get('df.hr.timesheet.incidence').read(cr,uid,incidence_id,['reason_id'])['reason_id'][0]
                            incidence_code = self.pool.get('hr.action.reason').read(cr,uid,reason_id,['code'])['code']
                            if incidence_code and incidence_code in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                                not_worked_time = worked_time_shift
                                flag = False
                                break
                            not_worked_time += self.pool.get('df.hr.timesheet.incidence').read(cr,uid,incidence_id,['quantity_hour'])['quantity_hour']
                    if worked_time < not_worked_time:
                        raise osv.except_osv(_('Error'),_('The time of incidence must not be greater than the working time.'))
                    worked_time -= not_worked_time

                    if horary_type == 'm':
                        in_mark = attendance['in_mark_id']
                        out_mark = attendance['out_mark_id']
                        if not in_mark or not out_mark:
                            worked_time = 0

                    if pay_nocturnity and flag and nocturnal_pay:
                        nocturnal_report_ids = self.read(cr,uid,id,['nocturnal_report_ids'])['nocturnal_report_ids']
                        if nocturnal_report_ids:
                            for report in nocturnal_report_ids:
                                res[id]['nocturnal_report'] += self.pool.get('df.hr.nocturnal.report').read(cr,uid,report,['quantity_hour'])['quantity_hour']

                    if pay_extra_hours and flag:
                       #Search extra hours for the date
                       extra_hour_id = self.pool.get('df.hr.extra.hour').search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id),('date','=',date)])
                       if extra_hour_id:
                           res[id]['extra_hour_id'] = extra_hour_id[0]

                       if horary_type == 'm':
                          extra_hour=0.0
                          shift_times = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['hour_from','worked_time','time_out','hour_to'])
                          time_in = datetime.datetime.strptime(date, "%Y-%m-%d")
                          time_in += datetime.timedelta(hours=shift_times['hour_from'])
                          time_out = datetime.datetime.strptime(date, "%Y-%m-%d")
                          time_out += datetime.timedelta(hours=shift_times['hour_to'])

                          if shift_times['hour_from'] + shift_times['worked_time'] + (float(shift_times['time_out'])/60.0) > 24.0:
                              time_out += datetime.timedelta(days=1)

                          in_mark = attendance['in_mark_id']
                          out_mark = attendance['out_mark_id']
                          if in_mark and out_mark:
                             mark_in = datetime.datetime.strptime(self.pool.get('df.hr.timesheet.electronic.mark').read(cr,uid,in_mark[0],['date_time'])['date_time'],"%Y-%m-%d %H:%M:%S")
                             mark_out = datetime.datetime.strptime(self.pool.get('df.hr.timesheet.electronic.mark').read(cr,uid,out_mark[0],['date_time'])['date_time'],"%Y-%m-%d %H:%M:%S")
                             before = self.pool.get('res.company').read(cr,uid,company_id,['extra_hour_before'])['extra_hour_before']
                             after = self.pool.get('res.company').read(cr,uid,company_id,['extra_hour_after'])['extra_hour_after']
                             if time_in > mark_in and mark_out > time_in:
                                 in_difference = time_in-mark_in
                                 if in_difference.seconds/60 >= before:
                                     extra_hour += float(in_difference.seconds/3600) + float(in_difference.seconds%3600)/3600
                             if mark_out > time_out and mark_in < time_out:
                                 out_difference = mark_out-time_out
                                 if out_difference.seconds/60 >= after:
                                     extra_hour +=float(out_difference.seconds/3600) + float(out_difference.seconds%3600)/3600
                             if extra_hour > 0.0:
                                 if not extra_hour_id:
                                      extra_hour_id=self.pool.get('df.hr.extra.hour').create(cr,uid,{'employee_id': attendance['employee_id'][0],
                                                                                                       'date': attendance['date'],
                                                                                                       'quantity_hour': extra_hour,
                                                                                                       'contract_id': contract_id}, context=context)
                                      res[id]['extra_hour_id'] = extra_hour_id
                                 else:
                                      self.pool.get('df.hr.extra.hour').write(cr,uid,extra_hour_id[0],{'quantity_hour': extra_hour}, context=context)
                                      res[id]['extra_hour_id']=extra_hour_id[0]
                             else:
                                 if extra_hour_id:
                                     self.pool.get('df.hr.extra.hour').unlink(cr,uid,extra_hour_id[0], context=context)
                                 res[id]['extra_hour_id'] = None

                #Saving the worked hours
                res[id]['worked_time'] = worked_time

                #List of comma separated name of incidences
                records=self.pool.get('df.hr.timesheet.incidence').read(cr,uid,incidence_ids,['reason_id'])
                incidences_names = []
                for record in records:
                   if record['reason_id']:
                       incidence_name = self.pool.get('hr.action.reason').read(cr,uid,record['reason_id'][0],['name'])['name']
                       incidences_names.append(incidence_name)
                res[id]['incidences'] = ", ".join(incidences_names)
        return res

    def _get_nocturnal_report(self, cr, uid, ids,  field_name=None, args=None, context=None):
        assert (not isinstance(ids, list)), "ids param must be a list"
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        if self.pool.get('res.company').read(cr,uid,company_id,['pay_nocturnity'])['pay_nocturnity']:
            res_calendar_attendance_obj = self.pool.get('resource.calendar.attendance')
            resource_calendar_obj = self.pool.get('resource.calendar')
            timesheet_incidence_obj = self.pool.get('df.hr.timesheet.incidence')
            nocturnal_report_obj = self.pool.get('df.hr.nocturnal.report')
            classifier_nocturnal_rank_obj = self.pool.get('df.hr.classifier.nocturnal.rank')

            for id in ids:
                attendance=self.read(cr,uid,id,['employee_id','shift_id','date','incidence_ids','in_mark_id','out_mark_id','contract_id'])
                employee_id = attendance['employee_id'][0]
                contract_id = attendance['contract_id'][0]
                read = self.pool.get('hr.employee').read(cr,uid,employee_id,['nocturnal_pay'])
                if read['nocturnal_pay']:
                    worked_time=res_calendar_attendance_obj.read(cr,uid,attendance['shift_id'][0],['worked_time'])['worked_time']
                    working_calendar_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr, uid,contract_id,attendance['date'])
                    attendance_type=resource_calendar_obj.read(cr,uid,working_calendar_id,['type'])['type']
                    if worked_time!=0.0 and self._use_watch(cr,uid,[id]) and attendance_type=='m':
                        flag=True
                        if attendance['incidence_ids']:
                            incidences_code=timesheet_incidence_obj.read(cr,uid,attendance['incidence_ids'],['reason_code'])
                            for code in incidences_code:
                                if code['reason_code'] in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                                    flag=False
                                    break
                        if flag:
                            attendance['nocturnal_report_ids']=nocturnal_report_obj.search(cr,uid,[('attendance_id','=',id)])
                            if attendance['nocturnal_report_ids']:
                                nocturnal_report_obj.unlink(cr,uid,attendance['nocturnal_report_ids'], context=context)
                            in_mark=attendance['in_mark_id']
                            out_mark=attendance['out_mark_id']
                            if in_mark and out_mark:
                                mark_in=datetime.datetime.strptime(self.pool.get('df.hr.timesheet.electronic.mark').read(cr,uid,in_mark[0],['date_time'])['date_time'],"%Y-%m-%d %H:%M:%S")
                                mark_out=datetime.datetime.strptime(self.pool.get('df.hr.timesheet.electronic.mark').read(cr,uid,out_mark[0],['date_time'])['date_time'],"%Y-%m-%d %H:%M:%S")
                                ranks=classifier_nocturnal_rank_obj.search(cr,uid,[])
                                for rank in ranks:
                                    rank_reads=classifier_nocturnal_rank_obj.read(cr,uid,rank,['initial_time','end_time'])
                                    initial= datetime.datetime.strptime(attendance['date'], "%Y-%m-%d")
                                    initial+=datetime.timedelta(hours=rank_reads['initial_time'])
                                    end=datetime.datetime.strptime(attendance['date'], "%Y-%m-%d")
                                    end+=datetime.timedelta(hours=rank_reads['end_time'])
                                    if rank_reads['end_time']<rank_reads['initial_time']:
                                        end+=datetime.timedelta(days=1)

                                    if mark_out > initial:
                                        list=[initial,end,mark_in,mark_out]
                                        list.sort()
                                        difference=list[2]-list[1]
                                        hours=float(difference.seconds/3600) + float(difference.seconds%3600)/3600
                                        nocturnal_id=nocturnal_report_obj.create(cr,uid,{'employee_id': attendance['employee_id'][0],
                                                                                                            'date': attendance['date'],
                                                                                                            'quantity_hour': hours,
                                                                                                            'nocturnal_rank_id': rank,
                                                                                                            'attendance_id': id}, context=context)

    def _get_nocturnality(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            res[id] = 0.0
            attendance=self.read(cr,uid,id,['nocturnal_report_ids'])
            if attendance['nocturnal_report_ids']:
                for report in attendance['nocturnal_report_ids']:
                    res[id]+=self.pool.get('df.hr.nocturnal.report').read(cr,uid,report,['quantity_hour'])['quantity_hour']
        return res

    def _set_shift(self, cr, uid, ids, field_name, field_value, arg, context):
        if field_name == 'extra_hour_id':
            cr.execute('update df_hr_timesheet_attendance set extra_hour_id = %s where id = %s',(field_value,ids))
        elif field_name == 'worked_time':
            cr.execute('update df_hr_timesheet_attendance set worked_time = %s where id = %s',(field_value,ids))
        elif field_name == 'shift_id':
            cr.execute('update df_hr_timesheet_attendance set shift_id = %s where id = %s',(field_value,ids))
        return True

    _columns = {
        'employee_id': fields.many2one('hr.employee',"Employee",required=True, ondelete='cascade'),
        'contract_id': fields.many2one('hr.contract',"Employee contract",required=True, ondelete='cascade'),
        'account_id': fields.many2one('account.analytic.account',"Cost Center",required=True, ondelete='cascade'),
        'date': fields.date('Date', required=True),
        'date_info':fields.function(_get_name_day, type="char", string="Day"),
        'in_mark_id': fields.many2one('df.hr.timesheet.electronic.mark',"In mark"),
        'out_mark_id': fields.many2one('df.hr.timesheet.electronic.mark',"Out Mark"),
        'incidence_ids': fields.one2many('df.hr.timesheet.incidence','attendance_id',string="Incidences"),
        'worked_time': fields.function(_get_data,fnct_inv = _set_shift,method=True,type="float",string ='Worked time',
                                                                  store = {
                                                                       'df.hr.timesheet.attendance': (lambda self,cr,uid,ids,c=None: ids, ['in_mark_id','out_mark_id','shift_change','incidence_ids','get_data'], 10),
                                                                       'df.hr.timesheet.incidence': (_get_attendance_from_incidence, ['attendance_id','quantity_hour'], 10)
                                                                      },multi="shift_id"),
        'shift_change':fields.boolean('Shift Change'),
        'get_data':fields.boolean('Get Data'),
        'shift_id':fields.function(_get_data, fnct_inv = _set_shift,method=True,type="many2one",relation="resource.calendar.attendance",string = 'Shift',store = {
                                                                       'df.hr.timesheet.attendance': (lambda self,cr,uid,ids,c=None: ids, ['shift_change','date'], 10),
                                                                      },multi="shift_id"),
        'shift_work_time': fields.related('shift_id','worked_time',type="float",string = "Work time"),
        'incidences': fields.function(_get_data,type="char",string="Incidences",method=True, store = {
                                                                       'df.hr.timesheet.incidence': (_get_attendance_from_incidence, ['reason_id'], 10),
                                                                       'df.hr.timesheet.attendance': (lambda self,cr,uid,ids,c=None: ids, ['incidence_ids','get_data','shift_change','date'], 10),
                                                                      },multi="shift_id"),
        'extra_hour_id': fields.function(_get_data, fnct_inv = _set_shift,method=True,type="many2one",relation="df.hr.extra.hour",string ='Extra hours',
                                                                  store = {
                                                                       'df.hr.timesheet.attendance': (lambda self,cr,uid,ids,c=None: ids, ['in_mark_id','out_mark_id','shift_change','date'], 10),
                                                                      },multi="shift_id"),
        'nocturnal_report': fields.function(_get_data,type="float",string = "Nocturnality",
                                                                  store = {
                                                                       'df.hr.nocturnal.report': (_get_attendance_from_nocturnal, ['attendance_id','quantity_hour'], 10),
                                                                       'df.hr.timesheet.attendance': (lambda self,cr,uid,ids,c=None: ids, ['nocturnal_report_ids','get_data','shift_change','date'], 10),
                                                                      },multi="shift_id"),
        'extra_hour': fields.related('extra_hour_id','quantity_hour', type="float", string = "Extra hours",store=True),
        'nocturnal_report_ids': fields.one2many('df.hr.nocturnal.report','attendance_id',string = "Nocturnal Report",),
        'processed':fields.boolean('Processed', required=True),
    }


    _defaults = {
                 'processed': False,
                 'get_data': False,
                 'shift_change' : False,
    }

    def write(self,cr,uid,ids,vals,context=None):
        if (vals.has_key('processed') and vals['processed']) or vals.has_key('in_mark_id') or vals.has_key('out_mark_id'):
            self._get_nocturnal_report(cr, uid, ids)
        return super(df_hr_timesheet_attendance, self).write(cr, uid, ids,vals, context=context)

    def fields_view_get(self, cr, uid,view_id=None, view_type='tree', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        result = super(df_hr_timesheet_attendance, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        if view_type=='search':
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance','pay_extra_hours','pay_nocturnity'])
            if not read['use_watches_control_attendance']:
                val = result['arch'].decode('utf-8')
                index = val.find('<!--cut from here-->')
                end = val.find('<!--to here-->')
                if index>=0 and end>=0:
                    val = val[:index]+val[end:]
                result['arch'] = val.encode('utf-8')

        return result

df_hr_timesheet_attendance()

class df_hr_payroll_movement_wzd(osv.osv_memory):
    _inherit = 'df.hr.payroll.movement.wzd'

    def approved_payroll_movement(self, cr, uid,ids, context=None):
        """Adding when a contract is closed to delete the attendances after the close date."""
        result = super(df_hr_payroll_movement_wzd,self).approved_payroll_movement(cr,uid,ids,context=context)
        obj = self.browse(cr,uid,ids[0])
        if obj.type_id.code == '2':
            attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',obj.contract_id.id),('date','>=',obj.date)],context=context)
            self.pool.get('df.hr.timesheet.attendance').unlink(cr,uid,attendance_ids,context=context)
        return result

df_hr_payroll_movement_wzd()
