
import time
from osv import osv, fields
from tools.translate import _
from datetime import datetime, timedelta
from df_hr_timesheet import df_hr_shift_resource_calendar_change


class df_hr_timesheet_incidence_for_all(osv.osv_memory):
    _name = 'df.hr.timesheet.incidence.for.all'
    _description = 'Register incidence'

    _columns = {
        'reason_id': fields.many2one('hr.action.reason', 'Reason'),
        'quantity_hour': fields.float("Quantity of Hours"),
        'show_quantity_hour': fields.boolean('Show quantity hour',),
        'reason_code': fields.related('reason_id','code', type="char", string = "Reason Code"),
        'date': fields.date('Date',),
        'start_date': fields.date('Start Date',),
        'end_date': fields.date('End Date',),
        'rank_dates': fields.boolean('Rank of Dates',),
        'employee_ids': fields.many2many('hr.employee','df_hr_timesheet_incidence_employee','incidence_id','employee_id', 'Employees', ondelete="cascade",domain="[('status','!=','not_hired'),('status','!=','in_hiring')]"),
    }
    
    def onchange_values(self, cr, uid, ids,reason_id,context=None):
        if reason_id:
            code = str(self.pool.get('hr.action.reason').read(cr,uid,reason_id,['code'])['code'])
            if context['menu_option'] and code not in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                return {'value':{'show_quantity_hour':True}}
            return {'value':{'show_quantity_hour':False}}

    
    _defaults = {
                 'quantity_hour': 8.00,
                 'show_quantity_hour': False,
                 'start_date': lambda *a: time.strftime("%Y-%m-%d"),
                }
    
    def register_incidence_for_all(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids, context=context)[0]
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        emp_ids = self.read(cr,uid,ids[0],['employee_ids'])['employee_ids']
        
        if emp_ids:
            if not obj.reason_id:
                raise osv.except_osv(_('Error'),_("The field Reason is required."))
            elif not obj.quantity_hour:
                raise osv.except_osv(_('Error'),_("The field Quantity of Hours is required."))
            obj_model = self.pool.get('df.hr.timesheet.incidence')
            date =  None
            date_end = None            
            if not obj.rank_dates:
                if not obj.date:
                    raise osv.except_osv(_('Error'),_("The field Date is required."))
                date_end = date = datetime.strptime(obj.date,"%Y-%m-%d")
            else:
                if not obj.start_date:
                    raise osv.except_osv(_('Error'),_("The field Start Date is required."))
                elif not obj.end_date:
                    raise osv.except_osv(_('Error'),_("The field End Date is required."))
                date = datetime.strptime(obj.start_date,"%Y-%m-%d")
                date_end =  datetime.strptime(obj.end_date,"%Y-%m-%d")
            incidences_in_period = False
            codes=['VAC','LM','CM','RSM','LSS','CAR']
            for emp_id in emp_ids:
                contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                work_day_off=False
                if contract_id:
                    job_id=self.pool.get('hr.contract').read(cr,uid,contract_id[0],['job_id'])['job_id']
                    if job_id:
                        work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
                if not obj.rank_dates:                    
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0], obj.date)
                    if shift_id and shift_id[0]:
                        worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                        if worked_time != 0 or work_day_off:
                            #Searching for holidays or subsidies
                            if not obj_model.search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',contract_id[0]),('reason_code','in',codes),('date','=', str(date.date()))],context=context):
                                #Searching for the same incidence in the date selected                            
                                if not obj_model.search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',contract_id[0]),('reason_id','=',obj.reason_id.id),('date','=',obj.date)],context=context):
                                    quantity_hour=obj.quantity_hour
                                    if obj.reason_code in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                                        incidence_ids=obj_model.search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',contract_id[0]),('date','=', obj.date)],context=context)
                                        if incidence_ids:
                                            obj_model.unlink(cr, uid,incidence_ids,context)
                                        quantity_hour=worked_time
                                    obj_model.create(cr, uid, {
                                                                'employee_id': emp_id,
                                                                'contract_id':contract_id[0],
                                                                'reason_id': obj.reason_id.id,
                                                                'date':obj.date,
                                                                'quantity_hour':quantity_hour,
                                                               }, context=context)
                            else:
                                incidences_in_period = True
                else:
                     date_star = datetime.strptime(obj.start_date,"%Y-%m-%d")
                     date_end =  datetime.strptime(obj.end_date,"%Y-%m-%d")
                     while date_star <=  date_end:
                          shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0], str(date_star.date()))
                          if shift_id and shift_id[0]:
                              worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                              if worked_time != 0 or work_day_off:
                                  #Searching for holidays or subsidies
                                  incidence_ids = obj_model.search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',contract_id[0]),('reason_code','in',codes),('date','=', str(date_star.date()))],context=context)
                                  if not incidence_ids:
                                      #Searching for the same incidence 
                                      inc_id = obj_model.search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',contract_id[0]),('reason_id','=',obj.reason_id.id),('date','=',str(date_star.date()))],context=context)                
                                      if not inc_id:
                                          quantity_hour=obj.quantity_hour
                                          if obj.reason_code in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                                              incidence_ids=obj_model.search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',contract_id[0]),('date','=',str(date_star.date()))],context=context)
                                              if incidence_ids:
                                                  obj_model.unlink(cr, uid,incidence_ids,context)
                                              quantity_hour=worked_time                                     
                                          obj_model.create(cr, uid, {
                                                                     'employee_id': emp_id,
                                                                     'contract_id':contract_id[0],
                                                                     'reason_id': obj.reason_id.id,
                                                                     'date': str(date_star.date()),
                                                                     'quantity_hour':quantity_hour,
                                                                     }, context=context)
                                  else:
                                       incidences_in_period = True
                          date_star = date_star  + timedelta(days=1)
        else:
            raise osv.except_osv(_('Error'),_("You must select at least one employee."))
        
        if incidences_in_period:
           return {                
              'tag': 'action_notify',
              'params': { 
                          'title': _('Incidence not registered'),
                          'text': _('This incidence could not be fully registered to the employees selected because they are on holidays, certificate or lisence in the period selected.'), 
                          'sticky': True,                            
                        },
              'type': 'ir.actions.client',
              'keep_content': True,
           } 
        return show_attendance_card(self,cr,uid,context = context)
        
    def remove_incidence_for_all(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids, context=context)[0]        
        emp_ids = self.read(cr,uid,ids[0],['employee_ids'])['employee_ids']
        cont_ids = [emp.contract_id.id for emp in self.pool.get('hr.employee').browse(cr,uid,emp_ids)]
        if emp_ids:
            if not obj.reason_id:
                raise osv.except_osv(_('Error'),_("The field Reason is required."))
            obj_model = self.pool.get('df.hr.timesheet.incidence')
            inc_ids = []
            if not obj.rank_dates:
               if not obj.date:
                    raise osv.except_osv(_('Error'),_("The field Date is required.")) 
               date = datetime.strptime(obj.date,"%Y-%m-%d")
               inc_ids = obj_model.search(cr,uid,[('employee_id','in',emp_ids),('contract_id','in',cont_ids),('reason_id','=',obj.reason_id.id),('date','=',str(date.date()))],context=context)                 
            else:
               if not obj.start_date:
                   raise osv.except_osv(_('Error'),_("The field Start Date is required."))
               elif not obj.end_date:
                   raise osv.except_osv(_('Error'),_("The field End Date is required.")) 
               date_star = datetime.strptime(obj.start_date,"%Y-%m-%d")
               date_end =  datetime.strptime(obj.end_date,"%Y-%m-%d")
               inc_ids = obj_model.search(cr,uid,[('employee_id','in',emp_ids),('contract_id','in',cont_ids),('reason_id','=',obj.reason_id.id),('date','>=',str(date_star.date())),('date','<=',str(date_end.date()))],context=context)                 
            
            obj_model.unlink(cr, uid,inc_ids,context)
        else:
            raise osv.except_osv(_('Error'),_("You must select at least one employee."))   
        
        return show_attendance_card(self,cr,uid,context = context) 
    
    def cancel(self, cr, uid, ids, context=None):
        return show_attendance_card(self,cr,uid,context = context)

df_hr_timesheet_incidence_for_all()

def show_attendance_card(self,cr,uid,context = None):
    if context:
        context.update({'default_employee_id': context['emp_id']})
        context.update({'default_department_id': context['dep_id']})
        context.update({'default_employee_code': context['code']})
        context.update({'default_employee_otherid': context['other_id']})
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
    return {'type': 'ir.actions.act_window_close'}
   
 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
