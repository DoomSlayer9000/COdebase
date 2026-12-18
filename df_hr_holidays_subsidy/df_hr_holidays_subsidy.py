from osv import fields, osv
from datetime import datetime, timedelta
import time
from tools.translate import _ 


class df_hr_holidays_vacation_request(osv.osv):
    """
        Desoft's solution to manage the request of the vacations of the company employees
        that he inherits for extension of the class request on a vacation
    """
    _inherit = "df.hr.holidays.vacation.request"
    
    def _validate_new_request1(self, cr, uid, ids, context=None):       
       """
            Verify that a health certificate in the same period not exist that he wishes 
            to accomplish his request on a vacation for him.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       for request in self.browse(cr, uid, ids, context):
           #Checking for certificates
           cr.execute("SELECT count(c.id) as c FROM public.df_hr_subsidy_medical_certificate c\
                       WHERE c.employee_id = %s AND ((c.start_date_certificate between %s and %s) OR\
                       (c.end_date_certificate between %s and %s) OR (c.start_date_certificate < %s \
                       AND c.end_date_certificate > %s))",(str(request.employee_id.id),request.date_start,request.date_end,\
                                                           request.date_start,request.date_end,request.date_start,request.date_end))
           result = cr.fetchone() 
           if result and result[0]:
               return False
       return True 
    
    def _validate_new_request2(self, cr, uid, ids, context=None):       
       """
            Verify that a license of maternity in the same period that he desires 
            to accomplish it the request on a vacation not exist.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       for request in self.browse(cr, uid, ids, context):
           #Checking for licenses
           cr.execute("SELECT count(m.id) as c FROM public.df_hr_subsidy_maternity_license m \
                       WHERE m.employee_id = %s AND ((m.start_date between %s and %s) OR\
                       (m.end_date between %s and %s) OR (m.start_date < %s \
                       AND m.end_date > %s))",(str(request.employee_id.id),request.date_start,request.date_end,request.date_start,request.date_end,request.date_start,request.date_end))
           result = cr.fetchone() 
           if result and result[0]:
               return False
       return True 
    
    _constraints = [(_validate_new_request1,'The employee is on medical certificate. You can not create a holidays request while the employee is on medical certificate state.',[]),
                    (_validate_new_request2,'The employee is on maternity license. You can not create a holidays request while the employee is on maternity license state.',[]),
                   ]  
    
df_hr_holidays_vacation_request()

class df_hr_holidays_vacation_planning(osv.osv):
    """
        Desoft's solution to manage the planning of the vacations of the company employees
        that he inherits for extension of the class planning on a vacation
    """
    _inherit = "df.hr.holidays.vacation.planning"
    
    def _validate_new_request1(self, cr, uid, ids, context=None):       
       """
            Verify that a health certificate in the same period not exist that he wishes 
            to accomplish his planning on a vacation for him.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       for request in self.browse(cr, uid, ids, context):
           #Checking for certificates
           cr.execute("SELECT count(c.id) as c FROM public.df_hr_subsidy_medical_certificate c\
                       WHERE c.employee_id = %s AND ((c.start_date_certificate between %s and %s) OR\
                       (c.end_date_certificate between %s and %s) OR (c.start_date_certificate < %s \
                       AND c.end_date_certificate > %s))",(str(request.employee_id.id),request.date_start,request.date_end,\
                                                           request.date_start,request.date_end,request.date_start,request.date_end))
           result = cr.fetchone() 
           if result and result[0]:
               return False
       return True 
    
    def _validate_new_request2(self, cr, uid, ids, context=None):       
       """
            Verify that a license of maternity in the same period that he desires 
            to accomplish it the planning on a vacation not exist.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       for request in self.browse(cr, uid, ids, context):
           #Checking for licenses
           cr.execute("SELECT count(m.id) as c FROM public.df_hr_subsidy_maternity_license m\
                       WHERE m.employee_id = %s AND ((m.start_date between %s and %s) OR\
                       (m.end_date between %s and %s) OR (m.start_date < %s \
                       AND m.end_date > %s))",(str(request.employee_id.id),request.date_start,request.date_end,\
                                                           request.date_start,request.date_end,request.date_start,request.date_end))
           result = cr.fetchone() 
           if result and result[0]:
               return False
       return True 
    
    _constraints = [(_validate_new_request1,'The employee is on medical certificate. You can not create a holidays request while the employee is on medical certificate state.',[]),
                    (_validate_new_request2,'The employee is on maternity license. You can not create a holidays request while the employee is on maternity license state.',[]),
                   ]  
    
