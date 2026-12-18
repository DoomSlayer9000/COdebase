#!/usr/bin/env python 
#-*- coding: utf-8 -*-

'''
Created on 31/01/2013

@author: sucel
'''

import time
from osv import osv, fields
from tools.translate import _
from datetime import datetime, timedelta
import math
from df_hr import df_hr_job_schedule
from df_hr_timesheet import *
from dateutil import relativedelta
from df_hr_base.df_hr_utils import date_range_month

MONTHS=[('1','January'),('2','February'),('3','March'),('4','April'),
        ('5','May'),('6','June'),('7','July'),('8','August'),
        ('9','September'),('10','October'),('11','November'),('12','December'),]

class df_hr_analysis_indicators_configuration(osv.osv_memory):
    """
        Wizard to manage the configuration of the analysis of indicators.
    """
    _name = 'df.hr.analysis.indicators.configuration'        
    _columns = {
        'rank_months':fields.boolean('Rank of months', required=False),
        'start_month':fields.selection(MONTHS,'Start Month', select=True, required=True),
        'end_month':fields.selection(MONTHS,'End Month', select=True), 
        'year': fields.integer('Year',required=True),           
    }
    _defaults = {  
        'year': lambda *a: datetime.now().year,
        }
    def calculate(self, cr, uid,ids, context=None):
        """
            Execute the calculation of analysis of indicators.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.                                   
            :param context: additional data from the view.                                  
            
            :return: dictionary with Description of the action of the model 
            df.hr.analysis.indicators
        """
        obj = self.browse(cr, uid, ids, context=context)[0]
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        company_name = self.pool.get('res.company').read(cr,uid,company_id,['name'])['name']
        obj_model_crosstab = self.pool.get('df.hr.analysis.indicators.crosstab')
        ids_crosstab = obj_model_crosstab.search(cr,uid,[('company_name','=',company_name),('year','=',obj.year)])        
        indicators = [{'total_employees_beginning':_('total_employees_beginning'),'style':1,'um':'H'},{'cont_ind_beginning':_('cont_ind_beginning'),'style':2,'um':'H'},{'cont_certain_time_beginning':_('cont_certain_time_beginning'),'style':2,'um':'H'},{'additions_period':_('additions_period'),'style':1,'um':'H'},
                           {'cont_ind_additions':_('cont_ind_additions'),'style':2,'um':'H'},{'cont_certain_time_additions':_('cont_certain_time_additions'),'style':2,'um':'H'},{'disposals_period':_('disposals_period'),'style':1,'um':'H'},{'not_affect_fluctuation':_('not_affect_fluctuation'),'style':3,'um':'H'},{'retirement':_('retirement'),'style':2,'um':'H'},
                           {'out_of_the_country':_('out_of_the_country'),'style':2,'um':'H'},{'decease':_('decease'),'style':2,'um':'H'},{'contract_closing':_('contract_closing'),'style':2,'um':'H'},{'need_prod_serv':_('need_prod_serv'),'style':2,'um':'H'},{'transfer':_('transfer'),'style':2,'um':'H'},{'release_charge':_('release_charge'),'style':2,'um':'H'},{'others_not_affect':_('others_not_affect'),'style':2,'um':'H'},
                           {'affect_fluctuation':_('affect_fluctuation'),'style':3,'um':'H'},{'freelance':_('freelance'),'style':2,'um':'H'},{'distance_center':_('distance_center'),'style':2,'um':'H'},{'transfer_province_municipality':_('transfer_province_municipality'),'style':2,'um':'H'},{'personal_problems':_('personal_problems'),'style':2,'um':'H'},
                           {'better_job_offers':_('better_job_offers'),'style':2,'um':'H'},{'health_problems':_('health_problems'),'style':2,'um':'H'},{'disciplinary_action':_('disciplinary_action'),'style':2,'um':'H'},{'others_affect':_('others_affect'),'style':2,'um':'H'},{'total_fixed_workers':_('total_fixed_workers'),'style':3,'um':'H'},{'total_employees_end':_('total_employees_end'),'style':1,'um':'H'},
                           {'moonlighting':_('moonlighting'),'style':2,'um':'H'},{'females':_('females'),'style':2,'um':'H'},{'trained':_('trained'),'style':2,'um':'H'},{'employees_by_department':_('employees_by_department'),'style':1,'um':'H'},
                           {'direct_production_employees':_('direct_production_employees'),'style':1,'um':'H'},{'average_workers':_('average_workers'),'style':3,'um':'H'},{'rate_fluctuation':_('rate_fluctuation'),'style':1,'um':'%'},
                           {'time_canledario_fund':_('time_canledario_fund'),'style':3,'um':'H/D'},{'fund_nonworking_time':_('fund_nonworking_time'),'style':1,'um':'H/D'},{'festive_holiday_restbreaks':_('festive_holiday_restbreaks'),'style':2,'um':'H/D'},
                           {'vacation':_('vacation'),'style':2,'um':'H/D'},{'fund_usable_maximum_time':_('fund_usable_maximum_time'),'style':1,'um':'H/D'},{'fund_unused_total_time':_('fund_unused_total_time'),'style':1,'um':'H/D'},{'fund_unused_time_absences':_('fund_unused_time_absences'),'style':1,'um':'H/D'},{'CM':_('CM'),'style':2,'um':'H/D'},{'LSS':_ ('LSS'),'style':2,'um':'H/D'},
                           {'AA':_('AA'),'style':2,'um':'H/D'},{'AI':_('AI'),'style':2,'um':'H/D'},
                           {'total_other_remunerated_absences':_('total_other_remunerated_absences'),'style':1,'um':'H/D'},{'LM':_('LM'),'style':2,'um':'H/D'},{'UNI':_('UNI'),'style':2,'um':'H/D'},{'MM1':_('MM1'),'style':2,'um':'H/D'},{'MM2':_('MM2'),'style':2,'um':'H/D'},
                           {'CCL':_('CCL'),'style':2,'um':'H/D'},{'MA':_('MA'),'style':2,'um':'H/D'},{'CMJ':_('CMJ'),'style':2,'um':'H/D'},{'MCB':_('MCB'),'style':2,'um':'H/D'},
                           {'PSOC':_('PSOC'),'style':2,'um':'H/D'},{'OPM':_('OPM'),'style':2,'um':'H/D'},{'MIN':_('MIN'),'style':2,'um':'H/D'},{'DS':_('DS'),'style':2,'um':'H/D'},{'IL':_('IL'),'style':2,'um':'H/D'},{'MCHF':_('MCHF'),'style':2,'um':'H/D'},
                           {'fund_used_time':_('fund_used_time'),'style':1,'um':'H/D'},{'performace_index_workday':_('performace_index_workday'),'style':1,'um':'%'},
                           {'index_pure_absteeism':_('index_pure_absteeism'),'style':1,'um':'%'},{'general_index_absenteeism':_('general_index_absenteeism'),'style':1,'um':'%'},{'modifications_working_schedule':_('modifications_working_schedule'),'style':3,'um':_('Yes/No')}
                           ] 
                   
        obj_department = self.pool.get('hr.department')
        for department in obj_department.search(cr,uid,[]):           
            department_name = obj_department.read(cr,uid,[department],['name'],context=context)[0]['name']
            indicators.insert(31, {department_name:department_name,'style':2,'um':'H'})        
        
        if ids_crosstab:
            obj_model_crosstab.unlink(cr, uid,ids_crosstab,context=context)
        i = 1            
        for ind in indicators: 
           values = {
                     'company_name':company_name,
                     'year':obj.year,
                     'style':ind.pop('style'),
                     'um':ind.pop('um'),                         
                     'indicators':ind.keys()[0],                         
                     'name':ind[ind.keys()[0]],
                     'line':i,                        
                     '1':'',
                     '2':'',
                     '3':'',
                     '4':'',
                     '5':'',
                     '6':'',
                     '7':'',
                     '8':'',
                     '9':'',
                     '10':'',
                     '11':'',
                     '12':'',
                     }
           i = i+1
           ids_crosstab.append(obj_model_crosstab.create(cr, uid,values, context=context))
           
        reads_crosstab = obj_model_crosstab.read(cr,uid,ids_crosstab,['indicators'])
           
        obj = self.browse(cr, uid, ids, context=context)[0]
        if obj.rank_months:
            start = int(obj.start_month)
            end = int(obj.end_month)
            while start <= end:
                start_month, end_month = date_range_month(start,start,obj.year)
                self.calculate1(cr, uid,ids,start_month,end_month,company_name,reads_crosstab,company_id,obj.year,context)
                start += 1
        else:
            start_month, end_month = date_range_month(obj.start_month,obj.end_month,obj.year)
            self.calculate1(cr, uid,ids,start_month,end_month,company_name,reads_crosstab,company_id,obj.year,context)
            
        obj_model = self.pool.get('df.hr.analysis.indicators.crosstab.year')
        crosstab_parent_ids = obj_model.search(cr,uid,[('year','=',obj.year),('company_name','=',company_name)])
        if crosstab_parent_ids:
            obj_model.unlink(cr, uid, crosstab_parent_ids, context=context)
        obj_model.create(cr,uid,{'company_name':company_name,'year':obj.year}, context=context)
                
        models_data = self.pool.get('ir.model.data')
        tree_view = models_data.get_object_reference(cr, uid, 'df_hr_prepayroll', 'df_hr_analysis_indicators_view_tree')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_prepayroll', 'df_hr_analysis_indicators_view_form')
        return  {
              'view_type': 'form',
              'view_mode': 'tree,form',
              'res_model': 'df.hr.analysis.indicators',
              'view_id': False,
              'views': [(tree_view and tree_view[1] or False, 'tree'),
                        (form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'current',
              'context':context,
            }
         
    def calculate1(self, cr, uid,ids,start_month,end_month,company_name,reads_crosstab,company_id,year,context=None):
        """
            Carry out the calculation of the values for each indicator to analyze.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.                                   
            :param start_month: Month of beginning for the analysis, 
            :param end_month: Month of end for the analysis,
            :param company_name: Name of the company,
            :param reads_crosstab: Indicators,
            :param company_id: ID of the Company,
            :param year: Year,
            :param context: additional data from the view. 
        """
        obj_model = self.pool.get('df.hr.analysis.indicators')
        obj = self.browse(cr, uid, ids, context=context)[0]
        obj_employee = self.pool.get('hr.employee')
        obj_timesheet = self.pool.get('df.hr.timesheet.incidence')
        obj_payroll_mov = self.pool.get('df.hr.payroll.movement')
                
        if start_month.month > datetime.now().month or end_month.month > datetime.now().month:
            raise osv.except_osv(_('Error'),_("The or the months in the period must be less or equal to the current month.")) 
        
        months = MONTHS[start_month.month-1][0]
         
        # By erasing previous analysis with equaling characteristics
        analysis_ids = obj_model.search(cr,uid,[('months','=',months),('company_name','=',company_name),('year','=',year)])
        if analysis_ids:
            obj_model.unlink(cr, uid, analysis_ids, context=context)
                    
        # Total of herons to the start-up        
        employees_permanent = obj_employee.search(cr,uid,[('contract_type_code','=','1')])
        employees_temporary = obj_employee.search(cr,uid,[('contract_type_code','!=','1')])
        emp_perm = 0
        emp_temp = 0
        for emp in employees_permanent:
            if obj_employee._is_hired_date(cr,uid,emp,str(start_month)):
                emp_perm +=1
        for emp in employees_temporary:
            if obj_employee._is_hired_date(cr,uid,emp,str(start_month)):
                emp_temp +=1             
        tt_begining = emp_perm + emp_temp
        
        # High in the period      
        add_period = obj_payroll_mov.search(cr,uid,[('type_id.code','=','1'),('date','>',start_month),('date','<=',end_month)])
        emp_perm_add = 0
        emp_tem_add = 0
        contract_types = obj_payroll_mov.read(cr, uid, add_period, ['contract_type'], context=context)
        for type in contract_types:            
            if type['contract_type']=='Indeterminado':
                emp_perm_add += 1
            elif type['contract_type']!='Indeterminado':
                emp_tem_add +=1
        add_period = emp_perm_add + emp_tem_add       
        
        # Drops in the period       
        disp_period = obj_payroll_mov.search(cr,uid,[('type_id.code','=','2'),('date','>=',start_month),('date','<=',end_month)])
        
        # It do not fall the fluctuation       
        retirement = 0
        out_of_the_country = 0
        decease = 0 
        contract_closing = 0         
        need_prod_serv = 0
        transfer = 0
        release_charge = 0
        others_not_affect = 0
        
        # Fall the fluctuation 
        freelance = 0
        distance_center =0
        tran_prov_mun =0
        personal_problems =0
        better_job_offers = 0
        health_problems = 0
        disciplinary_action = 0
        others_affect = 0
        
        motive = obj_payroll_mov.read(cr, uid, disp_period, ['motive_id'], context=context)
        motive_ids =[]
        for mot in motive:
            motive_ids.append(mot['motive_id'][0])
        for mot in self.pool.get('df.hr.classifier.payroll.movement.motive').read(cr, uid, motive_ids, ['code','fluctuation'], context=context):
           if mot['code'] == '4':
               retirement +=1 
           elif mot['code'] == '6':
               out_of_the_country +=1
           elif mot['code'] == '5':
               decease += 1
           elif mot['code']== '3':
               contract_closing +=1
           elif mot['code']=='1':
               need_prod_serv +=1
           elif mot['code'] =='7':
               transfer +=1
           elif mot['code']=='8':
               release_charge +=1
           elif mot['code']=='9':
               freelance += 1
           elif mot['code']=='11':
               distance_center +=1
           elif mot['code']=='12':
               tran_prov_mun +=1
           elif mot['code']=='10':
               personal_problems +=1
           elif mot['code']=='13':
               better_job_offers +=1
           elif mot['code']=='14':
               health_problems +=1
           elif mot['code']=='15':
               disciplinary_action +=1
           else:
               if mot['fluctuation']:
                   others_affect +=1
               else:others_not_affect += 1
                    
               
        not_affect_fluctuation = retirement + out_of_the_country + decease + contract_closing + need_prod_serv + transfer + release_charge + others_not_affect 
        affect_fluctuation = freelance + distance_center + tran_prov_mun + personal_problems + better_job_offers + health_problems + disciplinary_action + others_affect
        disp_period = not_affect_fluctuation + affect_fluctuation        
        
        # Total of fixed herons
        employees_perm_end = obj_employee.search(cr,uid,[('contract_type_code','=','1'),('contract_id.state','=','approved'),('contract_id.date_start','<=',end_month)])
        total_fixed_workers = len(employees_perm_end)
        
        # Total of herons to the end
        moonlighting = 0
        total_employees_end = tt_begining + add_period - disp_period  
        for emp in obj_employee.search(cr,uid,[('contract_id.state','=','approved'),('contract_id.date_start','<=',end_month)]):
            if len(obj_employee.read(cr,uid,emp,['contract_ids'])['contract_ids']) > 1:
                moonlighting += 1 
        females = len(obj_employee.search(cr,uid,[('gender','=','female'),('contract_id.state','=','approved'),('contract_id.date_start','<=',end_month)]))
        trained = len(obj_employee.search(cr,uid,[('contract_id.state','=','approved'),('contract_id.date_start','<=',end_month),('contract_id.type_id.code','=','2')]))
        
        
        # Total of herons for area
        deps_emps = self.pool.get('hr.department').read(cr,uid,self.pool.get('hr.department').search(cr,uid,[]))
        total_emps_dep = 0
        emps_deps = []
        payroll_mov_add = []
        payroll_mov_disp =[]
        for dep in deps_emps:
            payroll_mov_add = obj_payroll_mov.search(cr,uid,[('type_id.code','=','1'),('employee_id.department_id.id','=',dep['id']),('date','<=',end_month)])
            payroll_mov_disp = obj_payroll_mov.search(cr,uid,[('type_id.code','=','2'),('employee_id.department_id.id','=',dep['id']),('date','<=',end_month)])
            total_emps_dep += len(payroll_mov_add)-len(payroll_mov_disp)
                    
        emps_deps = [(0,0,{'department_id':dep['id'],'number_employees':(len(obj_payroll_mov.search(cr,uid,[('type_id.code','=','1'),('employee_id.department_id.id','=',dep['id']),('date','<=',end_month)]))-len(obj_payroll_mov.search(cr,uid,[('type_id.code','=','2'),('employee_id.department_id.id','=',dep['id']),('date','<=',end_month)])))})
                                         for dep in deps_emps]   
        # Direct herons
        emp_direct_prod = len(self.pool.get('hr.employee').search(cr,uid,[('direct_production','=',True),('contract_id.state','=','approved'),('contract_id.date_start','<=',end_month)],context=context)) 
        
        # Average of herons and buttom of time not working
        start = start_month
        cant_employees = 0
        while start <= end_month:
            for emp in obj_employee.search(cr,uid,[]):
                if obj_employee._is_hired_date(cr,uid,emp,str(start)):
                    cant_employees += 1
            start = start + timedelta(days=1)                            
        average_workers = cant_employees/(end_month-start_month).days
        
        # Rate of fluctuation 
        if total_fixed_workers > 0:
            rate_fluctuation = (affect_fluctuation/total_fixed_workers)*100
        else: rate_fluctuation = 0.00  
        
        # Buttom of calendar time
        time_canledario_fund = ((end_month-start_month).days + 1)  * average_workers
        
        # Buttom of time not working       
        vacation = len(obj_timesheet.search(cr,uid,[('reason_id.code','=','VAC'),('date','>=',start_month),('date','<=',end_month)]))
        fest_hol_rest = (end_month-start_month).days - self.pool.get('res.company').workable_days_amount(cr, uid,company_id, obj.year,start_month, end_month)
        fund_nonworking_time = (vacation + fest_hol_rest)*average_workers
        
        # Buttom of maximum usable time       
        fund_usable_maximum_time = time_canledario_fund - fund_nonworking_time
        
        # Buttom of time not used
        inc_absences = {}
        inc_ids = []    
        for code in ['CM','AA','AI','LSS']: 
            inc_ids = obj_timesheet.search(cr,uid,[('reason_id.code','=',code),('date','>=',start_month),('date','<=',end_month)])
            if inc_absences.has_key(code):
                inc_absences[code]+=len(inc_ids)
            else:inc_absences[code]= len(inc_ids)
        reason_absences = [(0,0,{'reason_code':inc,'time':inc_absences[inc]})
                                             for inc in inc_absences] 
          
        inc_rem_absences = {}  
        inc_ids = []
        for code in ['LM','UNI','CCL','MM1','MM2','MA','CMJ','MCHF','MCB','PSOC','OPM','MIN','DS','IL']:
            inc_ids = obj_timesheet.search(cr,uid,[('reason_id.code','=',code),('date','>=',start_month),('date','<=',end_month)])
            if inc_rem_absences.has_key(code):
                inc_rem_absences[code] += len(inc_ids)
            else:
                inc_rem_absences[code] = len(inc_ids)        
        reason_rem_absences = [(0,0,{'reason_code':inc,'time':inc_rem_absences[inc]})
                                             for inc in inc_rem_absences]
        
        fund_unused_time_absences = 0
        for inc in inc_absences:
            fund_unused_time_absences += inc_absences[inc] 
        #fund_unused_time_absences *= average_workers
        
        total_other_remunerated_absences = 0
        for inc in inc_rem_absences:
            total_other_remunerated_absences += inc_rem_absences[inc]
        #total_other_remunerated_absences *= average_workers 
        
        fund_unused_total_time = fund_unused_time_absences + total_other_remunerated_absences
        
        # Buttom of time used 
        fund_used_time = fund_usable_maximum_time - fund_unused_total_time
        
        # Performace index workday
        if fund_usable_maximum_time > 0:
            performace_index_workday = (fund_used_time/fund_usable_maximum_time)*100
            
            # Index pure absteeism
            index_pure_absteeism = (fund_unused_time_absences/fund_usable_maximum_time)*100
            
            # General index absenteeism 
            general_index_absenteeism = (fund_unused_total_time/fund_usable_maximum_time)*100
        else:
            performace_index_workday = 0.00
            index_pure_absteeism = 0.00
            general_index_absenteeism = 0.00
            
        # Modifications in the hour hand of work
        obj_modifications = self.pool.get('df.hr.resource.calendar.change')
        modifications = []
        
        for record in obj_modifications.search(cr,uid,[('date_start','>=',start_month),('date_start','<=',end_month),('date_end','>=',start_month),('date_end','<=',end_month)],context=context):
            modifications.append(record)                
        if modifications:                     
            modifications = _('Yes')
        else:
            modifications = _('No')
            
        result_value = {                       
                        'total_employees_beginning':tt_begining,
                        'cont_ind_beginning':emp_perm,    
                        'cont_certain_time_beginning':emp_temp,
                        'additions_period':add_period,
                        'cont_ind_additions':emp_perm_add,
                        'cont_certain_time_additions':emp_tem_add,
                        'disposals_period':disp_period,
                        'not_affect_fluctuation':not_affect_fluctuation,
                        'retirement': retirement,
                        'out_of_the_country':out_of_the_country,
                        'decease':decease,
                        'contract_closing':contract_closing,
                        'need_prod_serv':need_prod_serv,
                        'transfer':transfer,
                        'release_charge':release_charge,
                        'others_not_affect':others_not_affect,
                        'affect_fluctuation':affect_fluctuation,
                        'freelance':freelance,
                        'distance_center':distance_center,
                        'transfer_province_municipality':tran_prov_mun,
                        'personal_problems':personal_problems,
                        'better_job_offers':better_job_offers,
                        'health_problems':health_problems,
                        'disciplinary_action':disciplinary_action,
                        'others_affect':others_affect,
                        'total_fixed_workers':total_fixed_workers,
                        'total_employees_end':total_employees_end,
                        'moonlighting':moonlighting,
                        'females':females,
                        'trained':trained,
                        'employees_by_department':total_emps_dep,
                        'emp_dep_ids':emps_deps,
                        'direct_production_employees':emp_direct_prod,
                        'average_workers':average_workers,
                        'rate_fluctuation':rate_fluctuation,
                        'time_canledario_fund':time_canledario_fund,
                        'fund_nonworking_time':fund_nonworking_time,
                        'festive_holiday_restbreaks':fest_hol_rest,
                        'vacation':vacation,
                        'fund_usable_maximum_time':fund_usable_maximum_time,
                        'fund_unused_total_time':fund_unused_total_time,
                        'fund_unused_time_absences':fund_unused_time_absences,
                        'reason_pure_absenteeism':reason_absences,
                        'total_other_remunerated_absences':total_other_remunerated_absences,
                        'other_remunerated_absences':reason_rem_absences,
                        'fund_used_time':fund_used_time,
                        'performace_index_workday':round(performace_index_workday,2),
                        'index_pure_absteeism':round(index_pure_absteeism,2),
                        'general_index_absenteeism':round(general_index_absenteeism,2),
                        'modifications_working_schedule':modifications                        
                        }     
        # By creating model of analysis of indicators       
        result_value['company_name']=company_name
        result_value['year']=year
        result_value['months']=months
        obj_model = self.pool.get('df.hr.analysis.indicators').create(cr, uid,result_value,context=context)                             
        obj_model_crosstab = self.pool.get('df.hr.analysis.indicators.crosstab')
        obj_department = self.pool.get('hr.department')
        dep_name_read = obj_department.read(cr,uid,obj_department.search(cr,uid,[]),['name'],context=context)
        dep_name = []
        for elem in dep_name_read:
            dep_name.append(elem['name'])              
        for elem in reads_crosstab: 
            if elem['indicators'] in ['CM','LSS','AA','AI']:
                for record in reason_absences:
                    if record[2]['reason_code'] == elem['indicators']:
                       values = {                       
                                 months:str(record[2]['time'])
                                 }  
            elif elem['indicators'] in ['LM','UNI','MM1','MM2','CCL','MA','CMJ','MCB','PSOC','OPM','MIN','DS','IL','MCHF']:
                for record in reason_rem_absences:
                    if record[2]['reason_code'] == elem['indicators']:
                       values = {                       
                                 months:str(record[2]['time'])
                                 }            
            
            elif elem['indicators'] in dep_name:
                for record in emps_deps:
                    read_name = obj_department.read(cr,uid,record[2]['department_id'],['name'],context=context)
                    if read_name['name'] == elem['indicators']:                            
                        values = {months:str(record[2]['number_employees'])}                    
            else:
                values = {                       
                           months:str(result_value[elem['indicators']])
                         }
                 
            # By adding formula           
            crosstab_ids = []            
            if elem['indicators'] == 'total_employees_beginning':
               crosstab_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['cont_ind_beginning','cont_certain_time_beginning'])])            
               
            elif elem['indicators'] == 'additions_period':
                crosstab_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['cont_ind_additions','cont_certain_time_additions'])])
                
            elif elem['indicators'] == 'disposals_period':
                crosstab_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['not_affect_fluctuation','affect_fluctuation'])])
                
            elif elem['indicators'] == 'fund_unused_total_time':
                crosstab_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['fund_unused_time_absences','total_other_remunerated_absences'])])
            
            if crosstab_ids:
                lines = obj_model_crosstab.read(cr,uid,crosstab_ids,['line']) 
                formula = '('+ str(lines.pop(0)['line']) + '+' + str(lines.pop()['line']) + ')'
                values['formula'] = formula
                
            # With sum
            crosst_ids = []           
            if elem['indicators'] == 'not_affect_fluctuation':
               crosst_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['retirement','out_of_the_country','decease','contract_closing','need_prod_serv','transfer','release_charge','others_not_affect'])])            
               
            elif elem['indicators'] == 'affect_fluctuation':
                crosst_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['freelance','distance_center','transfer_province_municipality','personal_problems','better_job_offers','health_problems','disciplinary_action','others_affect'])])
                
            elif elem['indicators'] == 'employees_by_department':
                line1 = obj_model_crosstab.read(cr,uid,[elem['id']],['line'])[0]['line']
                line2 = line1 + len(emps_deps)+1 
                crosst_ids = obj_model_crosstab.search(cr,uid,[('line','>',line1),('line','<',line2)])
                
                
            elif elem['indicators'] == 'total_other_remunerated_absences':
                crosst_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['LM','UNI','MM1','MM2','CCL','MA','CMJ','MCB','PSOC','OPM','MIN','DS','IL','MCHF'])])
                
            elif elem['indicators'] == 'fund_unused_time_absences':
                crosst_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['CM','LSS','AA','AI'])])
            
            if crosst_ids:
                lines = obj_model_crosstab.read(cr,uid,crosst_ids,['line'])
                if len(lines) > 1:
                    formula = 'Σ' + '('+ str(lines.pop(0)['line']) + ' ' + 'a' + ' ' + str(lines.pop()['line']) + ')'
                else:
                    formula = 'Σ' + '('+ str(lines.pop(0)['line']) + ')'
                values['formula'] = formula 
                
            # Multiplying for 100
            cross_ids = []
            if elem['indicators'] == 'rate_fluctuation':
               cross_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['affect_fluctuation','total_fixed_workers'])])            
               
            elif elem['indicators'] == 'performace_index_workday':
                cross_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['fund_used_time','fund_usable_maximum_time'])])
                
            elif elem['indicators'] == 'index_pure_absteeism':
                cross_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['fund_unused_time_absences','fund_usable_maximum_time'])])
                
            elif elem['indicators'] == 'general_index_absenteeism':
                cross_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['fund_unused_total_time','fund_usable_maximum_time'])])
            
            if cross_ids:
                lines = obj_model_crosstab.read(cr,uid,cross_ids,['line']) 
                formula = '('+ str(lines.pop(1)['line']) + '/' + str(lines.pop()['line']) + '*' + '100' +')'
                values['formula'] = formula
                       
            # With subtraction
            cros_ids = [] 
            if elem['indicators'] == 'fund_usable_maximum_time':
               cros_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['time_canledario_fund','fund_nonworking_time'])])            
               
            elif elem['indicators'] == 'fund_used_time':
                cros_ids = obj_model_crosstab.search(cr,uid,[('indicators','in',['fund_usable_maximum_time','fund_unused_total_time'])])
                
            if cros_ids:
                lines = obj_model_crosstab.read(cr,uid,cros_ids,['line']) 
                formula = '('+ str(lines.pop(0)['line']) + '-' + str(lines.pop()['line']) +')'
                values['formula'] = formula            
                
            obj_model_crosstab.write(cr, uid,[elem['id']],values, context=context)          
        
df_hr_analysis_indicators_configuration()