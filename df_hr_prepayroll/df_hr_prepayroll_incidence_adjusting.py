'''
Created on 04/02/2013

@author: sucel
'''
from osv import fields, osv
import datetime
import time
from dateutil import relativedelta

class df_hr_prepayroll_incidence_adjusting(osv.osv):
    _name = "df.hr.prepayroll.incidence.adjusting"
    _description = "Adjust Incidence"    
    _columns = {
        'employee_id': fields.many2one('hr.employee','Employee',required = True, domain="[('status','!=','not_hired'),('status','!=','in_hiring')]", ondelete="cascade"),        
        'pay_period_id': fields.many2one('df.hr.pay.period', "Pay period", required=True),
        'reason_id': fields.many2one('hr.action.reason', "Reason", required=True),
        'reason_code': fields.related('reason_id','code', type="char", string = "Reason Code",store=True), 
        'value_hours': fields.float('Value', required=True),
        'cm_common_hospital': fields.float('Common disease(accident) at hospital',help = 'Hours for common disease(accident) at hospital'),
        'cm_common_house': fields.float('Common disease(accident) at home', help = 'Hours for common disease(accident) at home'),
        'cm_prof_hospital': fields.float('Professional disease(accident work) at hospital', help = 'Hours for professional disease(accident work) at hospital'),
        'cm_prof_house': fields.float('Professional disease(accident work) at home', help = 'Hours for professional disease(accident work) at home 50%'),     
    }
    
#    Validar que los ajustes se realicen despues del ultimo cierre de nomina.
#    def _check_dates(self, cr, uid, ids, context=None):
#        for obj in self.browse(cr,uid,ids):
#           if obj.date_start and obj.date_end:
#               date_start = datetime.datetime.strptime(obj.date_start,"%Y-%m-%d")
#               date_end =  datetime.datetime.strptime(obj.date_end,"%Y-%m-%d")
#               return True if date_start < date_end else False
#        return True
    
    def _check_is_hired_employee_date(self, cr, uid, ids, context=None):
        incidence_adjusting = self.browse(cr, uid, ids[0], context=None)
        return self.pool.get('hr.employee')._is_hired_period(cr,uid,incidence_adjusting.employee_id.id,incidence_adjusting.pay_period_id.start_date,incidence_adjusting.pay_period_id.end_date)
                
    def _check_reason_code(self, cr, uid, ids, context=None):
        for inc_adj in self.browse(cr,uid,ids,context=None):
            reason_code = inc_adj.reason_code 
            date_start = self.pool.get('df.hr.pay.period').read(cr,uid,inc_adj.pay_period_id.id,['start_date'])['start_date']        
            date_end = self.pool.get('df.hr.pay.period').read(cr,uid,inc_adj.pay_period_id.id,['end_date'])['end_date']                  
            list_ids = self.search(cr,uid,[('id','!=',inc_adj.id),('employee_id','=',inc_adj.employee_id.id)],context=None)
            for inc in self.browse(cr,uid,list_ids,context=None):                 
                reason = inc.reason_code
                date_s = self.pool.get('df.hr.pay.period').read(cr,uid,inc.pay_period_id.id,['start_date'])['start_date']
                date_e = self.pool.get('df.hr.pay.period').read(cr,uid,inc.pay_period_id.id,['end_date'])['end_date']
                if reason_code == reason:
                    if (date_start >= date_s and  date_start <= date_end) or (date_end >= date_s and  date_end <= date_e) or\
                       (date_e >= date_start and  date_e <= date_end) or (date_s >= date_start and date_s <= date_end): 
                        return False                
        return True  
   
    def _check_value_hours(self, cr, uid, ids, context=None):
        incidence_adjusting = self.browse(cr, uid, ids[0], context=None)
        contract_id = self.pool.get('hr.employee').read(cr,uid,incidence_adjusting.employee_id.id,['contract_id'])['contract_id'] 
        work_time_month = self.pool.get('hr.contract').read(cr,uid,contract_id[0],['work_time_month'])['work_time_month'] 
        if incidence_adjusting.value_hours <= 0.00:
            return False
        if incidence_adjusting.value_hours <= work_time_month:
            return True
        else:
            return False
        
    def _check_value_hours_CM(self, cr, uid, ids, context=None):
        incidence_adjusting = self.browse(cr, uid, ids[0], context=None)
        total_cm = incidence_adjusting.cm_common_hospital + incidence_adjusting.cm_common_house + incidence_adjusting.cm_prof_hospital + incidence_adjusting.cm_prof_house
        if incidence_adjusting.value_hours < total_cm or incidence_adjusting.value_hours < total_cm:
            return False
        else:
            return True
        
    def _check_new_record(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids, context=None)[0]
        dates_pay_period = self.pool.get('df.hr.pay.period').read(cr,uid,obj.pay_period_id.id,['start_date','end_date'],None) 
        if obj.reason_code != 'VAC':
            inc_ids = self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('employee_id','=',obj.employee_id.id),('contract_id','=',obj.contract_id.id),('reason_code','=',obj.reason_code),('date','>=',dates_pay_period['start_date']),('date','<=',dates_pay_period['end_date'])])
            return False if not inc_ids else True
        else: return True
                               
    
    _constraints = [
                      (_check_value_hours_CM, 'The sum of the values of the breakdown must equal the value. ', []),
                      (_check_is_hired_employee_date, 'The employee is not hired in the selected date.', []),
                      (_check_reason_code, 'Already there is a setting for this employee on this date for this reason.', []),
                      (_check_value_hours, 'The adjustment value must be less than or equal to the monthly working hours and greater than 0.00.', []),
                      (_check_new_record, 'To adjust this type of key assistance has to be the impact on the range of dates selected.', []),
                   ]
    
    _defaults ={'cm_common_hospital' : 0.0,
                'cm_common_house' : 0.0,
                'cm_prof_hospital' : 0.0,
                'cm_prof_house' : 0.0, 
                } 
    
    def on_change_reason_code(self,cr, uid, ids,reason_id, context=None):
        obj_reason = self.pool.get('hr.action.reason').browse(cr, uid,reason_id, context=context)
        reason_code = obj_reason.code        
        return {'value':{'reason_code':reason_code}}

df_hr_prepayroll_incidence_adjusting()