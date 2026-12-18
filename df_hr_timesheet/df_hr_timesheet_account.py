'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import time
import datetime
from datetime import timedelta
from df_hr import df_hr_contract

class df_hr_timesheet_employee_account(osv.osv):
    """Model for changes in the cost center of the employees on a range of dates"""
    
    _name = 'df.hr.timesheet.employee.account'
    _description = 'Relation Cost Center/Employee'
    _columns = {
        'account_id': fields.many2one('account.analytic.account','Cost Center'),        
        'employee_ids': fields.many2many('hr.employee','df_hr_timesheet_employee_account_relation','relation_id','employee_id','Employees',domain="[('status','!=','not_hired'),('status','!=','in_hiring')]"),
        'date_start': fields.date('Date Start'),
        'date_end': fields.date('Date End'),
    }
    
    def create(self, cr, uid, vals, context=None):
        date_start = vals['date_start']
        date_end = vals['date_end']
        employee_ids = vals['employee_ids'][0][2]
        account_id = vals['account_id']
        for emp_id in employee_ids:
            contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
            if contract_id:
                contract_id = contract_id[0]
            attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',date_start),('date','<=',date_end)])
            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':account_id}, context=context)
        return super(df_hr_timesheet_employee_account, self).create(cr, uid, vals, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):
        for record in self.read(cr,uid,ids,['date_start','date_end','employee_ids','account_id']):
            
            contract_ids = []
            for emp_id in record['employee_ids']:
                contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                if contract_id:
                    contract_ids.append(contract_id[0])
            
            account_id = record['account_id'][0]
            if 'account_id' in vals: 
                account_id = vals['account_id']
                attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','in',contract_ids),('employee_id','in',record['employee_ids']),('date','>=',record['date_start']),('date','<=',record['date_end'])])
                self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':vals['account_id']}, context=context)
            
            date_start = datetime.datetime.strptime(record['date_start'],"%Y-%m-%d") 
            if 'date_start' in vals: 
                date_start_new = datetime.datetime.strptime(vals['date_start'],"%Y-%m-%d")
                if date_start < date_start_new:
                    for emp_id in record['employee_ids']:
                        contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                        if contract_id:
                            contract_id=contract_id[0]
                            date_tmp = date_start_new - timedelta(days = 1)
                            movements = df_hr_contract.contract_payroll_mov_rank_dates(self,cr,uid,contract_id,str(date_start.date()),str(date_tmp.date()),context)
                            for mov_id in movements.keys():
                                attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',movements[mov_id][0] ),('date','<=',movements[mov_id][1])])
                                dep_id = self.pool.get('df.hr.payroll.movement').read(cr,uid,mov_id,['dep_id'],context)['dep_id']
                                if dep_id:
                                    account_id = self.pool.get('hr.department').read(cr,uid,dep_id[0],['account_id'],context)['account_id']
                                    if account_id: 
                                        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':account_id[0]}, context=context)
                else:
                    attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','in',contract_ids),('employee_id','in',record['employee_ids']),('date','>=',date_start_new.date()),('date','<',date_start.date())])
                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attend_ids,{'account_id':account_id if account_id else record['account_id'][0]}, context=context)
                date_start = date_start_new 
            
            date_end = datetime.datetime.strptime(record['date_end'],"%Y-%m-%d") 
            if 'date_end' in vals: 
                date_end_new = datetime.datetime.strptime(vals['date_end'],"%Y-%m-%d")
                if date_end > date_end_new:
                    for emp_id in record['employee_ids']:
                        contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                        if contract_id:
                            contract_id=contract_id[0]
                            date_tmp = date_end_new + timedelta(days = 1)
                            movements = df_hr_contract.contract_payroll_mov_rank_dates(self,cr,uid,contract_id,str(date_tmp.date()),str(date_end.date()),context)
                            for mov_id in movements.keys():
                                attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',movements[mov_id][0]),('date','<=',movements[mov_id][1])])
                                dep_id = self.pool.get('df.hr.payroll.movement').read(cr,uid,mov_id,['dep_id'],context)['dep_id']
                                if dep_id:
                                    account_id = self.pool.get('hr.department').read(cr,uid,dep_id[0],['account_id'],context)['account_id']
                                    if account_id: 
                                        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':account_id[0]}, context=context)
                        
                        attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>',date_end_new.date()),('date','<=',date_end.date())])
                        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attend_ids,{'account_id': account_id if account_id else self.pool.get('hr.employee').browse(cr,uid,emp_id).department_id.account_id.id}, context=context)
                else:
                    attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','in',contract_ids),('employee_id','in',record['employee_ids']),('date','>',date_end.date()),('date','<=',date_end_new.date())])
                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attend_ids,{'account_id':account_id if account_id else record['account_id'][0]}, context=context)
              
            if 'employee_ids' in vals:
                employee_ids_old = record['employee_ids']
                employee_ids_new = vals['employee_ids'][0][2]
                setA = set(employee_ids_old)
                setB = set(employee_ids_new)
                setC = setA - setB
                emp_ids = [a for a in setC]
                for emp_id in emp_ids:
                    contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                    if contract_id:
                        contract_id=contract_id[0]
                        movements = df_hr_contract.contract_payroll_mov_rank_dates(self,cr,uid,contract_id,str(date_start.date()),str(date_end.date()),context)
                        for mov_id in movements.keys():
                            attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',movements[mov_id][0]),('date','<=',movements[mov_id][1])])
                            dep_id = self.pool.get('df.hr.payroll.movement').read(cr,uid,mov_id,['dep_id'],context)['dep_id']
                            if dep_id:
                                account_id = self.pool.get('hr.department').read(cr,uid,dep_id[0],['account_id'],context)['account_id']
                                if account_id: 
                                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':account_id[0]}, context=context)
                     
                setC = setB - setA
                emp_ids = [a for a in setC]
                for emp_id in emp_ids:
                    contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                    if contract_id:
                        contract_id=contract_id[0]
                        movements = df_hr_contract.contract_payroll_mov_rank_dates(self,cr,uid,contract_id,str(date_start.date()),str(date_end.date()),context)
                        for mov_id in movements.keys():
                            attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=',movements[mov_id][0]),('date','<=',movements[mov_id][1])])
                            dep_id = self.pool.get('df.hr.payroll.movement').read(cr,uid,mov_id,['dep_id'],context)['dep_id']
                            if dep_id:
                                account_id = self.pool.get('hr.department').read(cr,uid,dep_id[0],['account_id'],context)['account_id']
                                if account_id: 
                                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':account_id[0]}, context=context)
        return super(df_hr_timesheet_employee_account, self).write(cr, uid, ids,vals, context=context)
    
    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        reads = self.read(cr, uid, ids, ['employee_ids','date_start','date_end'])
        super(df_hr_timesheet_employee_account, self).unlink(cr, uid, ids, context=context)
        for read in reads:
            emp_list = read['employee_ids']
            date_start = read['date_start']
            date_end = read['date_end']
            if emp_list:
                for emp_id in emp_list:
                    contract_id = self.pool.get('hr.employee').read(cr,uid,emp_id,['contract_id'])['contract_id']
                    if contract_id:
                        contract_id=contract_id[0]
                        #attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=', movements[mov_id][0]date_start),('date','<=',date_end)])
                        movements = df_hr_contract.contract_payroll_mov_rank_dates(self,cr,uid,contract_id,date_start,date_end,context)
                        for mov_id in movements.keys():
                            attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',emp_id),('date','>=', movements[mov_id][0]),('date','<=',movements[mov_id][1])])
                            dep_id = self.pool.get('df.hr.payroll.movement').read(cr,uid,mov_id,['dep_id'],context)['dep_id']
                            if dep_id:
                               account_id = self.pool.get('hr.department').read(cr,uid,dep_id[0],['account_id'],context)['account_id']
                               if account_id: 
                                   self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':account_id[0]}, context=context)
                    status_changed = self.pool.get('hr.employee').read(cr,uid,emp_id,['status_changed'])['status_changed']
                    self.pool.get('hr.employee').write(cr,uid,[emp_id],{'status_changed': not status_changed}, context=context)
        return True
    
    def check_employees(self, cr, uid, ids, context=None):
        for obj in self.browse(cr,uid,ids):
           if not obj.employee_ids:
               return False
        return True
    
    def check_dates(self, cr, uid, ids, context=None):
        for obj in self.browse(cr,uid,ids):
           if obj.date_start and obj.date_end:
               date_start = datetime.datetime.strptime(obj.date_start,"%Y-%m-%d")
               date_end =  datetime.datetime.strptime(obj.date_end,"%Y-%m-%d")
               return True if date_start < date_end else False
        return True
   
    def check_overlapp(self, cr, uid, ids, context=None):
        main_obj = self.browse(cr,uid,ids[0])
        rel_ids = self.pool.get('df.hr.timesheet.employee.account').search(cr,uid,[('id','!=',ids[0])],context=context)
        if rel_ids:
            if main_obj.date_start and main_obj.date_end:
                date_start = datetime.datetime.strptime(main_obj.date_start,"%Y-%m-%d")
                date_end =  datetime.datetime.strptime(main_obj.date_end,"%Y-%m-%d")
                for obj in self.browse(cr,uid,rel_ids): 
                    if obj.date_start and obj.date_end:
                       start = datetime.datetime.strptime(obj.date_start,"%Y-%m-%d")
                       end =  datetime.datetime.strptime(obj.date_end,"%Y-%m-%d")
                       if (date_start >= start and  date_start <= end) or (date_end >= start and  date_end <= end) or\
                          (end >= date_start and  end <= date_end) or (start >= date_start and start <= date_end): 
                            reads_1 = self.read(cr, uid, ids[0], ['employee_ids'])
                            reads_2 = self.read(cr, uid, obj.id, ['employee_ids'])
                            setA = set(reads_1['employee_ids'])
                            setB = set(reads_2['employee_ids'])
                            setC = setA & setB
                            return False if setC else True
        return True 
                
    _constraints = [
        (check_employees, 'You must set at least one employee.', []),
        (check_dates, 'The start date must be lower than the end date.', []),
        (check_overlapp, 'There are employees who belongs to another cost center in the same rank of dates.\
                          The employee can not be in different cost center in a period of time.', []),
    ]
    
    def get_employee_account_date(self,cr, uid, contract_id, date, context=None):
        '''
           This function returns the cost center of the employee contract in a specific date
           :param contract_id: ID of the employee contract
           :param date: date
           :returns: the work center id
           :rtype: int
        '''
        
        account_id = None
        contract = self.pool.get('hr.contract').browse(cr, uid, contract_id) if contract_id else None
        if contract: 
            #Searching for a possible change of cost center     
            rel_ids = self.pool.get('df.hr.timesheet.employee.account').search(cr,uid,[('date_start','<=',date),('date_end','>=',date),('employee_ids','in',contract.employee_id.id)],context=context)
            if rel_ids:
                return self.pool.get('df.hr.timesheet.employee.account').browse(cr,uid,rel_ids[0]).account_id.id
            
            #Searching the last movement previous to date  
            cr.execute("select max(m.id) from df_hr_payroll_movement m \
                        where m.date <= %s and m.contract_id = %s",(str(date),str(contract_id),))
            mov_id = cr.fetchone()
            if mov_id:
                mov = self.pool.get('df.hr.payroll.movement').browse(cr,uid,mov_id[0])
                if mov and mov.dep_id and mov.dep_id.account_id:
                    account_id = mov.dep_id.account_id.id
        return account_id 
    
    def get_employee_account_rank_dates(self,cr, uid,contract_id, date_start,date_end, context=None):
        '''
           This function looking for the cost centers of the employee contract in a specific rank of dates
           :param contract_id: ID of the employee contract
           :param date_start: start date of the rank
           :param date_end: end date of the rank
           :returns: a list of work centers id
           :rtype: list
        '''
        
        date_start = datetime.datetime.strptime(date_start,'%Y-%m-%d')
        date_end = datetime.datetime.strptime(date_end,'%Y-%m-%d')
        account_ids = []
        account_id = self.get_employee_account_date(cr,uid,contract_id, str(date_start.date()))
        if account_id:
           account_ids.append(account_id)
        date_start = date_start + timedelta(days=1)    
        while date_start <= date_end:
            account_id_tmp = self.get_employee_account_date(cr,uid,contract_id, str(date_start.date()))
            if not account_ids and account_id_tmp:
                account_ids.append(account_id_tmp)
                account_id = account_id_tmp
            if account_id and account_id_tmp and account_id != account_id_tmp:
               account_ids.append(account_id_tmp)
               account_id = account_id_tmp
            date_start = date_start + timedelta(days=1)
        return account_ids
    
    def get_employee_account_rank_dates_dict(self,cr, uid,contract_id, date_start,date_end, context=None):
        '''
           This function looking for the cost centers and its rank dates of the employee contract in a specific rank of dates
           :param contract_id: ID of the employee contract
           :param date_start: start date of the rank
           :param date_end: end date of the rank
           :returns: a list of tuples of three positions (cost centers list,start date, end date)
           :rtype: list
        ''' 
        
        account_ids = self.get_employee_account_rank_dates(cr,uid,contract_id,date_start,date_end)
        result = [] 
        date_start = datetime.datetime.strptime(date_start,'%Y-%m-%d')
        date_end = datetime.datetime.strptime(date_end,'%Y-%m-%d')
        if len(account_ids) == 1:
            result.append((account_ids[0],date_start.date(), date_end.date()))
        else:
            date_tmp_star = date_start
            cont = 0
            while date_tmp_star <= date_end:
                account_id = self.get_employee_account_date(cr,uid,contract_id, str(date_tmp_star.date()))
                if account_id:  
                    account_id_tmp = account_id
                    while account_id == account_id_tmp and date_tmp_star <= date_end: 
                        date_tmp_star = date_tmp_star + timedelta(days=1)
                        account_id_tmp = self.get_employee_account_date(cr,uid,contract_id, str(date_tmp_star.date()))
                    if date_tmp_star != date_start:
                        date_tmp_star = date_tmp_star - timedelta(days=1)
                        result.append((account_ids[cont],date_start.date(),date_tmp_star.date()))
                        date_start = date_tmp_star + timedelta(days=1)
                    else:
                        result.append((account_ids[cont],date_start.date(), date_start.date()))
                        date_start = date_tmp_star
                    cont += 1     
                date_tmp_star = date_tmp_star + timedelta(days=1)
        return result   
 
