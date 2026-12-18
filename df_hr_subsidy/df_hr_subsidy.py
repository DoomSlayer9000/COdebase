# -*- coding: utf-8 -*-
from osv import fields, osv
import time
from df_hr_base import *
from df_hr import *
from datetime import datetime, date, timedelta
from tools.translate import _ 
from df_hr_base.df_hr_utils import _check_unique

class df_hr_classifier_subsidy_type_license(osv.osv):
    """
        Desoft's solution to manage the types of license.
    """ 
    _name = "df.hr.classifier.subsidy.type.license"
    _description = "Types of license"
    _columns = {
        'code': fields.char('Code', size=3,),        
        'name': fields.char('Type of license', size=128, required=True, translate=True),              
    }

    def _check_code(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('code',))

    _constraints = [
        (_check_unique, 'Name must be unique!', ['name']),
        (_check_code, 'The code must be unique!', ['code'])
    ]
    
    _sql_constraints = [
        ('name_unique', 'unique(name)','Name must be unique!'),
        ('code_uniq', 'unique(code)', 'The code must be unique!'),
    ]
    
    def unlink(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['code'], context=context)
        for record in reads:
            code = record['code']
            if code and code in 'pr,po,rm':
                raise osv.except_osv(_('Error'),_("You can not delete this type of license because it belongs to the domain's application!"))
        return super(df_hr_classifier_subsidy_type_license, self).unlink(cr, uid, ids, context=context)
    
    def write(self, cr, uid, ids,values, context=None):
        reads = self.read(cr, uid, ids, ['code'], context=context)
        for record in reads:
           code = record['code']
           if code and code in 'pr,po,rm' and 'name' in values:
                raise osv.except_osv(_('Error'),_("You can not modify this type of license because it belongs to the domain's application!"))
        return super(df_hr_classifier_subsidy_type_license, self).write(cr, uid, ids,values, context=context)

df_hr_classifier_subsidy_type_license()

