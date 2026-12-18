from osv import fields, osv
from df_hr_timesheet import df_hr_shift_resource_calendar_change
from datetime import datetime, timedelta
import time
from tools.translate import _

class df_hr_subsidy_maternity_license(osv.osv):
    """
        Desoft's solution to manage the maternity license of the company employees
        that he inherits for extension of the class maternity license.
    """
    _name = "df.hr.subsidy.maternity.license"
    _inherit = "df.hr.subsidy.maternity.license"
    
    def create(self, cr, uid, vals,context=None):
        """
            Create the incidences in the attendance card, generated from the module of Subsidy 
            for the maternity license.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param vals: Dictionary it contains the values of the fields of the model.                                 
            :param context: additional data from the view.
            
            return: ID of the register of the model.
        """
        id = super(df_hr_subsidy_maternity_license, self).create(cr, uid ,vals, context=context)        
        start = datetime.strptime(vals['start_date'],"%Y-%m-%d")
        type=self.pool.get('df.hr.classifier.subsidy.type.license').browse(cr,uid,vals['type_license'])
        day=0
        if type.code=='pr' or type.code=='po':
            day=vals['weeks']*7-1
        else:
            day=vals['days']-1
        end = start + timedelta(days=day)
        contract_id = self.pool.get('hr.employee').read(cr,uid,vals['employee_id'],['contract_id'])['contract_id']
        incidence_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                  [('employee_id','=',vals['employee_id']),('contract_id','=',contract_id[0])])
        incidences=self.pool.get('df.hr.timesheet.incidence').browse(cr,uid,incidence_ids)
        context['del'] = True
        for incidence in incidences:
            if datetime.strptime(incidence.date,"%Y-%m-%d") >= start and datetime.strptime(incidence.date,"%Y-%m-%d") <= end:
                        self.pool.get('df.hr.timesheet.incidence').unlink(cr, uid, [incidence.id], context=context)
        reason_LM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','LM')])
        reason_RSM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','RSM')])
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        work_day_off=False
        if contract_id:
            job_id=self.pool.get('hr.contract').read(cr,uid,contract_id[0],['job_id'])['job_id']
            if job_id:
                work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
        while start <= end:
            work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0], str(start.date()))
            if work_schedule_id:
                shift_id=False
                worked_time = 8.0
                shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(start.date()))
                if shift_id and shift_id[0]:
                    worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']   
                    if worked_time != 0 or work_day_off:
                        if type.code=='pr' or type.code=='po':
                            self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                            'employee_id':vals['employee_id'],
                                            'contract_id':contract_id[0],
                                            'reason_id':reason_LM[0],
                                            'date':str(start.date()),
                                            'quantity_hour':worked_time}, context=context)
                        else: 
                            self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                            'employee_id':vals['employee_id'],
                                            'contract_id':contract_id[0],
                                            'reason_id':reason_RSM[0],
                                            'date':str(start.date()),
                                            'quantity_hour':worked_time}, context=context)
            start+=timedelta(days=1)
        return id
    
    def write(self, cr, uid, ids, vals,context=None):        
        """
            Update the incidences in the attendance card, generated from the module of Subsidy 
            for the maternity license.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.     
            :param vals: Dictionary it contains the values of the fields of the model.                                 
            :param context: additional data from the view.
            
            return: ID of the register of the model.
        """
        id = super(df_hr_subsidy_maternity_license, self).write(cr, uid, ids,vals, context=context)
        for id in ids:
            reads = self.read(cr, uid, id, ['type_license','start_date','end_date','weeks','days','employee_id'], context=context)
            type_id=reads['type_license'][0]
            if vals.has_key('type_license'):
                 type_id=vals['type_license']
            type=self.pool.get('df.hr.classifier.subsidy.type.license').browse(cr,uid,type_id)
            day=0
            if type.code=='pr' or type.code=='po':
                day=reads['weeks']*7-1
                if vals.has_key('weeks'):
                    day=vals['weeks']*7-1                
            else:
                day=reads['days']-1
                if vals.has_key('days'):
                    day=vals['days']-1
            start_date=reads['start_date']
            if vals.has_key('start_date'):
                start_date=vals['start_date']
            start = datetime.strptime(start_date,"%Y-%m-%d")
            end =  start + timedelta(days=day)
            reason_LM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','LM')])
            reason_RSM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','RSM')])
            contract_id = self.pool.get('hr.employee').read(cr,uid,reads['employee_id'][0],['contract_id'])['contract_id']
            if type.code=='pr' or type.code=='po':
                incidence_up_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_LM[0]),
                                                     ('date','>=',reads['start_date']),
                                                     ('date','<=',reads['end_date'])])
            else:
                incidence_up_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_RSM[0]),
                                                     ('date','>=',reads['start_date']),
                                                     ('date','<=',reads['end_date'])])    
            incidence_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                            [('employee_id','=',reads['employee_id'][0]),
                                             ('contract_id','=',contract_id[0]),
                                             ('id','not in',incidence_up_ids)])
            incidences=self.pool.get('df.hr.timesheet.incidence').browse(cr,uid,incidence_ids)
            context['del'] = True 
            for incidence in incidences:
                if datetime.strptime(incidence.date,"%Y-%m-%d") >= start and datetime.strptime(incidence.date,"%Y-%m-%d") <= end:
                    self.pool.get('df.hr.timesheet.incidence').unlink(cr, uid, [incidence.id], context=context)            
            self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_up_ids, context=context)
            company_id = self.pool.get('res.users')._get_company(cr,uid)
            contract_id = self.pool.get('hr.employee').read(cr,uid,reads['employee_id'][0],['contract_id'])['contract_id']
            work_day_off=False
            if contract_id:
               job_id=self.pool.get('hr.contract').read(cr,uid,contract_id[0],['job_id'])['job_id']
               if job_id:
                   work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
            while start <= end:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    worked_time = 8.0
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']   
                        if worked_time != 0 or work_day_off:
                            if type.code=='pr' or type.code=='po':
                                self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                            'employee_id':reads['employee_id'][0],
                                            'contract_id':contract_id[0],
                                            'reason_id':reason_LM[0],
                                            'date':str(start.date()),
                                            'quantity_hour':worked_time}, context=context)
                            else: 
                                self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                                'employee_id':reads['employee_id'][0],
                                                'contract_id':contract_id[0],
                                                'reason_id':reason_RSM[0],
                                                'date':str(start.date()),
                                                'quantity_hour':worked_time}, context=context)
                start+=timedelta(days=1)
                   
        return id

    def unlink(self, cr, uid, ids, context=None):
        """
            When eliminating  a register of the model eliminates the incidences 
            become a partner of that register.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                      
            :param context: additional data from the view.
            
            return: call to the huge method.
        """
        if not context:
            context = {}
        for id in ids:
            reads = self.read(cr, uid, id, ['type_license','start_date','end_date','employee_id'], context=context)
            type_id=reads['type_license'][0]
            type=self.pool.get('df.hr.classifier.subsidy.type.license').browse(cr,uid,type_id)
            reason_LM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','LM')])
            reason_RSM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','RSM')])
            contract_id = self.pool.get('hr.employee').read(cr,uid,reads['employee_id'][0],['contract_id'])['contract_id']
            if type.code=='pr' or type.code=='po': 
                incidence_del_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_LM[0]),
                                                     ('date','>=',reads['start_date']),
                                                     ('date','<=',reads['end_date'])])
            else:
                 incidence_del_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_RSM[0]),
                                                     ('date','>=',reads['start_date']),
                                                     ('date','<=',reads['end_date'])])
            context['del'] = True 
            self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_del_ids,context=context)
        return super(df_hr_subsidy_maternity_license, self).unlink(cr, uid, ids, context=context)