df_hr_timesheet_employee_account()


class hr_department(osv.osv):
    _inherit = 'hr.department'
    _columns = {
        'account_id': fields.many2one('account.analytic.account', 'Cost Center'),
    }   
hr_department()

class hr_employee(osv.osv):
    _inherit = 'hr.employee'
    
    def _get_contract_employees(self, cr, uid, ids, context=None):
        emp_ids = []
        for read in self.read(cr, uid,ids,['employee_id']):
            emp_ids.append(read['employee_id'][0])
        return emp_ids
    
    def _get_account_employees(self, cr, uid, ids, context=None):
        emp_ids = []
        for read in self.pool.get('df.hr.timesheet.employee.account').read(cr, uid,ids,['employee_ids']):
            return read['employee_ids']
        return emp_ids
    
    def _get_cost_center(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            contract_id = self.browse(cr,uid,id).contract_id.id
            res[id] = self.pool.get('df.hr.timesheet.employee.account').get_employee_account_date(cr,uid,contract_id,time.strftime("%Y-%m-%d")) 
        return res
    
    _columns = {
         'account_id': fields.function(_get_cost_center, string='Cost Center', type='many2one', relation="account.analytic.account",
                                       store={
                                              'hr.contract': (_get_contract_employees, ['state', 'reference_contract'], 10),
                                              'df.hr.timesheet.employee.account': (_get_account_employees, ['account_id','date_start','date_end','employee_ids'], 10),
                                              'hr.employee': (lambda self, cr, uid, ids, c=None: ids, ['reference_contract_deleted','status_changed'], 10),
                                             }
                                      ),
    }  
hr_employee()


class df_hr_payroll_movement(osv.osv):
    _inherit = "df.hr.payroll.movement"
          
    def create(self, cr, uid, vals, context=None):
        id = super(df_hr_payroll_movement,self).create(cr, uid, vals, context)
        obj = self.browse(cr,uid,id)
        cr.execute("select max(m.id) from df_hr_payroll_movement m \
                    where m.id != %s and m.date <= %s and m.contract_id = %s",(str(id),str(vals['date']),str(vals['contract_id']),))
        mov_id = cr.fetchone()
        if mov_id:
            mov = self.pool.get('df.hr.payroll.movement').browse(cr,uid,mov_id[0])
            if mov and mov.dep_id and mov.dep_id.account_id:
                if obj.dep_id and obj.dep_id.account_id and obj.dep_id.account_id.id != mov.dep_id.account_id.id:  
                    rel_ids = self.pool.get('df.hr.timesheet.employee.account').search(cr,uid,[('date_start','<=',str(vals['date'])),('date_end','>=',str(vals['date'])),('employee_ids','in',vals['employee_id'])],context=context)
                    if not rel_ids:
                        attendance_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',vals['contract_id']),('employee_id','=',vals['employee_id']),('date','>=',vals['date'])])
                        if attendance_ids:
                            self.pool.get('df.hr.timesheet.attendance').write(cr,uid,attendance_ids,{'account_id':obj.dep_id.account_id.id}, context=context)
        return id
    
df_hr_payroll_movement()