class df_hr_classifier_subsidy_diagnostic(osv.osv):
    """
        Desoft's solution to manage the diagnoses broadcast by way of subsidies.
    """
    _name = "df.hr.classifier.subsidy.diagnostic"
    _description = "Diagnostic"
    _columns = {
        'code': fields.char('Code', size=3,),        
        'name': fields.char('Diagnostic', size=128, required=True, translate=True),              
    }

    def _check_code(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('code',))


    _constraints = [
        (_check_unique, 'Name must be unique!', ['name']),
        (_check_code, 'The code must be unique!', ['code'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)','Name must be unique!'),
        ('code_uniq', 'unique(code)', 'The code must be unique!'),
    ]

df_hr_classifier_subsidy_diagnostic()

class df_hr_subsidy_maternity_license(osv.osv):
    """
        Desoft's solution to manage the licenses of maternity.
    """
    _name = "df.hr.subsidy.maternity.license"
    _description = "Maternity license"    
    
    def write(self, cr, uid, ids,values, context=None):
        id = super(df_hr_subsidy_maternity_license, self).write(cr, uid, ids,values, context=context)
        reads = self.read(cr, uid, ids, ['paid'], context=context)
        for record in reads:
           paid = record['paid']
           if paid:
                raise osv.except_osv(_('Error'),_("You can not modify this maternity license because it is already paid!"))
        return id    
    
    def create(self, cr, uid, values, context=None):
        id = super(df_hr_subsidy_maternity_license, self).create(cr, uid, values, context=context)    
        status_changed = self.pool.get('hr.employee').read(cr, uid,values['employee_id'],['status_changed'])['status_changed']
        self.pool.get('hr.employee').write(cr, uid,[values['employee_id']],{'status_changed': not status_changed}, context=context)
        return id
    
    def unlink(self, cr, uid, ids,context=None):
        reads = self.read(cr, uid, ids, ['employee_id'], context=context)
        for read in reads:
            job_id = self.pool.get('hr.employee').browse(cr, uid,read['employee_id'][0]).job_id.id
            cont_ids = self.pool.get('hr.contract').search(cr, uid,[('occupied_tmp_vacancy','=',True),('job_id','=',job_id),('state','in',('draft','confirm','approved'))],context=context)
            if cont_ids:
                raise osv.except_osv(_('Error'),_("You can not delete this license because there are employees who are occupying the temporal job created due to this license. In order to carry out this operation successfully you have to cancel o reject those contracts."))
        super(df_hr_subsidy_maternity_license, self).unlink(cr, uid, ids,context=context)    
        for read in reads:
            status_changed = self.pool.get('hr.employee').read(cr, uid,read['employee_id'][0],['status_changed'])['status_changed']
            self.pool.get('hr.employee').write(cr, uid,[read['employee_id'][0]],{'status_changed': not status_changed}, context=context)
        return True
           
    def _validate_weeks_days_license(self, cr, uid,ids, context=None):   
        """
            Verify for prenatal and postnatal type licenses than the value 
            of them week and days be bigger than zero.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        weeks = self.read(cr, uid, ids,['weeks'], None)
        days = self.read(cr, uid, ids,['days'], None) 
        types = self.read(cr, uid, ids,['type_license_id'], None)       
        for type in types:
            if type['type_license_id'] == 'pr' or type['type_license_id'] == 'po':
                for record in weeks:
                    if record['weeks'] < 0:
                        return False        
                return True
            else:
                for record in days:
                    if record['days'] < 0:
                        return False        
                return True
      
    def _validate_weeks_license_prenatal(self, cr, uid,ids, context=None):
        """
            Verify for the licenses of prenatal type that the 
            value of the weeks does not exceed of 8.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        types = self.read(cr, uid, ids,['type_license_id'], None)
        for type in types:
            if type['type_license_id'] == 'pr':
                reads = self.read(cr, uid, ids,['weeks'], None)      
                for record in reads:
                    if record['weeks'] > 8 or record['weeks'] < 1:
                        return False 
                    else: return True
            else: continue 
        return True
    
    def _validate_weeks_license_postnatal(self, cr, uid,ids, context=None):
        """
            Verify for the licenses of postnatal type that the value of the weeks is equal to 6.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        types = self.read(cr, uid, ids,['type_license_id'], None)
        for type in types:
            if type['type_license_id'] == 'po':
                reads = self.read(cr, uid, ids,['weeks'], None)      
                for record in reads:
                    if record['weeks'] != 6:
                        return False 
                    else: return True
            else: continue 
        return True 
    
    def _validate_days_maternity_resolution(self, cr, uid,ids, context=None):
        """
            Verify for the maternity resolution that the 
            value of the days does not exceed of 365 days.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        types = self.read(cr, uid, ids,['type_license_id'], None)
        for type in types:
            if type['type_license_id'] == 'rm':
                reads = self.read(cr, uid, ids,['days'], None)      
                for record in reads:
                    if record['days'] < 1 or record['days'] > 365:
                        return False 
                    else: return True
            else: continue 
        return True
    
    def _validate_new_license(self, cr, uid, ids, context=None):   
        """
            Verify that two licenses in the same period of dates not exist.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
            
            :raise: osv.except_osv() A maternity resolution can be added only if it has previously issued a license postnatal!
            
            :raise: osv.except_osv() Start date is not valid!
                         
        """
        for lic_mat in self.browse(cr,uid,ids,context):             
             if lic_mat.type_license_id == 'rm':
                 if not self._validate_new_license_resolution(cr, uid, ids):
                     raise osv.except_osv(_('Error'),_("A maternity resolution can be added only if it has previously issued a license postnatal!"))
             
             if lic_mat.type_license_id == 'po':
                 if not self._validate_new_license_postnatal(cr, uid, ids):
                     raise osv.except_osv(_('Error'),_("Start date is not valid!"))
             
             if lic_mat.type_license_id == 'pr' or lic_mat.type_license_id == 'po':
                 start = datetime.strptime(lic_mat.start_date,"%Y-%m-%d")
                 end = start + timedelta(days=lic_mat.weeks*7-1)
             else:
                 start = datetime.strptime(lic_mat.start_date,"%Y-%m-%d")
                 end = start + timedelta(days=lic_mat.days-1)
                                          
             list_id = self.search(cr,uid,[('id','!=',lic_mat.id),('employee_id','=',lic_mat.employee_id.id)],context=context)
             for record in self.browse(cr,uid,list_id,context):
                start_date = datetime.strptime(record.start_date,"%Y-%m-%d")
                end_date = datetime.strptime(record.end_date,"%Y-%m-%d") 
               
                if start_date >= start and  start_date <= end: 
                    return False
                if end_date >= start and  end_date <= end:
                    return False
                if end >= start_date and  end <= end_date:
                    return False
                if start >= start_date and start <= end_date:
                    return False                
        return True 
    
    def _validate_new_license_resolution(self, cr, uid, ids, context=None):
        """
            Verify that the employee have a previous license of postnatal type on the date of resolution.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        for lic_mat in self.browse(cr,uid,ids,context):           
            list_id = self.search(cr,uid,[('id','!=',lic_mat.id),('employee_id','=',lic_mat.employee_id.id)],context=context) 
            for lic in self.browse(cr,uid,list_id,context):
                type = lic.type_license_id                
                if type == 'po':
                    return True            
        return False
    
    def _validate_new_license_postnatal(self, cr, uid, ids, context=None):
        """
            Verify that to request a postnatal second the starting date of the same one should be consecutive of the previous.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        for lic_mat in self.browse(cr,uid,ids,context):            
            tmp = datetime.strptime(lic_mat.start_date,"%Y-%m-%d")
            start_date = tmp + timedelta(days=lic_mat.days-1)           
            list_id = self.search(cr,uid,[('id','!=',lic_mat.id),('employee_id','=',lic_mat.employee_id.id)],context=context) 
            if len(list_id)%2==0:
                return True
            lic = self.browse(cr,uid,list_id[len(list_id)-1],context)                                         
            if lic.type_license_id  == 'po':
                if datetime.strptime(lic.end_date,"%Y-%m-%d") == start_date:
                    return True
        return False
        
    def _validate_dates_start(self, cr, uid, ids, context=None): 
        """
            You verify that the starting date of the license find between seven days 
            before to the present-day date and the present-day date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        start_dates = self.read(cr, uid, ids,['start_date'], None)
        for start_date in start_dates:                        
            range =  datetime.now() - timedelta(days=datetime.now().date().day + 1)
            if datetime.strptime(start_date['start_date'],"%Y-%m-%d") > datetime.now() or datetime.strptime(start_date['start_date'],"%Y-%m-%d") < range:
                return False             
        return True 
     
    def _validate_dates_emission(self, cr, uid, ids, context=None):
         """
            Verify that the issuing date find between the starting date 
            of the license and the present-day date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
         start_dates = self.read(cr, uid, ids,['start_date'], None)
         emission_dates = self.read(cr, uid, ids,['emission_date'], None)                
         for start_date in start_dates:
             for emission_date in emission_dates:
                 if datetime.strptime(emission_date['emission_date'],"%Y-%m-%d") > datetime.now() or datetime.strptime(emission_date['emission_date'],"%Y-%m-%d") < datetime.strptime(start_date['start_date'],"%Y-%m-%d"):
                     return False
         return True  
    
    def _validate_dates_report(self, cr, uid, ids, context=None): 
        """
            Verify that the date of report find between the starting date 
            of the license and the present-day date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        start_dates = self.read(cr, uid, ids,['start_date'], None)       
        report_dates = self.read(cr, uid, ids,['report_date'], None)        
        for start_date in start_dates:       
            for record_date in report_dates:
                if datetime.strptime(record_date['report_date'],"%Y-%m-%d") > datetime.now() or datetime.strptime(record_date['report_date'],"%Y-%m-%d") < datetime.strptime(start_date['start_date'],"%Y-%m-%d"):
                    return False 
        return True  
    
    def _validate_employee_certificate(self, cr, uid, ids, context=None):       
       """
            Verify that an employee not have a license of maternity and 
            a health certificate in the same status of date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       cert = self.pool.get('df.hr.subsidy.medical.certificate')
       for lic in self.browse(cr, uid, ids, context):
           start_date = datetime.strptime(lic.start_date,"%Y-%m-%d")
           if lic.type_license_id == 'pr' or lic.type_license_id == 'po':                 
                 end_date = start_date + timedelta(days=lic.weeks*7-1)
           else:                 
                 end_date = start_date + timedelta(days=lic.days-1)
                 
           list_ids = cert.search(cr,uid,[('employee_id','=',lic.employee_id.id)],context=context)
           for cert in cert.browse(cr, uid, list_ids, context):
               start = datetime.strptime(cert.start_date_certificate,"%Y-%m-%d") 
               end =  datetime.strptime(cert.end_date_certificate,"%Y-%m-%d")
               if start_date >= start and  start_date <= end: 
                    return False
               if end_date >= start and  end_date <= end:
                    return False
               if start >= start_date and start <= end_date:
                    return False
               if end >= start_date and end <= end_date:
                    return False
       return True 
    
    def _validate_new_record(self, cr, uid, ids, context=None):       
       for lic in self.browse(cr, uid, ids, context):
           if lic.employee_id.status in 'med_certificate':
               return False
       return True        
        
    def onchange_date(self,cr, uid, ids, start_date,weeks,days,type_license_id,emission_date,report_date,context=None):
        """
             Update the value of the fields he dates end, date of emission and date of report 
             every time that he changes the value of the fields date start, weeks or days.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.            
            :param start_date: Starting date.
            :param weeks: Time in weeks.
            :param days: Time in days.
            :param type_license_id: ID del Types of license.
            :param emission_date: You date in the one that is emitted the license. 
            :param report_date: You date in the one that is report the license.
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
                        
            :raise: osv.except_osv() The year of the start date is outside a valid range!
            
        """
        year = datetime.strptime(start_date,"%Y-%m-%d").year
        if year < 1900:
           raise osv.except_osv(_('Error'),_("The year of the start date is outside a valid range!"))
        if emission_date != start_date:              
              emission_date = start_date
        if report_date != start_date:              
              report_date = start_date
        if type_license_id == 'pr' or type_license_id == 'po':            
            end_date = datetime.strptime(start_date,"%Y-%m-%d") + timedelta(days=weeks*7-1)
            end_date=time.strftime("%Y-%m-%d",(end_date.year,end_date.month,end_date.day,0,0,0,0,0,0))        
            return {'value':{'end_date':end_date,'emission_date':emission_date,'report_date':report_date}}
        else:
            end_date = datetime.strptime(start_date,"%Y-%m-%d") + timedelta(days=days-1)
            end_date=time.strftime("%Y-%m-%d",(end_date.year,end_date.month,end_date.day,0,0,0,0,0,0))        
            return {'value':{'end_date':end_date,'emission_date':emission_date,'report_date':report_date}}
    
    def onchange_value_week_day(self, cr, uid, ids, type, week, days,employee,start_date,context=None):
        """
             Update the value of the fields he dates end and date of emission and type of license 
             every time that he changes the value of the field type of license.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.            
            :param start_date: Starting date.
            :param week: Time in weeks.
            :param days: Time in days.
            :param type: Type of license.            
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
        result = {}
        name = {}
        if type:
             type_obj = self.pool.get('df.hr.classifier.subsidy.type.license')
             name['name'] = type_obj.browse(cr, uid,type,context=context).name
             start_date = datetime.strptime(start_date,"%Y-%m-%d").date()
             end_date = None
             if type_obj.browse(cr, uid,type,context=context).code =='pr' or type_obj.browse(cr, uid,type,context=context).code=='po':
                end_date =  start_date + timedelta(days=week*7-1)
             else:
                end_date =  start_date + timedelta(days=days-1)
             obj_emp = self.pool.get('hr.employee')
             if name['name']=='Prenatal':
                   week = 6
                   days = 0
                   female = True
                   if employee:
                       gender = obj_emp.read(cr,uid,employee,['gender'])
                       female = (gender['gender'] == 'female')
                       if gender['gender'] != 'female':
                          employee = obj_emp.search(cr,uid,[('gender','=','female')],context=context)
                   else:
                       employee = obj_emp.search(cr,uid,[('gender','=','female')],context=context)  
                   if not female:
                       result = {'value':{'end_date':str(end_date),'type_license_id':type_obj.browse(cr, uid,type,context=context).code,'weeks':week,'days':days,'emp_ids': str(employee) if employee else '[]','employee_id':False}}    
             elif name['name']=='Postnatal':
                 week = 6
                 days = 0 
                 employee = obj_emp.search(cr,uid,[],context=context) 
             elif name['name']=='Resolution of maternity':
                 week = 0
                 days = 1
                 employee = obj_emp.search(cr,uid,[],context=context)
             if not result:
                 result = {'value':{'type_license_id':type_obj.browse(cr, uid,type,context=context).code,'weeks':week,'days':days,'emp_ids': str(employee) if employee else '[]'}}    
        return result
    
    def _function_end_date(self, cr, uid, ids, name=None, args=None, context=None):
        """
         Return the date end.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later. 
         :param ids: ids that referenced in the view.
         :param name: Names of fields.
         :param args: User defined arguments                                 
         :param context: additional data from the view.
            
         :return: dictionary with 
             * keys: ID of model object
             * values: End date       
         """
        res = {}
        for lic in self.browse(cr, uid, ids, context=context):
            start_date = datetime.strptime(lic.start_date,"%Y-%m-%d")
            if lic.type_license_id =='pr' or lic.type_license_id=='po':
                end_date =  start_date + timedelta(days=lic.weeks*7-1)
                res[lic.id] = end_date
            else:
                end_date =  start_date + timedelta(days=lic.days-1)
                res[lic.id] = end_date
        return res
    
    _columns = {
        'type_license': fields.many2one('df.hr.classifier.subsidy.type.license',"Type of license",required = True),
        'type_license_id': fields.related('type_license','code', type='char'),
        'employee_id': fields.many2one('hr.employee', "Employee", required=True, ondelete="cascade"),
        'start_date':fields.date('License start date', required=True),
        'end_date':fields.function(_function_end_date, string='End date of the license', type="date", 
                                               store={
                                                       'df.hr.subsidy.maternity.license': (lambda self, cr, uid, ids, c=None: ids, ['start_date','weeks','days','type_license'], 10),
                                                      }),       
        'weeks': fields.integer('Weeks', required=True),
        'days': fields.integer('Days',required=True),        
        'amount': fields.float('Amount', help='This field is filled by the payroll module'), 
        'emission_date':fields.date('Emission date',help='Date the license is registered in the medical center'),
        'report_date':fields.date('Report date',help='Date on which the license was reported in the company'),
        'paid':fields.boolean('Paid', help='This field is filled by the payroll module'),
        'emp_ids': fields.dummy(string='Ids', type='char'),
        }
    
    _constraints = [(_validate_weeks_days_license,'Error: The value can not be negative.',[]),
                    (_validate_new_license,'Error: The record could not be added because the employee already has a license in this date range.',[]),
                    (_validate_weeks_license_prenatal,'Error: A prenatal license must be in the range of 1 to 8 weeks',[]),
                    (_validate_weeks_license_postnatal,'Error: A postnatal license extends for 6 weeks.',[]),                  
                    (_validate_employee_certificate, 'The record could not be added because the employee has a medical certificate in this date range.', []),
                    (_validate_days_maternity_resolution,'Error: A maternity resolution type license extends for 1 year',[]),
                    #(_validate_days_without_pay,'Error: A without pay license must be in the range of 7 days to 3 months',[]),
                    (_validate_dates_start,'Start date is not valid',[]),
                    (_validate_dates_emission,'Emission date is not valid',[]),
#                    (_validate_dates_report,'Report date is not valid',[]),
                    (_validate_new_record,'The record could not be created because the employee is not on hired status',[]), 
                   ]
    
    def _get_default_emps(self, cr, uid, context=None):
        """
         Return the list of employees in format string.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param context: additional data from the view.
            
         :return: List of employees in format string      
         """
        employee = self.pool.get('hr.employee').search(cr,uid,[],context=context)
        return str(employee) if employee else '[]'
    

    _defaults ={'start_date' : lambda *a : time.strftime("%Y-%m-%d"),
                'end_date' : lambda *a : time.strftime("%Y-%m-%d"),
                'emission_date' : lambda *a : time.strftime("%Y-%m-%d"),
                'report_date' : lambda *a : time.strftime("%Y-%m-%d"),   
                'emp_ids' : _get_default_emps,                
                }
    
df_hr_subsidy_maternity_license()

class df_hr_subsidy_medical_certificate(osv.osv):
    """
        Desoft's solution to manage the medical certificate.
    """
    _name = "df.hr.subsidy.medical.certificate"
    _description = "Medical Certificate"         
   
    def write(self, cr, uid, ids,values, context=None):
        id = super(df_hr_subsidy_medical_certificate, self).write(cr, uid, ids,values, context=context) 
        reads = self.read(cr, uid, ids, ['paid'], context=context)
        for record in reads:
           paid = record['paid']
           if paid:
                raise osv.except_osv(_('Error'),_("You can not modify this medical certificate because it is already paid!"))
        return id   
    
    def create(self, cr, uid, values, context=None):
        id = super(df_hr_subsidy_medical_certificate, self).create(cr, uid, values, context=context)    
        status_changed = self.pool.get('hr.employee').read(cr, uid,values['employee_id'],['status_changed'])['status_changed']
        self.pool.get('hr.employee').write(cr, uid,[values['employee_id']],{'status_changed': not status_changed}, context=context)
        return id
    
    def unlink(self, cr, uid, ids,context=None):
        reads = self.read(cr, uid, ids, ['employee_id'], context=context)
        for read in reads:
            job_id = self.pool.get('hr.employee').browse(cr, uid,read['employee_id'][0]).job_id.id
            cont_ids = self.pool.get('hr.contract').search(cr, uid,[('occupied_tmp_vacancy','=',True),('job_id','=',job_id),('state','in',('draft','confirm','approved'))],context=context)
            if cont_ids:
                raise osv.except_osv(_('Error'),_("You can not delete this medical certificate because there are employees who are occupying the temporal job created due to this certificate. In order to carry out this operation successfully you have to cancel o reject those contracts."))
        super(df_hr_subsidy_medical_certificate, self).unlink(cr, uid, ids,context=context)    
        for read in reads:
            status_changed = self.pool.get('hr.employee').read(cr, uid,read['employee_id'][0],['status_changed'])['status_changed']
            self.pool.get('hr.employee').write(cr, uid,[read['employee_id'][0]],{'status_changed': not status_changed}, context=context)
        return True

    def _function_get_end_date(self, cr, uid, ids, name=None, args=None, context=None):
        """
         Return the date end.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later. 
         :param ids: ids that referenced in the view.
         :param name: Names of fields.
         :param args: User defined arguments                                 
         :param context: additional data from the view.
            
         :return: dictionary with 
             * keys: ID of model object
             * values: End date       
         """
        res = {}
        for cert in self.browse(cr, uid, ids, context=context):
            start_date = datetime.strptime(cert.start_date_certificate,"%Y-%m-%d")
            end_date =  start_date + timedelta(days=cert.certificate_days-1)
            res[cert.id] = end_date
        return res
    
    def _get_pay_from(self, cr, uid, ids, name, arg, context=None):
        """
         Return the date from which you start to pay the medical certificate.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later. 
         :param ids: ids that referenced in the view.
         :param name: Names of fields.
         :param arg: User defined arguments                                 
         :param context: additional data from the view.
            
         :return: dictionary with 
             * keys: ID of model object
             * values: Date from which you start to pay the medical certificate.      
         """
        res = {}                     
        for cert in self.browse(cr, uid, ids, context):
            res[cert.id] = self._function_pay_from(cr,uid,cert.employee_id.id,cert.certificate_days,cert.disease, cert.start_date_certificate, cert.common, cert.hospitalized,cert.continued)
        return res
    
    def _get_days_pay(self, cr, uid, ids, name, arg, context=None):
       """
         Return the total of days to pay.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later. 
         :param ids: ids that referenced in the view.
         :param name: Names of fields.
         :param arg: User defined arguments                                 
         :param context: additional data from the view.
            
         :return: dictionary with 
             * keys: ID of model object
             * values: Total of days to pay.      
       """
       res = {}
       for cert in self.browse(cr, uid, ids, context):
           end_date = datetime.strptime(cert.start_date_certificate,"%Y-%m-%d") + timedelta(days=cert.certificate_days-1)
           working_schedule_id = self.pool.get('hr.employee').browse(cr,uid,cert.employee_id.id).working_schedule_id.id
           days_pay = 0
           pay_from_tmp = datetime.strptime(self._function_pay_from(cr,uid,cert.employee_id.id,cert.certificate_days,cert.disease, cert.start_date_certificate, cert.common, cert.hospitalized,cert.continued),"%Y-%m-%d") 
           while pay_from_tmp <= end_date:
               shift_ids =  df_hr_job_schedule.get_shift_date(self,cr,uid,working_schedule_id,str(pay_from_tmp.date()))                                                   
               if shift_ids:
                   shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_ids[0])
                   if shift.worked_time != 0:
                       days_pay += 1
               pay_from_tmp  = pay_from_tmp + timedelta(days = 1)
           res[cert.id] = days_pay
       return res
    
    def _get_percent_pay(self, cr, uid, ids, name, arg, context=None):
        """
         Return the percent he will pay to the health certificate.
         
         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current users ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later. 
         :param ids: ids that referenced in the view.
         :param name: Names of fields.
         :param arg: User defined arguments                                 
         :param context: additional data from the view.
            
         :return: dictionary with 
             * keys: ID of model object
             * values: Percent he will pay to the health certificate.      
       """
        res = {}         
        for cert in self.browse(cr, uid, ids, context): 
            if cert.common:
                if cert.hospitalized:
                    res[cert.id] = 50.00
                elif not cert.hospitalized:
                    res[cert.id] = 60.00
            else:
                if cert.hospitalized:
                    res[cert.id] = 70.00
                elif not cert.hospitalized:
                    res[cert.id] = 80.00  
        return res    
    
    _columns = {               
        'employee_id':fields.many2one('hr.employee','Employee',required = True, ondelete="cascade"),        
        'start_date_certificate': fields.date('Start date of the certificate',  required = True),
        'certificate_days': fields.integer('Number of days', required = True),
        'end_date_certificate': fields.function(_function_get_end_date,string='End date of the certificate', type="date", 
                                                store={
                                                       'df.hr.subsidy.medical.certificate': (lambda self, cr, uid, ids, c=None: ids, ['start_date_certificate', 'certificate_days'], 10),
                                                      }),
        'hospitalized':fields.boolean('Hospitalized',),
        'start_date_hospitalized': fields.date('Start date hospitalized',  required = False),
        'end_date_hospitalized': fields.date('End date hospitalized',  required = False),
        'continued':fields.boolean('Continued', required=False, help='The start date of the certificate for this employee should be a day after the end date of a previous certificate.'),        
        'diagnostic_id':fields.many2one('df.hr.classifier.subsidy.diagnostic', 'Diagnostic', required=False),
        'medical_center':fields.char('Medical center', size=80,),
        'doctor':fields.char('Doctor', size=30,),        
        'record_date': fields.date('Record date',required = True, help='Date on which the certificate was reported in the company'),        
        'days_pay': fields.function(_get_days_pay, method=True, type='integer', string='Days to pay',   
                                              store={
                                                     'df.hr.subsidy.medical.certificate': (lambda self, cr, uid, ids, c=None: ids, ['start_date_hospitalized','certificate_days','continued'], 10),
                                                    }),       
        'percent_pay': fields.function(_get_percent_pay, method=True, type='float', string='Percent to pay',
                                               store={
                                                     'df.hr.subsidy.medical.certificate': (lambda self, cr, uid, ids, c=None: ids, ['hospitalized','common'], 10),
                                                    }),                       
        'pay_from': fields.function(_get_pay_from, method=True, type='date', string='Pay from', store={
                                                     'df.hr.subsidy.medical.certificate': (lambda self, cr, uid, ids, c=None: ids, ['start_date_certificate','disease','common','hospitalized','continued'], 10),
                                                    },
                                                    help='Date from which you start to pay the medical certificate'),
        'paid':fields.boolean('Paid', help='This field is filled by the payroll module'),         
        'issued': fields.date('Emission date', help='Date the certificate is registered in the medical center.'),
        'disease':fields.boolean('Disease',),
        'accident':fields.boolean('Accident',),  
        'work_accident':fields.boolean('Work',),
        'professional':fields.boolean('Professional',),
        'common':fields.boolean('Common',),
        'amount': fields.float('Amount', digits=(3,2), help='This field is filled by the payroll module'), 
        } 
    
    def _check_amount(self, cr, uid, ids, context=None):   
        """
            Verify that the amount not be negative.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        reads = self.read(cr, uid, ids,['amount'], None)
        for record in reads:
            if record['amount'] < 0.00:
                return False        
        return True    
   
    def _check_certificate_days(self, cr, uid,ids, context=None):   
        """
            Verify that the certificate days not be negative.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        reads = self.read(cr, uid, ids,['certificate_days'], None)
        for record in reads:
            if record['certificate_days'] <= 0:
                return False        
        return True   
    
    def _check_new_certificate(self, cr, uid, ids, context=None):   
        """
            Verify that an employee not have more of a health certificate in the same status of date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        for cert_med in self.browse(cr,uid,ids,context):
            start_date = datetime.strptime(cert_med.start_date_certificate,"%Y-%m-%d")
            end_date = start_date + timedelta(days=cert_med.certificate_days-1)
            list_ids = self.search(cr,uid,[('id','!=',cert_med.id),('employee_id','=',cert_med.employee_id.id)],context=context)
            for cert in self.browse(cr,uid,list_ids,context):
                start = datetime.strptime(cert.start_date_certificate,"%Y-%m-%d") 
                end = start + timedelta(days=cert.certificate_days-1)
                if start_date >= start and  start_date <= end: 
                    return False
                if end_date >= start and  end_date <= end:
                    return False
                if start >= start_date and start <= end_date:
                    return False
                if end >= start_date and end <= end_date:
                    return False
        return True 
    
    def _check_dates_start(self, cr, uid, ids, context=None): 
        """
            You verify that the starting date of the certificate find between seven days
            before to the present-day date and the present-day date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        start_dates = self.read(cr, uid, ids,['start_date_certificate'], None)                
        for start_date in start_dates:
            range =  datetime.now()-timedelta(days = datetime.now().date().day + 1)
            if datetime.strptime(start_date['start_date_certificate'],"%Y-%m-%d") > datetime.now() or datetime.strptime(start_date['start_date_certificate'],"%Y-%m-%d") < range:
                return False            
        return True
    
    def _check_dates_hospitalized(self, cr, uid, ids, context=None): 
        """
            Verify that the dates of hospitalization find themselves executed of the health certificate.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        dates = self.browse(cr,uid,ids,context)                
        for date in dates:
            date_start = datetime.strptime(date.start_date_certificate,"%Y-%m-%d").date()
            date_end = str(date_start + timedelta(days = date.certificate_days - 1))
            if (date.start_date_hospitalized and date.start_date_hospitalized < date.start_date_certificate) or (date.start_date_hospitalized and date.start_date_hospitalized > date_end):
                return False
            if (date.end_date_hospitalized and date.end_date_hospitalized < date.start_date_certificate) or (date.end_date_hospitalized and date.end_date_hospitalized > date_end):
                return False            
        return True  
    
    def _check_dates_emission(self, cr, uid, ids, context=None): 
        """
            Verify that the issuing date find between the starting date 
            of the certificate and the present-day date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        start_dates = self.read(cr, uid, ids,['start_date_certificate'], None)
        emission_dates = self.read(cr, uid, ids,['issued'], None)             
        for start_date in start_dates:
            for emission_date in emission_dates:
                if datetime.strptime(emission_date['issued'],"%Y-%m-%d") > datetime.now() or datetime.strptime(emission_date['issued'],"%Y-%m-%d") < datetime.strptime(start_date['start_date_certificate'],"%Y-%m-%d"):
                    return False 
        return True 
    
    def _check_dates_record(self, cr, uid, ids, context=None): 
        """
            Verify that the record date find between the starting date 
            of the certificate and the present-day date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        start_dates = self.read(cr, uid, ids,['start_date_certificate'], None)        
        record_dates = self.read(cr, uid, ids,['record_date'], None)        
        for start_date in start_dates:      
            for record_date in record_dates:
                if datetime.strptime(record_date['record_date'],"%Y-%m-%d") > datetime.now() or datetime.strptime(record_date['record_date'],"%Y-%m-%d") < datetime.strptime(start_date['start_date_certificate'],"%Y-%m-%d"):
                    return False 
        return True 
    
    def _check_employee_license(self, cr, uid, ids, context=None):       
       """
            Verify that the employee not have a license of maternity and a 
            health certificate in the same status of date.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       lic = self.pool.get('df.hr.subsidy.maternity.license')
       for cert in self.browse(cr, uid, ids, context):
           start_date = datetime.strptime(cert.start_date_certificate,"%Y-%m-%d")
           end_date = start_date + timedelta(days=cert.certificate_days-1)
           list_ids = lic.search(cr,uid,[('employee_id','=',cert.employee_id.id)],context=context)
           for lic in lic.browse(cr, uid, list_ids, context):
               start = datetime.strptime(lic.start_date,"%Y-%m-%d")
               if lic.type_license_id == 'pr' or lic.type_license_id == 'po':
                   end = start + timedelta(days=lic.weeks*7-1)
               else:
                   end = start + timedelta(days=lic.days-1) 
               
               if start_date >= start and  start_date <= end: 
                    return False
               if end_date >= start and  end_date <= end:
                    return False
               if start >= start_date and start <= end_date:
                    return False
               if end >= start_date and end <= end_date:
                    return False
       return True 
   
    def _check_continued(self, cr, uid, ids, context=None):
       """
            Verify that what for a certificate is continued he should exist for the implicated employee, 
            a certificate whose date end be a day previous to the starting date of the certificate in point.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """    
       for cert_med in self.browse(cr,uid,ids,context):
            start_date = datetime.strptime(cert_med.start_date_certificate,"%Y-%m-%d")
            reads = self.read(cr, uid, ids,['continued'], None)
            for record in reads:
                if record['continued']:           
                    list_ids = self.search(cr,uid,[('id','!=',ids[0]),('employee_id','=',cert_med.employee_id.id)],context=context)
                    if len(list_ids)==0:
                        return False
                    else:
                        for cert in self.browse(cr,uid,list_ids,context):
                            start = datetime.strptime(cert.start_date_certificate,"%Y-%m-%d") 
                            end = start + timedelta(days=cert.certificate_days)
                            if start_date != end: 
                                return False 
                            else: return True
                else: return True
            return True  
                    
    _constraints = [(_check_dates_hospitalized, ' The start date hospitalized and the end date hospitalized must be between start date and end date of the certificate', []),
                    (_check_amount, 'Amount field value is incorrect. The value must be greater than 0.', []),                    
                    (_check_certificate_days, 'Number of days field value is incorrect. The value must be greater than 0.', []),                                        
                    (_check_new_certificate, 'The record could not be added because the employee already has a certificate in this date range.', []),
                    (_check_employee_license, 'The record could not be added because the employee has a maternity license in this date range.', []),
                    (_check_continued, 'The record could not be added because a medical certificate with these characteristics is not continued', []),
                    (_check_dates_start, 'Start date is not valid', []),
                    (_check_dates_emission, 'Emission date is not valid', []),
                    (_check_dates_record, 'Record date is not valid', []),
                   ]
    
    def _function_pay_from(self,cr,uid,employee_id,certificate_days,disease,start_date_certificate,common, hospitalized,continued):
        """
            Calculating the date from which you start to pay the medical certificate, 
            taking into account the work schedule of the employee.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common.
            :param hospitalized: If it is hospitalized.
            :param continued: If it is continued. 
                        
            :return: date from which you start to pay the medical certificate in format string.
            
            :raise: osv.except_osv() The year of the start date is outside a valid range!           
        """    
        pay_from = datetime.strptime(start_date_certificate,"%Y-%m-%d").date()
        date_start = datetime.strptime(start_date_certificate,"%Y-%m-%d").date()
        date_end  = date_start + timedelta(days = certificate_days)
        year = datetime.strptime(start_date_certificate,"%Y-%m-%d").year
        if year < 1900:
           raise osv.except_osv(('Error'), ("The year of the start date is outside a valid range!"))  
        if employee_id and disease and common and not hospitalized and not continued:
             working_schedule_id = self.pool.get('hr.employee').browse(cr,uid,employee_id).working_schedule_id.id
             cont = 0
             while date_start <= date_end and cont < 3:
                 shift_ids =  df_hr_job_schedule.get_shift_date(self,cr,uid,working_schedule_id,str(date_start))                                                   
                 if shift_ids:
                    shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_ids[0])    
                    if shift.worked_time != 0:
                        cont += 1
                 date_start  = date_start + timedelta(days = 1)
             shift_ids =  df_hr_job_schedule.get_shift_date(self,cr,uid,working_schedule_id,str(date_start))                                                   
             if shift_ids:
                 shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_ids[0])    
                 flag = False
                 while shift.worked_time == 0 and date_start <= date_end:
                     flag = True
                     shift_ids =  df_hr_job_schedule.get_shift_date(self,cr,uid,working_schedule_id,str(date_start))                                                   
                     if shift_ids:
                        shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_ids[0])    
                     date_start  = date_start + timedelta(days = 1)
                 if flag:
                     date_start  = date_start + timedelta(days = -1)    
             pay_from = date_start
        return str(pay_from) 
     
    def on_change_value_disease(self, cr, uid, ids,employee_id,certificate_days, disease,start_date_certificate,common,hospitalized,continued,context=None):
        """
             The value of the fields updates accident and pay_from every time that the value of the field changes disease
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.            
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common.
            :param hospitalized: If it is hospitalized.
            :param continued: If it is continued.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
        pay_from = self._function_pay_from(cr,uid,employee_id,certificate_days,disease, start_date_certificate, common, hospitalized,continued)
        if disease:                        
            return {'value':{'accident':False,'pay_from':pay_from}}
        if not disease:                 
            return {'value':{'accident':True,'pay_from':pay_from}}
      
    def on_change_value_accident(self, cr, uid, ids, accident , context=None):
        """
             The value of the field updates disease every time that the value of the field changes accident
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.            
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param accident: If it is for accident.                    
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
        if accident:
            return {'value':{'disease':False}}
        if not accident:
            return {'value':{'disease':True}}
        
    def on_change_value_common(self, cr, uid, ids,employee_id,certificate_days,common,hospitalized,percent_pay,disease,start_date_certificate,continued,context=None):
        """
             The value of the fields updates professional, work_accident, percent_pay, pay_from 
             every time that the value of the field changes common.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.            
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common.
            :param hospitalized: If it is hospitalized.
            :param continued: If it is continued.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
        pay_from = self._function_pay_from(cr,uid,employee_id,certificate_days,disease, start_date_certificate, common, hospitalized,continued)
        if common:
            if hospitalized:
                percent_pay = 50.00
            else: percent_pay = 60.00
            return {'value':{'professional':False,'work_accident':False,'percent_pay':percent_pay,'pay_from':pay_from}}
        if not common:
            if hospitalized:
                percent_pay = 70.00
            else: percent_pay = 80.00
            return {'value':{'professional':True,'work_accident':True,'percent_pay':percent_pay,'pay_from':pay_from}}
      
    def on_change_value_professional(self, cr, uid, ids, professional,hospitalized,percent_pay, context=None):
        """
             The value of the fields updates common and percent_pay
             every time that the value of the field changes professional.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param professional: If it is professional.
            :param hospitalized: If it is hospitalized.
            :param percent_pay: Percent to which the health certificate will be paid.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
        if professional:
            if hospitalized:
                percent_pay = 70.00
            else: percent_pay = 80.00
            return {'value':{'common':False,'percent_pay':percent_pay}}
        if not professional:
            return {'value':{'common':True}}
    
    def on_change_value_work_accident(self, cr, uid, ids, work_accident,hospitalized,percent_pay, context=None):
        """
             The value of the fields updates common and percent_pay
             every time that the value of the field changes work_accident.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param work_accident: If it is work_accident.
            :param hospitalized: If it is hospitalized.
            :param percent_pay: Percent to which the health certificate will be paid.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
        if work_accident:
            if hospitalized:
                percent_pay = 70.00
            else: percent_pay = 80.00
            return {'value':{'common':False,'percent_pay':percent_pay}}
        if not work_accident:
            return {'value':{'common':True}}    
        
    def on_change_dates(self,cr,uid,ids,employee_id,certificate_days, start_date_certificate,issued,record_date,disease,common,hospitalized,continued,context=None):
          """
             The value of the fields updates issued, record_date, pay_from and end_date_certificate
             every time that the value of the field changes start_date_certificate.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common.
            :param issued: Emission date.
            :param record_date: Record date.
            :param hospitalized: If it is hospitalized.
            :param continued: If it is continued.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
        """
          if issued != start_date_certificate:              
              issued = start_date_certificate
          if record_date != start_date_certificate:              
              record_date = start_date_certificate
          pay_from = self._function_pay_from(cr,uid,employee_id,certificate_days,disease, start_date_certificate, common, hospitalized,continued)
          start_date = datetime.strptime(start_date_certificate,"%Y-%m-%d")
          end_date = start_date
          if int(certificate_days) > 0:
              end_date =  start_date + timedelta(days=int(certificate_days)-1)
          return {'value':{'issued':issued,'record_date':record_date,'pay_from':pay_from,'end_date_certificate':str(end_date.date())}}     
    
    def on_change_days_pay(self,cr,uid,ids,employee_id,certificate_days,start_date_certificate,common,hospitalized,disease,continued,context=None):
          """
             The value of the fields updates days_pay, end_date_certificate and pay_from
             every time that the value of the fields changes employee_id, certificate_days, days_pay or pay_from.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common. 
            :param hospitalized: If it is hospitalized.
            :param continued: If it is continued.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
          """
          if employee_id and start_date_certificate and certificate_days:
              date_start = datetime.strptime(start_date_certificate,"%Y-%m-%d").date()
              pay_from = pay_from_tmp = self._function_pay_from(cr,uid,employee_id,certificate_days,disease, start_date_certificate, common, hospitalized,continued)
              pay_from = pay_from_tmp = datetime.strptime(pay_from,"%Y-%m-%d").date()
              date_end = None
              if int(certificate_days) > 0:
                  date_end  = date_start + timedelta(days = certificate_days - 1)
              working_schedule_id = self.pool.get('hr.employee').browse(cr,uid,employee_id).working_schedule_id.id
              days_pay = 0
              while pay_from_tmp <= date_end:
                 shift_ids =  df_hr_job_schedule.get_shift_date(self,cr,uid,working_schedule_id,str(pay_from_tmp))                                                   
                 if shift_ids:
                    shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_ids[0])    
                    if shift.worked_time != 0:
                        days_pay += 1
                 pay_from_tmp  = pay_from_tmp + timedelta(days = 1)
              if days_pay == 0:
                  pay_from = date_end
              return {'value':{'days_pay':days_pay,'end_date_certificate':str(date_end),'pay_from': str(pay_from)}}
          return {'value':{}}
      
    def on_change_percent_pay(self,cr,uid,ids,employee_id,certificate_days,common,hospitalized,percent_pay,disease, start_date_certificate,continued,context=None):
         """
             The value of the fields updates percent_pay and pay_from
             every time that the value of the field changes hospitalized.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common. 
            :param hospitalized: If it is hospitalized.
            :param percent_pay: Percent to which the health certificate will be paid.
            :param continued: If it is continued.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
          """
         pay_from = self._function_pay_from(cr,uid,employee_id,certificate_days,disease, start_date_certificate, common, hospitalized,continued)
         if hospitalized:
              if common:
                  percent_pay = 50.00                                      
              else: percent_pay = 70.00              
         elif not hospitalized:
               if common:
                  percent_pay = 60.00                  
               else: percent_pay = 80.00               
         return {'value':{'percent_pay':percent_pay,'pay_from':pay_from}}
     
    def on_change_pay_from(self,cr,uid,ids,employee_id,certificate_days,common,hospitalized,disease, start_date_certificate,continued,context=None):
          """
             The value of the field updates pay_from
             every time that the value of the field changes continued.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the model employee. 
            :param certificate_days: Quantity of days that the health certificate extends throughout.
            :param disease: If it is for disease.
            :param start_date_certificate: Starting date of the certificate.
            :param common: If it is common. 
            :param hospitalized: If it is hospitalized.
            :param continued: If it is continued.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
          """
          pay_from = self._function_pay_from(cr,uid,employee_id,certificate_days,disease, start_date_certificate, common, hospitalized,continued)
          return {'value':{'pay_from':pay_from}}
       
    
    _defaults ={'start_date_certificate' : lambda *a : time.strftime("%Y-%m-%d"),                
                'issued' : lambda *a : time.strftime("%Y-%m-%d"),
                'record_date' : lambda *a : time.strftime("%Y-%m-%d"),
                'disease':True,
                'common':True,
                }
    
