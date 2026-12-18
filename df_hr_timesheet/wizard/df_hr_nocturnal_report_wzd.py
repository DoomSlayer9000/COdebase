from osv import fields, osv
from tools.translate import _
import re
import time
import datetime
import os

class df_hr_nocturnal_report_wzd(osv.osv):
    _name = 'df.hr.nocturnal.report.wzd'
    _rec_name = 'quantity_hour'
    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee",readonly=True, ondelete="cascade"),
        'date': fields.date("Date",readonly=True),
        'quantity_hour': fields.float("Quantity of Hours"),
        'nocturnal_rank_id': fields.many2one('df.hr.classifier.nocturnal.rank', "Nocturnality Rank"),
        'attendance_id' : fields.many2one('df.hr.timesheet.attendance', 'Attendance'),
        'nocturnal_wzd_id' : fields.many2one('df.hr.nocturnal.report.tree.wzd', 'Nocturnality wizard'),
        'nocturnal_report_id' : fields.many2one('df.hr.nocturnal.report', 'Nocturnality Report')
    }
        
    def add_report(self, cr, uid, ids, context=None):
       
        if not context['nocturnal_rank_id'] or not context['quantity_hour']:
            raise osv.except_osv(_('Error'),_('The fields Nocturnality Rank and Quantity of Hours are required.'))
       
        nocturnal_report_id = self.pool.get('df.hr.nocturnal.report').create(cr,uid,{'employee_id':context['emp_id'],
                                                                                     'date':context['date'],
                                                                                     'nocturnal_rank_id':context['nocturnal_rank_id'],
                                                                                     'quantity_hour':context['quantity_hour'],
                                                                                     'attendance_id':context['attendance_id'], 
                                                                                     },context)
        
        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,context['attendance_id'],['shift_change'])['shift_change']
        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[context['attendance_id']],{'shift_change': not shift_change}, context=context)
        self.write(cr,uid,ids,{'nocturnal_report_id': nocturnal_report_id}, context=context)        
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
    
    def cancel_report(self, cr, uid, ids, context=None):       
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
    
    
df_hr_nocturnal_report_wzd()

class df_hr_nocturnal_report_tree_wzd(osv.osv):
    _name = 'df.hr.nocturnal.report.tree.wzd'
    _columns = {
        'name': fields.char('Name', size = 32,),
        'nocturnal_report_ids': fields.one2many('df.hr.nocturnal.report.wzd','nocturnal_wzd_id',string="Nocturnality reports"),
    } 
        
    def onchange_report(self,cr,uid,ids,nocturnal_report_ids,context=False):
        for report in nocturnal_report_ids:
            if report[0]==2:
                self.pool.get('df.hr.nocturnal.report').unlink(cr,uid,[self.pool.get('df.hr.nocturnal.report.wzd').read(cr,uid,report[1],['nocturnal_report_id'])['nocturnal_report_id'][0]], context=context)
            elif report[0]==1:
                self.pool.get('df.hr.nocturnal.report').write(cr,uid,[self.pool.get('df.hr.nocturnal.report.wzd').read(cr,uid,report[1],['nocturnal_report_id'])['nocturnal_report_id'][0]],report[2], context=context)
        return False
       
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
df_hr_nocturnal_report_tree_wzd()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