df_hr_subsidy_maternity_license()

class df_hr_subsidy_medical_certificate(osv.osv):
    """
        Desoft's solution to manage the medical certificate of the company employees
        that he inherits for extension of the class medical certificate.
    """
    _name = "df.hr.subsidy.medical.certificate"
    _inherit = "df.hr.subsidy.medical.certificate"
    
    def create(self, cr, uid, vals,context=None):        
        """
            Create the incidences in the attendance card, generated from the module of Subsidy 
            for the medical certificate.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param vals: Dictionary it contains the values of the fields of the model.                                 
            :param context: additional data from the view.
            
            return: ID of the register of the model.
        """
        id = super(df_hr_subsidy_medical_certificate, self).create(cr, uid ,vals, context=context)
        obj = self.browse(cr,uid,id)
        start = datetime.strptime(obj.start_date_certificate,"%Y-%m-%d")
        end =  datetime.strptime(obj.end_date_certificate,"%Y-%m-%d")       
        pay_from = datetime.strptime(obj.pay_from,"%Y-%m-%d")
        contract_id = self.pool.get('hr.employee').read(cr,uid,vals['employee_id'],['contract_id'])['contract_id']
        incidence_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                    [('employee_id','=',vals['employee_id']),('contract_id','=',contract_id[0])])
        incidences=self.pool.get('df.hr.timesheet.incidence').browse(cr,uid,incidence_ids)
        
        context['del'] = True
        for incidence in incidences:
            if datetime.strptime(incidence.date,"%Y-%m-%d") >= start and datetime.strptime(incidence.date,"%Y-%m-%d") <= end:
                self.pool.get('df.hr.timesheet.incidence').unlink(cr, uid, [incidence.id], context=context)
        reason_CM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','CM')])
        reason_CAR = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','CAR')])
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        work_day_off=False
        if contract_id:
            job_id=self.pool.get('hr.contract').read(cr,uid,contract_id[0],['job_id'])['job_id']
            if job_id:
                work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
        if start < pay_from:
            pay_from_tmp = pay_from 
            while pay_from_tmp <= end:
               work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(pay_from_tmp.date()))
               if work_schedule_id:
                   shift_id=False
                   worked_time = 8.0
                   shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(pay_from_tmp.date()))
                   if shift_id and shift_id[0]:
                       worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                       if worked_time != 0 or work_day_off:
                           self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                            'employee_id':vals['employee_id'],
                                            'contract_id': contract_id[0],
                                            'reason_id':reason_CM[0],
                                            'date': str(pay_from_tmp.date()),
                                            'quantity_hour':worked_time}, context=context) 
               pay_from_tmp+=timedelta(days=1)
            if pay_from > end:
               days = pay_from - end
               pay_from = pay_from -timedelta(days=days.days)   
            while start < pay_from:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    worked_time = 8.0
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                        if worked_time != 0 or work_day_off:
                            self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                            'employee_id':vals['employee_id'],
                                            'contract_id': contract_id[0],
                                            'reason_id':reason_CAR[0],
                                            'date': str(start.date()),
                                            'quantity_hour':worked_time}, context=context)
                start+=timedelta(days=1)
        else:        
            while start <= end:
                work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(start.date()))
                if work_schedule_id:
                    shift_id=False
                    worked_time = 8.0
                    shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(start.date()))
                    if shift_id and shift_id[0]:
                        worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                        if worked_time != 0 or work_day_off:
                            self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                            'employee_id':vals['employee_id'],
                                            'contract_id': contract_id[0],
                                            'reason_id':reason_CM[0],
                                            'date': str(start.date()),
                                            'quantity_hour':worked_time}, context=context)
                start+=timedelta(days=1)
        return id
    
    def write(self, cr, uid, ids, vals,context=None):        
        """
            Update the incidences in the attendance card, generated from the module of Subsidy 
            for the medical certificate.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.     
            :param vals: Dictionary it contains the values of the fields of the model.                                 
            :param context: additional data from the view.
            
            return: ID of the register of the model.
        """
        id = super(df_hr_subsidy_medical_certificate, self).write(cr, uid, ids,vals, context=context)
        for id in ids:
            reads = self.read(cr, uid, id, ['start_date_certificate','end_date_certificate','certificate_days','employee_id','pay_from'], context=context)
            start_date=reads['start_date_certificate']
            day=reads['certificate_days']
            pay_from = reads['pay_from']
            end_date = reads['end_date_certificate']
            reason_CM = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','CM')])
            reason_CAR = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','CAR')])
            if not context:
                context = {}
            context['del'] = True
            contract_id = self.pool.get('hr.employee').read(cr,uid,reads['employee_id'][0],['contract_id'])['contract_id']
            incidence_ids =self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_CAR[0]),
                                                     ('date','>=',reads['start_date_certificate']),
                                                     ('date','<=',reads['end_date_certificate'])
                                                     ])
            self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_ids,context = context)
            incidence_ids =self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_CM[0]),
                                                     ('date','>=',reads['start_date_certificate']),
                                                     ('date','<=',reads['end_date_certificate'])
                                                     ])
            self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_ids,context = context)
            if vals.has_key('start_date_certificate'):
                start_date=vals['start_date_certificate']
            if vals.has_key('certificate_days'):
                day=vals['certificate_days']
            if vals.has_key('pay_from'):
                pay_from=vals['pay_from']
            start = datetime.strptime(start_date,"%Y-%m-%d")
            end =  start + timedelta(days=day-1)
            pay_date = datetime.strptime(pay_from,"%Y-%m-%d")         
            company_id = self.pool.get('res.users')._get_company(cr,uid)
            work_day_off=False
            if contract_id:
                job_id=self.pool.get('hr.contract').read(cr,uid,contract_id[0],['job_id'])['job_id']
                if job_id:
                    work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
            if start < pay_date:
               pay_date_tmp = pay_date 
               while pay_date_tmp <= end:
                   work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(pay_date_tmp.date()))
                   if work_schedule_id:
                       shift_id=False
                       worked_time = 8.0
                       shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(pay_date_tmp.date()))
                       if shift_id and shift_id[0]:
                           worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                           if worked_time != 0 or work_day_off:
                               self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                                'employee_id':reads['employee_id'][0],
                                                'contract_id':contract_id[0],
                                                'reason_id':reason_CM[0],
                                                'date': str(pay_date_tmp.date()),
                                                'quantity_hour':worked_time}, context=context) 
                   pay_date_tmp+=timedelta(days=1) 
               while start < pay_date:
                    work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(start.date()))
                    if work_schedule_id:
                        shift_id=False
                        worked_time = 8.0
                        shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(start.date()))
                        if shift_id and shift_id[0]:
                            worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                            if worked_time != 0 or work_day_off:
                                self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                                'employee_id':reads['employee_id'][0],
                                                'contract_id':contract_id[0],
                                                'reason_id':reason_CAR[0],
                                                'date': str(start.date()),
                                                'quantity_hour':worked_time}, context=context)
                    start+=timedelta(days=1)
            else:        
                while start <= end:
                    work_schedule_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr,uid,contract_id[0],str(start.date()))
                    if work_schedule_id:
                        shift_id=False
                        worked_time = 8.0
                        shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],str(start.date()))
                        if shift_id and shift_id[0]:
                            worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id[0],['worked_time'])['worked_time']
                            if worked_time != 0 or work_day_off:
                                self.pool.get('df.hr.timesheet.incidence').create(cr, uid, {
                                                'employee_id':reads['employee_id'][0],
                                                'contract_id':contract_id[0],                                            
                                                'reason_id':reason_CM[0],
                                                'date': str(start.date()),
                                                'quantity_hour':worked_time}, context=context)
                    start+=timedelta(days=1)
        return id

    def unlink(self, cr, uid, ids, context=None):
        """
            When eliminating a register of the model eliminates the incidences 
            become a partner of that register.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                      
            :param context: additional data from the view.
            
            return: call to the huge method.
        """
        if not context:
            context = {}
        context['del'] = True
        for id in ids:
            reads = self.read(cr, uid, id, ['start_date_certificate','end_date_certificate','employee_id','pay_from'], context=context)
            start_date=reads['start_date_certificate']            
            pay_from = reads['pay_from']            
            start = datetime.strptime(start_date,"%Y-%m-%d")            
            pay_date = datetime.strptime(pay_from,"%Y-%m-%d")
            reason_CM=self.pool.get('hr.action.reason').search(cr,uid,[('code','=','CM')])
            reason_CAR=self.pool.get('hr.action.reason').search(cr,uid,[('code','=','CAR')])            
            contract_id = self.pool.get('hr.employee').read(cr,uid,reads['employee_id'][0],['contract_id'])['contract_id']
            if start < pay_date:
                incidence_del_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_CM[0]),
                                                     ('date','>=',reads['pay_from']),
                                                     ('date','<=',reads['end_date_certificate'])])
                
                incidence_del_car_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                    [('employee_id','=',reads['employee_id'][0]),
                                                     ('contract_id','=',contract_id[0]),
                                                     ('reason_id','=',reason_CAR[0]),
                                                     ('date','>=',reads['start_date_certificate']),
                                                     ('date','<=',reads['pay_from'])])
                self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_del_ids,context=context)
                self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_del_car_ids,context=context)                
            else:
                incidence_del_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,
                                                [('employee_id','=',reads['employee_id'][0]),
                                                 ('contract_id','=',contract_id[0]),
                                                 ('reason_id','=',reason_CM[0]),
                                                 ('date','>=',reads['start_date_certificate']),
                                                 ('date','<=',reads['end_date_certificate'])])
                self.pool.get('df.hr.timesheet.incidence').unlink(cr,uid,incidence_del_ids,context=context)
                
            
        return super(df_hr_subsidy_medical_certificate, self).unlink(cr, uid, ids, context=context)

