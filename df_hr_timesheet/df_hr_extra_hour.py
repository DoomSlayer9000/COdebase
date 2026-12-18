'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import re
import time
import datetime
import os
from dateutil import relativedelta

class df_hr_extra_hour(osv.osv):
    """Extra hours that an employee work on a date"""
    
    _name = 'df.hr.extra.hour'
    _rec_name = 'quantity_hour'
    
    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee", required=True, ondelete="cascade"),
        'date': fields.date("Date", required=True),
        'quantity_hour': fields.float("Quantity of Hours", required=True),
        'hours_to_be_pay': fields.float("Hours to be pay",),
        'contract_id': fields.many2one('hr.contract',"Employee contract",required=True, ondelete='cascade')
    }    
    
    _defaults = {                 
                 'date': lambda *a: time.strftime("%Y-%m-%d"),
                }
    
    _sql_constraints = [
              ('employee_date_uniq', 'unique(employee_id,date)', 'There is another record of extra hours for this employee in the work shift!'),
    ]
    
df_hr_extra_hour()

class df_hr_nocturnal_report(osv.osv):
    """Nocturnal work of an employee on a date"""
    
    _name = 'df.hr.nocturnal.report'
    _rec_name = 'quantity_hour'
    
    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee", required=True, ondelete="cascade"),
        'date': fields.date("Date", required=True),
        'quantity_hour': fields.float("Quantity of hours", required=True),
        'nocturnal_rank_id': fields.many2one('df.hr.classifier.nocturnal.rank', "Nocturnality Rank", required=True, ondelete="cascade"),
        'attendance_id' : fields.many2one('df.hr.timesheet.attendance', 'Attendance', ondelete="cascade")
    } 
    
    _defaults = {                 
                 'date': lambda *a: time.strftime("%Y-%m-%d"),
                }
    
    _sql_constraints = [
              ('employee_date_uniq', 'unique(employee_id,date,nocturnal_rank_id)', 'There is another nocturnality report on the range for this employee in the work shift!'),
    ]
    
    def _check_new_report1(self, cr, uid, ids, context=None):   
        read = self.read(cr,uid,ids[0],['quantity_hour','nocturnal_rank_id'])
        if read ['quantity_hour'] > self.pool.get('df.hr.classifier.nocturnal.rank').read(cr,uid,read ['nocturnal_rank_id'][0],['hours'])['hours']:
            return False
        return True
        
    _constraints = [
                     (_check_new_report1, "The quantity of hours can't exceed the range.",[])
                   ]
    
    def write(self,cr,uid,ids,vals,context=None):
        reads = self.read(cr, uid, ids, ['attendance_id'])
        for read in reads:
            get_data = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,read['attendance_id'][0],['get_data'])['get_data']    
            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[read['attendance_id'][0]],{'get_data': not get_data},context)
        return super(df_hr_nocturnal_report, self).write(cr, uid, ids,vals, context=context)
    
    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        reads = self.read(cr, uid, ids, ['attendance_id'])
        super(df_hr_nocturnal_report, self).unlink(cr, uid, ids, context=context)
        for read in reads:
            if read['attendance_id'] and self.pool.get('df.hr.timesheet.attendance').browse(cr,uid,read['attendance_id'][0]):
                get_data = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,read['attendance_id'][0],['get_data'])['get_data']    
                self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[read['attendance_id'][0]],{'get_data': not get_data},context)
        return True
    
df_hr_nocturnal_report()

 