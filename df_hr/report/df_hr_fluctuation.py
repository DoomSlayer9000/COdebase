# -*- encoding: utf-8 -*-
'''
Created on 03/11/2014

@author: sandor
'''

import time
from report import report_sxw

class df_hr_fluctuation(report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context=None):
        super(df_hr_fluctuation, self).__init__(cr, uid, name, context=None)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data,
            'line_num': self.line_num,
            'get_begin_date': self.get_begin_date,
            'get_end_date': self.get_end_date,
            'get_addr':self.get_addr,
            'get_procedence':self.get_procedence,
            'is_end_motive': self.is_end_motive
        })
        self.logo = False
        self.line = 0
        
    def line_num(self):
        self.line += 1  
        return self.line
         
#    def get_data(self):
#        objts = self.pool.get('hr.employee')
#        all_ids = objts.search(self.cr, self.uid, [('full_name', '!=','Administrator Admin Admin'), ('movement_ids','!=','[]')], context={'active_test':False, 'all':True})
#        employees = objts.browse(self.cr, self.uid, all_ids)
#        return employees 
    
    def get_data(self):
        ''' Gets the data used for iteration in the report. 
            Returns  the employees (as objects) corresponding to the payroll movements 
            having a position of non training type'''
        
        self.cr.execute("SELECT name FROM df_hr_position WHERE is_training = False")
        positions = self.cr.dictfetchall()
#        valid_pos_ids=[]                   
#        for pos in positions:
#            valid_pos_ids.append(pos['name']) 
        valid_pos_ids = [pos['name'] for pos in positions]  # list of the non-training positions names
        objts = self.pool.get('df.hr.payroll.movement')
        selected_ids = objts.search(self.cr, self.uid, [('position_id','in',valid_pos_ids)], context={'active_test':False, 'all':True})
        movements = objts.browse(self.cr, self.uid, selected_ids)  # payroll movement corresponding to non-training positions 
        objts = []
        for vals in movements:
            emp = vals.employee_id   
            if emp not in objts: 
                objts.append(emp)     # list of non repeated employees corresponding to the desired payroll movements
                
        return objts

    def get_addr(self, employee):
        ''' Gets the employee's complete address '''
        address = ''
        address_id = employee.address_home_id
        if address_id:
            address += (address_id.street or '')
            address += (address_id.number or '') and (', No. ' + address_id.number)
            address += ( (address_id.street2 and address_id.street3 or '') and (', e/ ' + address_id.street2 + ' y ' + address_id.street3) ) or \
                         ( (address_id.street2 or address_id.street3) and (', Entrecalle: ' + (address_id.street2 or address_id.street3)) ) or '' 
            address += (address_id.city or '') and (', Rpto. ' + address_id.city)
            address += (address_id.municipality_id.name or '') and (', ' + address_id.municipality_id.name)
            address += (address_id.state_id.name or '')  and (', ' + address_id.state_id.name)
            address += (address_id.country_id.name or '') and (', ' + address_id.country_id.name)
            
        return address
    
    def get_begin_date(self, employee):
        ''' Gets the date of the first contract of the specified employee '''
        for movement in employee.movement_ids:
            if movement.type_id.name == 'Alta':
                return movement.date
        return ''
    
    def get_end_date(self,employee):
        ''' Gets the date of the termination of the contracts of the specified employee '''
        for movement in employee.movement_ids:
            if movement.type_id.name == 'Baja':
                return movement.date
        return ''
    
                
    def get_procedence(self,employee):
        '''Not usable for the moment'''
#        dates = []                      # Fechas de los registros de la trayectoria laboral del empleado
#        ents = {}                       # Entidades de la trayectoria correspoendientes a las fechas
#        trajectories = employee.working_trajectory_ids                      
#        for traject in trajectories:
#            date_end = traject.date_end
#            if date_end:
#                dates.append(date_end)
#                ents[date_end]= traject.entity
#        dates.sort()
#        if len(ents)>0:     
#            if employee.active:
#                return ents[dates[-1]]     # Retorna la entidad correspondiente a la ultima fecha de la trayectiria laboral
#            elif len(ents)>1:
#                return ents[dates[-2]]     # Retorna la entidad correspondiente a la penultima fecha de la trayectiria laboral
        return ''                         ## ya que cuando se desactiva un empleado se agrega un record a la tabla de trayectoria laboral

    def is_end_motive(self, employee, motive=None):
        ''' Returns " X" if the payroll movement motive matches the value passed through the parameter "motive", 
        otherwise returns an empty character '''
        for movement in employee.movement_ids:
            if movement.type_id.name == 'Baja' and movement.motive_id.name == motive:
                return ' X'
        return ''


report_sxw.report_sxw('report.emp_fluctuation_register', 'hr.employee', 'addons/df_hr/report/df_hr_fluctuation.rml', parser=df_hr_fluctuation, header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: