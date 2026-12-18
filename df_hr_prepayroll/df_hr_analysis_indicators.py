'''
Created on 09/04/2013

@author: sucel
'''
from osv import fields, osv
import datetime
import time
from tools.translate import _
import netsvc

MONTHS=[('1','January'),('2','February'),('3','March'),('4','April'),
        ('5','May'),('6','June'),('7','July'),('8','August'),
        ('9','September'),('10','October'),('11','November'),('12','December'),]

class df_hr_analysis_indicators(osv.osv):
    """
        Desoft's solution to manage the analysis of indicators of the company 
    """
    _name = "df.hr.analysis.indicators"
    _description = "Analysis of indicators"
    
    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        reads = self.read(cr, uid, ids, ['company_name', 'year','months'], context=context)
        res = []
        for record in reads:
            company_name = record['company_name']
            year = record['year']
            months = record['months']
            name = ''
            if company_name and year and months:
                name = company_name + ' / ' + months + ' / ' + str(year)
            res.append((record['id'], name))
        return res    
    
    def _approved_by_function(self, cr, uid, ids, field, arg, context=None):    
        """
            List the employees that can approve the analysis
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments                       
            :param context: additional data from the view.

            :return:            
                * String lists of the ids of the employees that can approve the analysis
            
            If the ids list is not empty 
                
                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees that can approve the analysis               
            """    
        lst=[]
        group_pool=self.pool.get('res.groups')
        group_id=group_pool.search(cr, uid,[('name','=','HR Manager')])
        for group in group_pool.browse(cr, uid,group_id):
            for user in group.users:
                lst.append(user.id)
        obj_employee = self.pool.get('hr.employee')                
        ids2 = obj_employee.search(cr, uid,[('user_id','in',lst),('user_id','=',uid)])
        if not ids:
            return str(ids2)
        else:
            return dict((var_id, str(ids2)) for var_id in ids)
            
    _columns = {
                'company_name':fields.char('Company', size=64, required=True, readonly=True),
                'year': fields.integer('Year'),

                'months':fields.selection(MONTHS,'Months', required=True, readonly=True),                
                'total_employees_beginning': fields.integer('Total employees at the beginning'),
                'cont_ind_beginning': fields.integer('Contracted indefinitely'),
                'cont_certain_time_beginning': fields.integer('Contracted certain time'),
                
                'additions_period': fields.integer('Additions in the period'),
                'cont_ind_additions': fields.integer('Contracted indefinitely'),
                'cont_certain_time_additions': fields.integer('Contracted certain time'),
                
                'disposals_period': fields.integer('Disposals during the period'),
                                
                'not_affect_fluctuation': fields.integer('Not affect the fluctuation'),
                'retirement': fields.integer('Retirement'),
                'out_of_the_country': fields.integer('Out of the country'),
                'decease': fields.integer('Decease'),
                'contract_closing': fields.integer('Contract closing'),
                'need_prod_serv': fields.integer('On the need for production or services'),
                'transfer': fields.integer('Transfer'),
                'release_charge': fields.integer('Release from charge'),

                'others_not_affect': fields.integer('Others'),   
                
                'affect_fluctuation': fields.integer('Affect the fluctuation'),
                'freelance': fields.integer('Freelance'),

                'distance_center': fields.integer('Distance from the center'),

                'transfer_province_municipality': fields.integer('Transfer to another province or municipality'),
                'personal_problems': fields.integer('Family or personal problems'),
                'better_job_offers': fields.integer('Better job offers'),
                'health_problems': fields.integer('Health Problems'),
                'disciplinary_action': fields.integer('Disciplinary Action'),

                'others_affect': fields.integer('Others'),
                
                'total_fixed_workers': fields.integer('Total of fixed workers'),
                
                'total_employees_end': fields.integer('Total of employees at the end'),
                'moonlighting': fields.integer('Moonlighting'),
                'females': fields.integer('Females'),
                'trained': fields.integer('Trained'),
                
                'employees_by_department': fields.integer('Total employees by department'),
                'emp_dep_ids':fields.one2many('df.hr.analysis.ind.department','analysis_ind_id','Employees department', required=False),
               
                'direct_production_employees': fields.integer('Direct production Employees'),
                'average_workers': fields.integer('Average workers'),
                
                'rate_fluctuation': fields.float('Rate of fluctuation'),
                                
                'time_canledario_fund': fields.float('Fund calendar time'),
                
                'fund_nonworking_time': fields.float('Fund of nonworking time'),                                
                'festive_holiday_restbreaks': fields.float('Festive,Holiday, Rest breaks'),
                'vacation': fields.float('Vacation'),
                
                'fund_usable_maximum_time': fields.integer('Fund usable maximum time'),
                
                'fund_unused_total_time': fields.integer('Fund of unused total time'),
                
                'fund_unused_time_absences': fields.integer('Fund of unused time by absences'),
                'reason_pure_absenteeism': fields.one2many('df.hr.analysis.absenteeism.reason.pure.absenteeism', 'analysis_indicators_id','Fund of unused time by absences'),  
                
                'total_other_remunerated_absences': fields.integer('Total of other remunerated absences'),
                'other_remunerated_absences': fields.one2many('df.hr.analysis.absenteeism.reason.deduct','analysis_indicators_id','Other remunerated absences'),
                                 
                'fund_used_time': fields.float('Fund of used time'), 
                'performace_index_workday': fields.float('Performance Index of the workday'), 
                'index_pure_absteeism': fields.float('Index of pure absenteeism'),
                'general_index_absenteeism': fields.float('General index of absenteeism'),
                
#                'modifications_working_schedule':fields.boolean('Modifications working schedule', required=False),
                'modifications_working_schedule':fields.char('Modifications working schedule', size=64, required=False, readonly=False), 

                'state': fields.selection([('draft', 'New'), ('refuse', 'Refused'),('validate', 'Approved'),],
                                          'State', readonly=True),
                'approve_by': fields.many2one('hr.employee', 'Approve by', invisible=False, help="Employee belonging to the group manager whose job functions include approving the analysis of indicators."),
                'parent_id': fields.many2one('df.hr.analysis.indicators', 'Parent'),
                'linked_request_ids': fields.one2many('df.hr.analysis.indicators', 'parent_id', 'Linked Requests',),
#                'cant_employee_approved': fields.integer('Cant'),        
                'approved_by_function':fields.function(_approved_by_function, method=True,type='char'),
                }
   
    _defaults = {         
        'approved_by_function': lambda self, cr, uid, context:self._approved_by_function(cr, uid, None, None,context) 
    }
    
    def set_to_draft(self, cr, uid, ids, context=None):                
        """
             Initialize the shows of the workflow and update the status of the analysis in draft. 
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.                        
            
            :return: True
            
        """
        self.write(cr, uid, ids, {
            'state': 'draft',
            'approve_by': False,            
        }, context=context)
        wf_service = netsvc.LocalService("workflow")
        for id in ids:
            wf_service.trg_delete(uid, 'df.hr.analysis.indicators', id, cr)
            wf_service.trg_create(uid, 'df.hr.analysis.indicators', id, cr)
        to_unlink = []
        for record in self.browse(cr, uid, ids, context=context):
            for record2 in record.linked_request_ids:
                self.set_to_draft(cr, uid, [record2.id], context=context)
                to_unlink.append(record2.id)
        if to_unlink:
            self.unlink(cr, uid, to_unlink, context=context)
        return True 
    
    def analysis_draft(self, cr, uid, ids, context=None):        
        """
           Update the status of the analysis to draft.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
                     
        """
        return self.write(cr, uid, ids, {'state':'draft'}, context=context)
    
    def analysis_validate(self, cr, uid, ids, context=None):
        """
            If a valid employee to approve analysis exists 
            you update the status from the same one to validate.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                       
            :param context: additional data from the view.

            :raise:  osv.except_osv Does not exist an employee with permission to approve the request.
                     
        """
        approved_by = self.read(cr,uid,ids,['approve_by'])[0]['approve_by']
        if approved_by:
            return self.write(cr, uid, ids, {'state':'validate'}, context=context)
        else: raise osv.except_osv(_('Error'),_("Does not exist an employee with permission to approve the analysis!"))
            
    def analysis_refuse(self, cr, uid, ids,context=None):                     
         """
            If a valid employee to refuse analysis exists 
            you update the status from the same one to refuse.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.
            :param approval: Indicate if it is the first or the second approval                       
            :param context: additional data from the view.

            :raise:  osv.except_osv Does not exist an employee with permission to refuse the request.
                     
        """
         approved_by = self.read(cr,uid,ids,['approve_by'])[0]['approve_by']
         if approved_by:
             self.write(cr, uid, ids, {'state': 'refuse'}, context=context)
             return True
         else: raise osv.except_osv(_('Error'),_("Does not exist an employee with permission to refuse the analysis!"))    
    
df_hr_analysis_indicators()

class df_hr_movement_motive_not_affect(osv.osv):
    """
        Desoft's solution to manage the motives of movements that not affect the fluctuation.
    """
    _name = 'df.hr.movement.motive.not.affect'    
    _rec_name = 'classifier_id'
    _columns = {
        'classifier_id':fields.many2one('df.hr.classifier.payroll.movement.motive', 'Payroll Movement Motive', required=False),
        'amount':fields.float('Amount', required=True),
        'analysis_ind_id':fields.many2one('df.hr.analysis.indicators', 'Analysis of indicators'),
    }
df_hr_movement_motive_not_affect()

class df_hr_movement_motive_affect(osv.osv):
    """
        Desoft's solution to manage the motives of movements that affect the fluctuation.
    """
    _name = 'df.hr.movement.motive.affect'    
    _rec_name = 'classifier_id'
    _columns = {
        'classifier_id':fields.many2one('df.hr.classifier.payroll.movement.motive', 'Payroll Movement Motive', required=False),
        'amount':fields.float('Amount', required=True),
        'analysis_ind_id':fields.many2one('df.hr.analysis.indicators', 'Analysis of indicators'),
    }
df_hr_movement_motive_affect()

class df_hr_analysis_absenteeism_reason_pure_absenteeism(osv.osv):
    """
        Desoft's solution to manage the incidences to be deduct in time and amount.
    """
    _name = 'df.hr.analysis.absenteeism.reason.pure.absenteeism'
    _description = 'Incidences to be deduct in time and amount'    
    _rec_name = 'reason_code'
    _columns = { 
        'reason_code':fields.char('Reason Code', size=64, required=True),
        'time':fields.float('Time', required=True),
        'analysis_indicators_id':fields.many2one('df.hr.analysis.indicators', 'Analysis of indicators'),
    }
df_hr_analysis_absenteeism_reason_pure_absenteeism()
    
class df_hr_analysis_absenteeism_reason_deduct(osv.osv):
    """
        Desoft's solution to manage the incidences to be pay.
    """
    _name = 'df.hr.analysis.absenteeism.reason.deduct'
    _description = 'Incidences to be pay'   
    _rec_name = 'reason_code'
    _columns = { 
        'reason_code':fields.char('Reason Code', size=64, required=True),
        'time':fields.float('Time', required=True),
        'analysis_indicators_id':fields.many2one('df.hr.analysis.indicators', 'Analysis of indicators'),
    }

df_hr_analysis_absenteeism_reason_deduct()

class df_hr_analysis_ind_department(osv.osv):
    """
        Desoft's solution to manage the employees for department in the moment of the analysis.
    """
    _name = 'df.hr.analysis.ind.department'
    _description = 'Departments'
    _rec_name = 'department_id'
    _columns = {            
        'department_id':fields.many2one('hr.department', 'Department', required=True),
        'number_employees':fields.integer('Number of employees'),
        'analysis_ind_id':fields.many2one('df.hr.analysis.indicators', 'Analysis of indicators'),
    }
    _defaults = {
                'number_employees':0, 
                }  
df_hr_analysis_ind_department()


class df_hr_analysis_indicators_crosstab_year(osv.osv):
    """
        Desoft's solution to manage the data of the analysis of indicators Crosstab by Year.
    """
    _name = "df.hr.analysis.indicators.crosstab.year"
    _description = "Analysis of indicators Crosstab by Year" 
    _columns = {
        'company_name':fields.char('Company', size=64, required=True, readonly=True), 
        'year':fields.char('Year', size=64, required=True, readonly=True),
        'crosstab_ids':fields.one2many('df.hr.analysis.indicators.crosstab', 'parent_id', 'Label', required=False),
        }
df_hr_analysis_indicators_crosstab_year()    

class df_hr_analysis_indicators_crosstab(osv.osv):
    """
        Desoft's solution to manage the crossed references of the data of the report.
    """
    _name = "df.hr.analysis.indicators.crosstab"
    _description = "Analysis of indicators Crosstab" 
    
    _columns = { 
        'company_name':fields.char('Company', size=64, required=True, readonly=True),
        'year': fields.integer('Year'),
        'line': fields.integer('Line'),
        'name':fields.char('Name', size=64, required=True),        
        'indicators':fields.char('Indicators', size=64, required=True),
        'style': fields.integer('Style'),
        '1':fields.char('Name', size=64, required=True),
        '2':fields.char('Name', size=64, required=True),
        '3':fields.char('Name', size=64, required=True),
        '4':fields.char('Name', size=64, required=True),
        '5':fields.char('Name', size=64, required=True),
        '6':fields.char('Name', size=64, required=True),
        '7':fields.char('Name', size=64, required=True),
        '8':fields.char('Name', size=64, required=True),
        '9':fields.char('Name', size=64, required=True),
        '10':fields.char('Name', size=64, required=True),
        '11':fields.char('Name', size=64, required=True),
        '12':fields.char('Name', size=64, required=True),
        'um':fields.char('UM', size=64, required=False),
        'formula':fields.char('Formula', size=64, required=False),
        'parent_id':fields.many2one('df.hr.analysis.indicators.crosstab.year', 'Parent', required=False), 
    }
df_hr_analysis_indicators_crosstab()
