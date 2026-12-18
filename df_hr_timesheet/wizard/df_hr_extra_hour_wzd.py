from osv import fields, osv
from tools.translate import _
import re
import time
import datetime
import os

class df_hr_extra_hour_wzd(osv.osv_memory):
    _name = 'df.hr.extra.hour.wzd'
    _rec_name = 'quantity_hour'
    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee", required=True, domain ="[('status','!=','not_hired'),('status','!=','in_hiring')]", ondelete="cascade"),
        'date': fields.date("Date", required=True),
        'quantity_hour': fields.float("Quantity of Hours"),
        'hours_to_be_pay': fields.float("Hours to be pay"),
        'attendance_id' : fields.many2one('df.hr.timesheet.attendance', 'Attendance'),
        'extra_hour_id': fields.many2one("df.hr.extra.hour",'Extra hours'),
        'contract_id': fields.many2one('hr.contract',"Employee contract")
    }
    
    
    def add_extra(self, cr, uid, ids, context=None):
        if context['quantity_hour'] < context['hours_to_be_pay']:
             raise osv.except_osv(_('Error'), _('The hours to be pay must be lower than or equals to the quantity of hours.'))
        if not context['quantity_hour']:
            raise osv.except_osv(_('Error'),_('The field Quantity of Hours is required.'))
        new_extra=self.pool.get('df.hr.extra.hour').create(cr,uid,{'employee_id':context['emp_id'],
                                                                    'date':context['date'],
                                                                    'quantity_hour':context['quantity_hour'],
                                                                    'hours_to_be_pay':context['hours_to_be_pay'],
                                                                    'contract_id':context['contract_id']
                                                                  },context)
        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,context['attendance_id'],['shift_change'])['shift_change']
        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[context['attendance_id']],{'shift_change': not shift_change},context)
        self.write(cr,uid,ids,{'extra_hour_id': new_extra},context)       
        return show_attendance_card(self, cr, uid, ids, context=context) 
    
    def edit_extra(self, cr, uid, ids, context=None):
        if context['quantity_hour'] < context['hours_to_be_pay']:
             raise osv.except_osv(_('Error'), _('The hours to be pay must be lower than or equals to the quantity of hours.'))
        if not context['quantity_hour']:
            raise osv.except_osv(_('Error'),_('The field Quantity of Hours is required.'))
        self.pool.get('df.hr.extra.hour').write(cr,uid,context['extra_hour_id'],{'quantity_hour':context['quantity_hour'],'hours_to_be_pay':context['hours_to_be_pay']},context)
        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,context['attendance_id'],['shift_change'])['shift_change']
        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[context['attendance_id']],{'shift_change': not shift_change},context)
        return show_attendance_card(self, cr, uid, ids, context=context)
    
    def cancel_extra(self, cr, uid, ids, context=None): 
        return show_attendance_card(self, cr, uid, ids, context=context)
    
df_hr_extra_hour_wzd()

def show_attendance_card(self, cr, uid, ids, context=None):       
    cont = {}
    emp = self.pool.get('hr.employee').browse(cr,uid,context['emp_id']) 
    cont.update({'default_employee_id': context['emp_id']})
    cont.update({'default_department_id': emp.department_id.id})
    cont.update({'default_cost_center_id': emp.department_id.account_id.id if emp.department_id.account_id else None})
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
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
