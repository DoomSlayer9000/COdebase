
import time
from osv import osv, fields
from tools.translate import _
from datetime import datetime, timedelta
from df_hr_timesheet import df_hr_shift_resource_calendar_change

class df_hr_timesheet_shift_change_wzd(osv.osv_memory):
    _name = 'df.hr.timesheet.shift.change.wzd'
    _description = 'Register a shift change for a date'

    _columns = {
        'employee_id': fields.many2one('hr.employee', 'Employee',required=True, ondelete="cascade"),
        'attendance_id': fields.many2one('df.hr.timesheet.attendance', 'Attendance',),
        'shift_id': fields.many2one('resource.calendar.attendance', 'Shift'),
        'date': fields.date('Date',),
    }
    
    def cancel_shift_change(self, cr, uid,ids, context=None):
        if context is None:
            context = {}
        for id in ids:
            obj = self.browse(cr, uid, id)
            context.update({'default_employee_id': obj.employee_id.id})
            context.update({'default_department_id': obj.employee_id.department_id.id})
            context.update({'default_employee_code': obj.employee_id.code})
            context.update({'default_employee_otherid': obj.employee_id.otherid})
            context.update({'default_month': context['month']})
            context.update({'default_year': context['year']})
                    
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_attendance_card_wzd_view_form')
        return  {
              'name': _('Attendance Card'),
              'context':context,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.attendance.card.wzd',
              'view_id': False,
              'views': [(form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }
    
    def register_shift_change(self, cr, uid,ids, context=None):
        if context is None:
            context = {}
        for id in ids:
            obj = self.browse(cr, uid, id)
            if not obj.shift_id:
                raise osv.except_osv(_('Error'),_('The field shift is required.'))
            context.update({'default_employee_id': obj.employee_id.id})
            context.update({'default_department_id': obj.employee_id.department_id.id})
            context.update({'default_employee_code': obj.employee_id.code})
            context.update({'default_employee_otherid': obj.employee_id.otherid})
            context.update({'default_month': context['month']})
            context.update({'default_year': context['year']})
            
            company_id = self.pool.get('res.users')._get_company(cr,uid)
            reads = self.pool.get('res.company').read(cr,uid,company_id,['pay_extra_hours'])            
            pay_extra_hours = reads['pay_extra_hours']
            
            if obj.attendance_id:
                vals = {'shift_id':obj.shift_id.id,'worked_time':0.0,'extra_hour_id':None}
                attendance = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,obj.attendance_id.id,['employee_id','date','in_mark_id','out_mark_id','contract_id'])
                employee_id = attendance['employee_id'][0]
                contract_id = attendance['contract_id'][0]
                date = attendance['date']
                horary_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id,date)
                if horary_id:
                    horary_type = self.pool.get('resource.calendar').read(cr,uid,horary_id,['type'])['type']
                    
                    worked_time_shift = 0.0
                    worked_time = 0.0
                    not_worked_time = 0
                    incidence_ids = self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id),('date','=',date)])                    
                    flag = True
                    worked_time_shift = self.pool.get('resource.calendar.attendance')._function_worked_time_shift(cr,uid,[obj.shift_id.id])[obj.shift_id.id]
                    worked_time = worked_time_shift                    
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
                                          
                    if pay_extra_hours and flag:
                       #Search extra hours for the date
                       extra_hour_id = self.pool.get('df.hr.extra.hour').search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id),('date','=',date)])
                       if extra_hour_id:
                           vals['extra_hour_id'] = extra_hour_id[0]
                       
                       if horary_type == 'm':
                          extra_hour=0.0
                          shift_times = self.pool.get('resource.calendar.attendance').read(cr,uid,obj.shift_id.id,['hour_from','worked_time','time_out','hour_to'])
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
                                      vals['extra_hour_id'] = extra_hour_id
                                 else:
                                      self.pool.get('df.hr.extra.hour').write(cr,uid,extra_hour_id[0],{'quantity_hour': extra_hour}, context=context) 
                                      vals['extra_hour_id']=extra_hour_id[0]
                             else:
                                 if extra_hour_id:
                                     self.pool.get('df.hr.extra.hour').unlink(cr,uid,extra_hour_id[0], context=context)
                                 vals['extra_hour_id'] = None
            
                    #Saving the worked hours
                    vals['worked_time'] = worked_time
                    
                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[obj.attendance_id.id],vals,context=context)
                    
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_attendance_card_wzd_view_form')
        return  {
              'name': _('Attendance Card'),
              'context':context,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.attendance.card.wzd',
              'view_id': False,
              'views': [(form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }     
     
        
df_hr_timesheet_shift_change_wzd()


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