df_hr_holidays_vacation_planning()

class df_hr_subsidy_maternity_license(osv.osv):
    _inherit = "df.hr.subsidy.maternity.license"
    
    def _validate_new_license(self, cr, uid, ids, context=None):       
       """
            This verifies that the employee does not believe a license of maternity 
            in the meantime on a vacation.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       
       for license in self.browse(cr, uid, ids, context):
           end_date = license.end_date
           if not end_date:
               end_date = str(self._function_end_date(cr,uid,[license.id])[license.id].date())
           #Checking for holidays request
           cr.execute("SELECT count(r.id) as c FROM public.df_hr_holidays_vacation_request r\
                       WHERE r.employee_id = %s AND ((r.date_start between %s and %s) OR\
                       (r.date_end between %s and %s) OR (r.date_end < %s \
                       AND r.date_end > %s))",(str(license.employee_id.id),license.start_date,end_date,\
                                                           license.start_date,end_date,license.start_date,end_date))
           
           request = cr.fetchone() 
           cr.execute("SELECT count(r.id) as c FROM public.df_hr_holidays_vacation_planning r\
                       WHERE r.employee_id = %s AND ((r.date_start between %s and %s) OR\
                       (r.date_end between %s and %s) OR (r.date_end < %s \
                       AND r.date_end > %s))",(str(license.employee_id.id),license.start_date,end_date,\
                                                           license.start_date,end_date,license.start_date,end_date))
           planning = cr.fetchone()
           if request and request[0] or planning and planning[0]:
               return False
       return True 
   
    _constraints = [(_validate_new_license,'The employee is on vacations in the rank of dates selected. You can not create a maternity license while the employee is on vacations.',[]),
                   ] 
    
df_hr_subsidy_maternity_license()

class df_hr_subsidy_medical_certificate(osv.osv):
    _inherit = "df.hr.subsidy.medical.certificate"
    
    def _validate_new_certificate(self, cr, uid, ids, context=None):       
       """
            This verifies that the employee does not believe a medical certificate
            in the meantime on a vacation.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False            
        """
       for cert in self.browse(cr, uid, ids, context):
           end_date = cert.end_date_certificate
           if not end_date:
               end_date = str(self._function_get_end_date(cr,uid,[cert.id])[cert.id].date())
           #Checking for holidays request
           cr.execute("SELECT count(r.id) as c FROM public.df_hr_holidays_vacation_request r\
                       WHERE r.employee_id = %s AND ((r.date_start between %s and %s) OR\
                       (r.date_end between %s and %s) OR (r.date_end < %s \
                       AND r.date_end > %s))",(str(cert.employee_id.id),cert.start_date_certificate,end_date,\
                                               cert.start_date_certificate,end_date,cert.start_date_certificate,end_date))
           request = cr.fetchone() 
           
           cr.execute("SELECT count(r.id) as c FROM public.df_hr_holidays_vacation_planning r\
                       WHERE r.employee_id = %s AND ((r.date_start between %s and %s) OR\
                       (r.date_end between %s and %s) OR (r.date_end < %s \
                       AND r.date_end > %s))",(str(cert.employee_id.id),cert.start_date_certificate,end_date,\
                                               cert.start_date_certificate,end_date,cert.start_date_certificate,end_date))
           
           planning = cr.fetchone()
           if request and request[0] or planning and planning[0]:
               return False
       return True 
   
    _constraints = [(_validate_new_certificate,'The employee is on vacations in the rank of dates selected. You can not create a medical certificate while the employee is on vacations.',[]),
                   ] 
    
df_hr_subsidy_medical_certificate()