df_hr_subsidy_medical_certificate()

if ('license', 'Maternity License') not in df_hr_employee.STATUS:
    df_hr_employee.STATUS.append(('license', 'Maternity License'))
if ('med_certificate', 'Medical Certificate') not in df_hr_employee.STATUS:
    df_hr_employee.STATUS.append(('med_certificate', 'Medical Certificate'))
    
class hr_employee(osv.osv):
    """
        Class Employee of Desofts that he inherits for extension of the class Employee of OpenERP 
        and that implements methods correlated to the administration of the subsidys of the employee.
    """
    _inherit = 'hr.employee'     
   
    def _get_certificates_employees(self, cr, uid, ids, context=None):
        """
            Return the list of employees with medical certificates.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view. 
            :param context: additional data from the view.
            
            :return: List of employees with medical certificates.
        
        """
        emp_ids = []
        for record in self.pool.get('df.hr.subsidy.medical.certificate').read(cr, uid,ids,['employee_id']):
            emp_ids.append(record['employee_id'][0])
        return emp_ids
    
    def _get_license_employees(self, cr, uid, ids, context=None):
        """
            Return the list of employees with licenses.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view. 
            :param context: additional data from the view.
            
            :return: List of employees with licenses.
        
        """
        emp_ids = []
        for record in self.pool.get('df.hr.subsidy.maternity.license').read(cr, uid,ids,['employee_id']):
            emp_ids.append(record['employee_id'][0])
        return emp_ids
    
    def _get_status(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Sets particular method for the selected state.
        @param field_name: Name of the field
        @param arg: User defined argument
        @return:  Dictionary of values
        """
        res = super(hr_employee,self)._get_status(cr,uid,ids)
        for id in ids:
           if res[id] != 'not_hired' and res[id] != 'in_hiring': 
               today = datetime.today()
               licences = self.pool.get('df.hr.subsidy.maternity.license').search(cr,uid,[('employee_id','=',id),('end_date','>=',today)]) 
               if licences:
                   res[id] = 'license'
               certificates = self.pool.get('df.hr.subsidy.medical.certificate').search(cr,uid,[('employee_id','=',id),('end_date_certificate','>=',today)]) 
               if certificates:
                   res[id] = 'med_certificate'
        return res 
    
    df_hr_employee.STATUS_STORE['df.hr.subsidy.medical.certificate'] = (_get_certificates_employees , ['start_date_certificate','certificate_days','end_date_certificate'], 10)
    df_hr_employee.STATUS_STORE['df.hr.subsidy.maternity.license'] = (_get_license_employees , ['start_date','weeks','days','start_date'], 10)
        
    _columns = {
                'status': fields.function(_get_status, string='Status', type='selection', selection=df_hr_employee.STATUS, store=df_hr_employee.STATUS_STORE) 
    } 
    
hr_employee()

STATES = [
   ('vacancy', 'Vacancy'),
   ('occupied', 'Occupied'),
]
 
class hr_job(osv.osv):
    """
        Class Job Description of Desofts that he inherits for extension of the class Job Description of OpenERP 
        and that implements methods correlated to the administration of the subsidys of the employee.
    """
    _inherit = "hr.job"
    
    def _get_no_tmp_vacancy(self, cr, uid, ids, name=None, args=None, context=None):
        """
            Give back the number of new job openings for employees that 
            they have gotten out of license or certificate.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view. 
            :param name: Name of the field
            :param args: User defined argument
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Id of the model
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
        
        """
        result = {}
        for job in self.browse(cr, uid, ids, context=context):
            result[job.id] = {'no_tmp_vacancy':0, 'tmp_employee_ids':[]}
            emp_ids = self.pool.get('hr.employee').search(cr,uid,[('job_id','=',job.id),('status','in',('license','med_certificate'))],context = context)
            cont_ids = self.pool.get('hr.contract').search(cr,uid,[('job_id','=',job.id),('state','=','approved'),('occupied_tmp_vacancy','=',True)],context = context)
            result[job.id]['no_tmp_vacancy'] = int(len(emp_ids) - len(cont_ids))  if (len(emp_ids) - len(cont_ids) > 0) else 0
            tmp_emp_ids= []
            for cont in self.pool.get('hr.contract').browse(cr,uid,cont_ids,context = context):        
                if cont.employee_id.id not in tmp_emp_ids:
                    tmp_emp_ids.append(cont.employee_id.id)
            result[job.id]['tmp_employee_ids'] = tmp_emp_ids             
        return result  
    
    def _get_job_data(self, cr, uid, ids, name=None, args=None, context=None):
        """
            It allows charging data with the plaza.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view. 
            :param name: Name of the field
            :param args: User defined argument
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Id of the model
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
        
        """
        res = {}
        contract_obj = self.pool.get('hr.contract')
        for job in self.browse(cr, uid, ids, context=context):
            res[job.id] = {'state':None, 'no_occupied_job':0,'no_vacancy_job':0, 'employee_ids':[]}
            #Searching for permanent contracts
            cont_permanent_ids = contract_obj.search(cr, uid, [('job_id', '=', job.id), ('state', '=', 'approved'), ('occupied_tmp_vacancy', '=',False)])   
            emp_permanent_ids = []
            if cont_permanent_ids:
                for record in contract_obj.read(cr, uid, cont_permanent_ids, ['employee_id']):
                    emp_permanent_ids.append(record['employee_id'][0])
            res[job.id]['employee_ids'] = emp_permanent_ids
            res[job.id]['no_occupied_job'] = len(emp_permanent_ids)
            if job.position_id.is_training:
                res[job.id]['no_vacancy_job'] = 0                
                res[job.id]['state'] = 'vacancy'
            else:
                res[job.id]['no_vacancy_job'] = int(job.no_approved_job - len(emp_permanent_ids)) if (job.no_approved_job - len(emp_permanent_ids)) >= 0 else 0 
                res[job.id]['state'] = 'occupied' if len(emp_permanent_ids) >= job.no_approved_job else 'vacancy'
        return res
    
    def _get_contract_changes(self, cr, uid, ids, context=None):
        """
            Return the ids of the jobs where I change the contract of job.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.             
            :param context: additional data from the view.
            
            :return: List of the ids of the jobs where I change the contract of job
        
        """
        job_ids = []
        for record in self.read(cr, uid, ids, ['job_id']):
            if record['job_id']:
                job_ids.append(record['job_id'][0])
        return job_ids
     
    _columns = {
        'employee_ids':fields.function(_get_job_data, string='Employees', type='one2many', relation="hr.employee", multi="_data"),
        'state': fields.function(_get_job_data, string='State', type='selection', selection=STATES,
                                  store={
                                           'hr.contract': (_get_contract_changes, ['employee_id', 'job_id', 'state', 'type'], 10),
                                           'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job', 'state_changed'], 10),
                                         }, multi="_data"),
        'no_occupied_job': fields.function(_get_job_data, type='integer', string='Occupied', help='Number of occupied position in the company',
                                            store={
                                                   'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                                   'hr.contract': (_get_contract_changes, ['employee_id', 'job_id', 'state', 'type'], 10),
                                                   }, multi='_data'),
        'no_vacancy_job': fields.function(_get_job_data, type='integer', string="Vacancy", help='Number of vacancy position in the company',
                                            store={
                                                   'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                                   'hr.contract': (_get_contract_changes, ['employee_id', 'job_id', 'state', 'type'], 10),
                                                  }, multi='_data'),        
                
        'no_tmp_vacancy': fields.function(_get_no_tmp_vacancy, type='integer', string="Temporal Vacancy",multi="_get_data",help="Available jobs due to there are employees on medical certificate o license status."),
        'tmp_employee_ids':fields.function(_get_no_tmp_vacancy, string='Temporal Employees', type='one2many', relation="hr.employee", multi="_get_data"),
    }
    
    _defaults = {
        'no_tmp_vacancy': 0,
    } 
    
hr_job()

class hr_contract(osv.osv):
    """
        Class Contract of Desofts that he inherits for extension of the class Contract of OpenERP 
        and that implements methods correlated to the administration of the subsidys of the employee.
    """
    _inherit = 'hr.contract'
    
    def _get_employee_vacancy_ids(self, cr, uid, ids, field_name=None, args=None, context=None):
        """
            Return the id of the employees that are with some type of subsidy.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view. 
            :param field_name: Name of the field
            :param args: User defined argument
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Id of the model
                * values: Id list of the employees with subsidies in format string.
        
        """
        res = {}.fromkeys(ids,'[]')
        emp_ids = []
        cont_ids = self.search(cr,uid,[('occupied_tmp_vacancy','=',True),('state','=','approved')],context = context)
        for obj in self.browse(cr,uid,cont_ids, context=context):
            emp_ids.append(obj.employee_vacancy_id.id)
        employee_ids = self.pool.get('hr.employee').search(cr,uid,[('status','in',('license','med_certificate'))],context = context)
        if employee_ids:
            for emp_id in employee_ids:
                if emp_id in emp_ids:
                     employee_ids.remove(emp_id)
        for obj in self.browse(cr,uid,ids, context=context):  
            res[obj.id] = str(employee_ids)
        return res
      
    _columns = {
        'occupied_tmp_vacancy': fields.boolean('Occupy Temporal Vacancy',help="Available jobs as consecuence of employees on certificate or license status."),
        'employee_vacancy_id': fields.many2one('hr.employee',string="Occupy temporal vacancy of"),
        'emp_ids': fields.function(_get_employee_vacancy_ids, type='char', method=True),
    }
    
     
    def write(self, cr, uid, ids,values, context=None):
        if 'state' in values and values['state'] == 'cancel':
            employee_id = None
            if 'employee_id' in values:
                employee_id  = values['employee_id']
            else:
                employee_id = self.browse(cr,uid,ids[0]).employee_id.id     
            licences = self.pool.get('df.hr.subsidy.maternity.license').search(cr,uid,[('employee_id','=',employee_id)],context = context) 
            if licences:
                self.pool.get('df.hr.subsidy.maternity.license').unlink(cr,uid,licences,context = context) 
            certificates = self.pool.get('df.hr.subsidy.medical.certificate').search(cr,uid,[('employee_id','=',employee_id)],context = context) 
            if certificates: 
                self.pool.get('df.hr.subsidy.medical.certificate').unlink(cr,uid,certificates,context = context) 
        return super(hr_contract,self).write(cr,uid,ids,values,context = context)
    
    def _get_default_emp_ids(self, cr, uid, context=None):
        """
            Return the id of the employees that are with some type of subsidy
            like value for lack of the field emp_ids.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Id of the model
                * values: Id list of the employees with subsidies in format string.
        
        """
        emp_ids = []
        cont_ids = self.search(cr,uid,[('occupied_tmp_vacancy','=',True),('state','=','approved')],context = context)
        for obj in self.browse(cr,uid,cont_ids, context=context):
            emp_ids.append(obj.employee_vacancy_id.id)
        employee_ids = self.pool.get('hr.employee').search(cr,uid,[('status','in',('license','med_certificate'))],context = context)
        if employee_ids:
            for emp_id in employee_ids:
                if emp_id in emp_ids:
                     employee_ids.remove(emp_id)
        return str(employee_ids)
    
    _defaults = {
                  'occupied_tmp_vacancy':False,
                  'emp_ids': _get_default_emp_ids,
                }
    
    def approve_contract(self, cr, uid, ids, context=None):
        """
             Method that redefines the method to approve contracts of the parent class, 
             for the sake of validating that the employee will occupy a new job opening 
             of an employee that is in medical certificate or license of maternity.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param ids: ids that referenced in the view. 
            :param context: additional data from the view.
            
            :return: True or Execution of the method _show_payroll_movement.
            
            :raise: osv.except_osv() Select the employee who approved the contract.
            
            :raise: osv.except_osv() You are not the employee set in the field Approved By. Only this employee can approve this contract.
            
            :raise: osv.except_osv() You can not approve this contract because there are not vacancies for the select job.
        """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user_id = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user_id.context_lang})
        
        contract = self.browse(cr, uid, ids[0], context=context)
        job_state = contract.job_id.state
        
        if not contract.approved_by:
            raise osv.except_osv('Error', _("Select the employee who approved the contract."))
        
        if contract.approved_by.user_id and contract.approved_by.user_id.id != uid:
            raise osv.except_osv('Error', _("You are not the employee set in the field Approved By. Only this employee can approve this contract."))
        
        if job_state == 'occupied' and not contract.occupied_tmp_vacancy:  
           raise osv.except_osv('Error', _("You can not approve this contract because there are not vacancies for the select job."))
        elif contract.generate_movement or contract.state == 'confirm':
           context.update({'contract_id': ids[0]}) 
           if not 'contract_op' in context:
               context.update({'contract_op': 'approve'}) 
           return self._show_payroll_movement(cr, uid, ids, '1', '1', context=context)
        return True
    
    def on_change_employee_vacancy_id(self, cr, uid, ids,employee_vacancy_id, context=None):
        """
             The value of the fields updates date_start and date_end
             every time that the employees that are on leave or certificate change.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_vacancy_id: ID of the model employee.                      
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
          """
        res = {}
        if employee_vacancy_id:
            emp_status = self.pool.get('hr.employee').browse(cr, uid,employee_vacancy_id).status
            today = datetime.today()
            if emp_status == 'license': 
                licences = self.pool.get('df.hr.subsidy.maternity.license').search(cr,uid,[('employee_id','=',employee_vacancy_id),('end_date','>=',today)],context = context) 
                if licences:
                   res['date_start'] = self.pool.get('df.hr.subsidy.maternity.license').browse(cr,uid,licences[0],context = context).start_date 
                   res['date_end'] = self.pool.get('df.hr.subsidy.maternity.license').browse(cr,uid,licences[0],context = context).end_date 
            elif emp_status == 'med_certificate': 
                certificates = self.pool.get('df.hr.subsidy.medical.certificate').search(cr,uid,[('employee_id','=',employee_vacancy_id),('end_date_certificate','>=',today)],context = context) 
                if certificates: 
                    res['date_start'] = self.pool.get('df.hr.subsidy.medical.certificate').browse(cr,uid,certificates[0],context = context).start_date_certificate 
                    res['date_end'] = self.pool.get('df.hr.subsidy.medical.certificate').browse(cr,uid,certificates[0],context = context).end_date_certificate 
        return {'value': res}
    
    def onchange_contract_type(self, cr, uid, ids, type, occupied_tmp_vacancy, context=None):
        """
             The value of the fields updates contract_code, type_id, available_job_ids, emp_ids and job_id
             every time that you change the type of contract.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_vacancy_id: ID of the model employee.                      
            :param context: additional data from the view.
            
            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            
          """
        if not type:
            return {}
        res = {}
        contract_code = self.pool.get('hr.contract.type').read(cr, uid, type, ['code'])['code']
        res['contract_code'] = contract_code
        job_ids = []
        employee_ids = []
        str_domain = ""
        training_jobs_ids = self.pool.get('hr.job').search(cr, uid, [('position_id.is_training', '=', True)],context = context)
        if occupied_tmp_vacancy:
            tmp_ids = []
            cont_ids = self.search(cr,uid,[('occupied_tmp_vacancy','=',True),('state','=','approved')],context = context)
            for obj in self.browse(cr,uid,cont_ids, context=context):
                tmp_ids.append(obj.employee_vacancy_id.id) 
            emp_ids = self.pool.get('hr.employee').search(cr, uid,[('status','in',('license','med_certificate'))])
            for id in emp_ids:
                job_id = self.pool.get('hr.employee').browse(cr, uid,id).job_id.id
                no_tmp_vacancy = self.pool.get('hr.job')._get_no_tmp_vacancy(cr,uid,[job_id])[job_id]['no_tmp_vacancy']
                if job_id not in job_ids and no_tmp_vacancy != 0 and job_id not in training_jobs_ids:
                    job_ids.append(job_id)
                if id not in tmp_ids:
                    employee_ids.append(id) 
            
            if contract_code == '1': #Indeterminado
                res['type_id'] = None  
                type_ids = self.pool.get('hr.contract.type').search(cr, uid,[('code','!=','1')])
                str_domain = "[('id','in'," + str(type_ids)+")]"
            else: #Determinado
                type_ids = self.pool.get('hr.contract.type').search(cr, uid,[('code','=','1')])
                str_domain = "[('id','not in'," + str(type_ids)+")]"
        else:
            if contract_code == '1':
                job_ids =  self.pool.get('hr.job').search(cr,uid,[('id','not in',training_jobs_ids),('state','=','vacancy')],context = context)
                res['available_job_ids'] = str(job_ids)
            elif contract_code != '1':
                job_ids =  self.pool.get('hr.job').search(cr,uid,[('state','=','vacancy')],context = context)
                res['available_job_ids'] = str(job_ids)
            type_ids = self.pool.get('hr.contract.type').search(cr, uid,[])
            str_domain = "[('id','in'," + str(type_ids)+")]"    
        res['available_job_ids'] = str(job_ids)
        res['emp_ids'] = str(employee_ids)
        res['job_id'] = None
        return {'value': res,'domain':{'type_id':str_domain}} 
        
    def _check_occupied_tmp_vacancy(self, cr, uid, ids, context=None): 
        """
            Verify that the contract's type must be temporary to occupied a temporary vacancy.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        for cont in self.browse(cr, uid, ids, context=context):
            if (cont.type_id.code == '1' and cont.occupied_tmp_vacancy): 
                return False
        return True
    
    def _check_contract_for_tmp_vacancy(self, cr, uid, ids, context=None): 
        """
            Verify that the start and end date of the contract must be equal to the start and end date 
            of the certificate or the license of the employee that you are occupying the temporal job.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        for cont in self.browse(cr, uid, ids, context=context):
            if cont.occupied_tmp_vacancy:
                emp_status = cont.employee_vacancy_id.status
                today = datetime.today()
                if cont.date_end:
                    cont_date_end = datetime.strptime(cont.date_end,"%Y-%m-%d").date() 
                    cont_date_start = datetime.strptime(cont.date_start,"%Y-%m-%d").date() 
                    if emp_status == 'license': 
                        licences = self.pool.get('df.hr.subsidy.maternity.license').search(cr,uid,[('employee_id','=',cont.employee_vacancy_id.id),('end_date','>=',today)],context = context) 
                        if licences:
                            licence_end_date = self.pool.get('df.hr.subsidy.maternity.license').browse(cr,uid,licences[0],context = context).end_date 
                            licence_end_date = datetime.strptime(licence_end_date,"%Y-%m-%d").date()
                            licence_start_date = self.pool.get('df.hr.subsidy.maternity.license').browse(cr,uid,licences[0],context = context).start_date 
                            licence_start_date = datetime.strptime(licence_start_date,"%Y-%m-%d").date()
                            if cont_date_end != licence_end_date or cont_date_start != licence_start_date:
                                return False
                    elif emp_status == 'med_certificate': 
                        certificates = self.pool.get('df.hr.subsidy.medical.certificate').search(cr,uid,[('employee_id','=',cont.employee_vacancy_id.id),('end_date_certificate','>=',today)],context = context) 
                        if certificates: 
                            cert_end_date = self.pool.get('df.hr.subsidy.medical.certificate').browse(cr,uid,certificates[0],context = context).end_date_certificate 
                            cert_end_date = datetime.strptime(cert_end_date,"%Y-%m-%d").date()
                            cert_start_date = self.pool.get('df.hr.subsidy.medical.certificate').browse(cr,uid,certificates[0],context = context).start_date_certificate 
                            cert_start_date = datetime.strptime(cert_start_date,"%Y-%m-%d").date()
                            if cont_date_end != cert_end_date or cont_date_start != cert_start_date:
                                return False                        
        return True
    
    def _check_contract_job_vacancy(self, cr, uid, ids, context=None): 
        """
            Verify that that he does create a contract to occupy a temporal job 
            if the position is by resolution.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
        for cont in self.browse(cr, uid, ids, context=context):
            if cont.occupied_tmp_vacancy and cont.job_id.position_id.is_training:
                return False                        
        return True
    
    def _check_contract_new_contract(self, cr, uid, ids, context=None): 
        for cont in self.browse(cr, uid, ids, context=context):
            if (cont.employee_id.status == 'med_certificate' or cont.employee_id.status == 'license') and self.search(cr,uid,[('id','!=',cont.id),('state','=','approved')],context = context):
                return False                        
        return True
    
    
    _constraints = [
                     (_check_occupied_tmp_vacancy, "The contract's type must temporary to occupied a temporary vacancy.", []),
                     (_check_contract_for_tmp_vacancy, "The start and end date of the contract must be equal to the start and end date of the certificate or the license of the employee that you are occupying the temporal job.", []),
                     (_check_contract_job_vacancy, "You can not a create a contract to occupy a temporal job if the position is by resolution.", []),
                   ]

hr_contract()    
    
   
   
    