df_hr_subsidy_medical_certificate()


class df_hr_timesheet_incidence(osv.osv):
    """
        Desoft's solution to manage the employee's absences in a work shift
        that he inherits for extension of the class Incidences to verify 
        that a generated incidence from the module of subsidy cannot be modified 
        nor eliminated but it is through the same module.
    """
    _inherit = 'df.hr.timesheet.incidence'
    
    def write(self, cr, uid, ids,vals, context=None):
        reads = self.read(cr, uid, ids, ['reason_code','employee_id','date','attendance_id'])
        for read in reads:
            if 'attendance_id' not in vals or not vals['attendance_id']:
                if read['reason_code'] in 'LM,RSM,LSS':
                   list_ids = self.pool.get('df.hr.subsidy.maternity.license').search(cr,uid,[('employee_id','=',read['employee_id'][0]),('start_date','<=',read['date']),('end_date','>=',read['date'])])
                   if list_ids:
                       raise osv.except_osv(_('Error'),_("You can't modify the incidence because it was created by a maternity licence!"))
                elif read['reason_code'] == 'CM' or read['reason_code'] == 'CAR':
                   list_ids = self.pool.get('df.hr.subsidy.medical.certificate').search(cr,uid,[('employee_id','=',read['employee_id'][0]),('start_date_certificate','<=',read['date']),('end_date_certificate','>=',read['date'])])
                   if list_ids:
                       raise osv.except_osv(_('Error'),_("You can't modify the incidence because it was created by a medical certificate!"))   
        return super(df_hr_timesheet_incidence, self).write(cr, uid, ids,vals, context=context)
     
    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        reads = self.read(cr, uid, ids, ['reason_code','employee_id','date','attendance_id'])
        for read in reads:
            if read['attendance_id']:
                if read['reason_code'] and read['reason_code'] in 'LM,RSM,LSS':
                   list_ids = self.pool.get('df.hr.subsidy.maternity.license').search(cr,uid,[('employee_id','=',read['employee_id'][0]),('start_date','<=',read['date']),('end_date','>=',read['date'])])
                   if list_ids and 'del' not in context: 
                       raise osv.except_osv(_('Error'),_("You can't remove the incidence because it was created by a maternity licence!"))
                elif read['reason_code'] and read['reason_code'] in 'CM,CAR':
                   list_ids = self.pool.get('df.hr.subsidy.medical.certificate').search(cr,uid,[('employee_id','=',read['employee_id'][0]),('start_date_certificate','<=',read['date']),('end_date_certificate','>=',read['date'])])
                   if list_ids and 'del' not in context: 
                       raise osv.except_osv(_('Error'),_("You can't remove the incidence because it was created by a medical certificate!"))   
        return super(df_hr_timesheet_incidence, self).unlink(cr, uid, ids, context=context)
    
df_hr_timesheet_incidence()

