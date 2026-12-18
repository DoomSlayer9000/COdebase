
from osv import fields, osv
from tools.translate import _
import re
import time
from df_hr_timesheet import df_hr_shift_resource_calendar_change
import datetime
import os


class df_hr_timesheet_incidence_wzd(osv.osv):
    _name = 'df.hr.timesheet.incidence.wzd'
    _rec_name = 'reason_id'
    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee", ondelete="cascade"),
        'reason_id': fields.many2one('hr.action.reason', "Reason"),
        'reason_code': fields.related('reason_id','code', type="char", string = "Reason Code",store=False),
        'reason_name': fields.related('reason_id','name', type="char", string = "Reason Name",store=True),
        'date': fields.date("Date"),
        'quantity_hour': fields.float("Quantity of Hours",),
        'show_quantity_hour': fields.boolean('Show quantity hour',),
        'attendance_id' : fields.many2one('df.hr.timesheet.attendance', 'Attendance'),
        'incidence_wzd_id' : fields.many2one('df.hr.timesheet.incidence.tree.wzd', 'Incidences wizard'),
        'incidence_id' : fields.many2one('df.hr.timesheet.incidence', 'Incidence')
    }
    
    _defaults = {
                 'show_quantity_hour': False,
                }   
    
    def write(self,cr,uid,ids,vals,context=None):
        if vals.has_key('reason_id') and self.pool.get('hr.action.reason').read(cr,uid,vals['reason_id'],['code'])['code'] in 'IMP,AA,AI,LLTJ,LLTI,SAJ,SAI':
            cr.execute("SELECT now()")
            today_date = cr.fetchone()[0]
            today_date = datetime.datetime(today_date.year,today_date.month,today_date.day)            
            if self.read(cr,uid,ids[0],['date'])['date']>str(today_date):
               raise osv.except_osv(_('Error'),_("You can't create an incidence of attendance at a later date to today!"))
        
        return super(df_hr_timesheet_incidence_wzd, self).write(cr, uid, ids,vals,context)
    
    def onchange_values(self, cr, uid, ids,employee_id,reason_id,date,context=None):
        worked_time = 0.0
        code = ''
        show_quantity_hour = False
        if employee_id and date:
            contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'])['contract_id']
            if contract_id:
                shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],date)
                if shift_id:
                    for read in self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id,['worked_time']):
                        worked_time += read['worked_time']
        if reason_id:
            code = str(self.pool.get('hr.action.reason').read(cr,uid,reason_id,['code'])['code'])
            if code not in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':                
                show_quantity_hour = True
                return {'value':{'show_quantity_hour':show_quantity_hour}}  
        return {'value':{'show_quantity_hour':show_quantity_hour,'quantity_hour':worked_time }}    
    
    def add_incidence(self, cr, uid, ids, context=None):
       
        if not context['reason_id']:
           raise osv.except_osv(_('Error'),_('The field Reason is required.'))
        
        incidence_id=self.pool.get('df.hr.timesheet.incidence').create(cr,uid,{'employee_id':context['emp_id'],
                                                                  'contract_id':self.pool.get('hr.employee').browse(cr,uid,context['emp_id']).contract_id.id,
                                                                  'date':context['date'],
                                                                  'reason_id':context['reason_id'],
                                                                  'quantity_hour':context['quantity_hour'],
                                                                  'attendance_id':context['attendance_id'], 
                                                                  },context) 
        
        self.write(cr,uid,ids,{'incidence_id': incidence_id},context)
        cont = {}
        emp = self.pool.get('hr.employee').browse(cr,uid,context['emp_id']) 
        cont.update({'default_employee_id': context['emp_id']})
        cont.update({'default_department_id': emp.department_id.id})
        cont.update({'default_employee_code': emp.code})
        cont.update({'default_employee_otherid': emp.otherid})
        cont.update({'default_month': context['month']})
        cont.update({'default_year': context['year']})
        
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_attendance_card_wzd_view_form')
        return  {
              'name': _('Attendance Card'),
              'context':cont,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.attendance.card.wzd',
              'view_id': False,
              'views': [(form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }   
       
    def cancel_incidence(self, cr, uid, ids, context=None):
       
        cont = {}
        emp = self.pool.get('hr.employee').browse(cr,uid,context['emp_id']) 
        cont.update({'default_employee_id': context['emp_id']})
        cont.update({'default_department_id': emp.department_id.id})
        cont.update({'default_employee_code': emp.code})
        cont.update({'default_employee_otherid': emp.otherid})
        cont.update({'default_month': context['month']})
        cont.update({'default_year': context['year']})
        
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_attendance_card_wzd_view_form')
        return  {
              'name': _('Attendance Card'),
              'context':cont,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.attendance.card.wzd',
              'view_id': False,
              'views': [(form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }

df_hr_timesheet_incidence_wzd()


class df_hr_timesheet_incidence_tree_wzd(osv.osv):
    _name = 'df.hr.timesheet.incidence.tree.wzd'
    _columns = {
        'name': fields.char('Name', size = 32,),
        'incidence_ids': fields.one2many('df.hr.timesheet.incidence.wzd','incidence_wzd_id',string="Incidences"),
    }     
    
    def onchange_incidence(self,cr,uid,ids,incidence_ids,context=False):
        for incidence in incidence_ids:
            if incidence[0]==2:
                self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,[self.pool.get('df.hr.timesheet.incidence.wzd').read(cr,uid,incidence[1],['incidence_id'])['incidence_id'][0]],context)
            elif incidence[0]==1:
                if 'show_quantity_hour' in incidence[2]:
                    incidence[2].pop('show_quantity_hour')
                self.pool.get('df.hr.timesheet.incidence').write(cr,uid,[self.pool.get('df.hr.timesheet.incidence.wzd').read(cr,uid,incidence[1],['incidence_id'])['incidence_id'][0]],incidence[2],context)
                
        return {}
       
    def close_tree(self, cr, uid, ids, context=None):       
        cont = {}
        emp = self.pool.get('hr.employee').browse(cr,uid,context['emp_id']) 
        cont.update({'default_employee_id': context['emp_id']})
        cont.update({'default_department_id': emp.department_id.id})
        cont.update({'default_employee_code': emp.code})
        cont.update({'default_employee_otherid': emp.otherid})
        cont.update({'default_month': context['month']})
        cont.update({'default_year': context['year']})
        
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_attendance_card_wzd_view_form')
        return  {
              'name': _('Attendance Card'),
              'context':cont,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.attendance.card.wzd',
              'view_id': False,
              'views': [(form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'new',
            } 
df_hr_timesheet_incidence_tree_wzd()
