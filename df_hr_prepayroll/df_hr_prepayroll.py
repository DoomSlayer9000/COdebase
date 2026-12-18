#-*- coding:utf-8 -*-
'''
Created on 11/07/2012

@author: Desoft Hlg
'''

from osv import fields, osv

import time
import netsvc
from datetime import datetime, timedelta
from dateutil import relativedelta
from tools.translate import _
from df_hr import *
from df_hr_timesheet import *
#import addons
import pooler
import math

class df_hr_payroll_movement_wzd(osv.osv_memory):
    """
        Wizard for saving data of payroll movements of Desofts inherited for extension.
    """
    _inherit = 'df.hr.payroll.movement.wzd'

    def approved_payroll_movement(self, cr, uid,ids, context=None):
        """
           When the employee not it contracts to start-up of the period,
           adds the NC incidence ( not contracted ) from start-up of period
           to date of start-up of the contract, when the movement of list is carried out.

           :param self: the self object of class Python,
           :param cr: the current row, from the database cursor,
           :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
           :param ids: ids that referenced in the view.
           :param context: additional data from the view.

           :return: Result of the execution of the huge method.
        """
        obj = self.browse(cr,uid,ids[0])
        code = obj.employee_id.code
        result = super(df_hr_payroll_movement_wzd,self).approved_payroll_movement(cr,uid,ids,context=context)
        self.pool.get('hr.employee').write(cr,uid,[obj.employee_id.id ],{'code':code}, context=context)
        period = self.pool.get('df.hr.pay.period').search(cr,uid,[('state','=','opened')],context=context)
        if period:
            period = self.pool.get('df.hr.pay.period').browse(cr,uid,period[0],context=context)
            if not context:
                context={}
            context.update({'reason_nc':True})
            reason_id = self.pool.get('hr.action.reason').search(cr,uid,[('code','=','NC')],context=context)
            if reason_id:
                if obj.type_id.code == '1' and period.start_date < obj.contract_id.date_start:
                    start_date=datetime.strptime(period.start_date,"%Y-%m-%d")
                    end_date=datetime.strptime(obj.contract_id.date_start,"%Y-%m-%d")
                    while start_date < end_date:
                        attendance_id = self.pool.get('df.hr.timesheet.attendance').create(cr,uid,{
                                                                                       'employee_id': obj.employee_id.id,
                                                                                       'contract_id': obj.contract_id.id,
                                                                                       'account_id': obj.dep_id.account_id.id,
                                                                                       'date': start_date.strftime("%Y-%m-%d"),
                                                                                       'processed': True},
                                                                                        context=context)
                        worked_time = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,attendance_id,['worked_time'])['worked_time']
                        self.pool.get('df.hr.timesheet.incidence').create(cr,uid,{'employee_id': obj.employee_id.id,
                                                                                  'contract_id': obj.contract_id.id,
                                                                                  'attendance_id': attendance_id,
                                                                                  'date': start_date.strftime("%Y-%m-%d"),
                                                                                  'reason_id': reason_id[0],
                                                                                  'quantity_hour': worked_time},
                                                                                   context)
                        start_date+=timedelta(days=1)
                elif obj.type_id.code == '2' and period.end_date >= obj.date:
                    start_date=datetime.strptime(obj.date,"%Y-%m-%d")
                    end_date=datetime.strptime(period.end_date,"%Y-%m-%d")
                    while start_date <= end_date:
                        attendance_id = self.pool.get('df.hr.timesheet.attendance').create(cr,uid,{
                                                                                       'employee_id': obj.employee_id.id,
                                                                                       'contract_id': obj.contract_id.id,
                                                                                       'account_id': obj.dep_id.account_id.id,
                                                                                       'date': start_date.strftime("%Y-%m-%d"),
                                                                                       'processed': True},
                                                                                        context=context)
                        worked_time = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,attendance_id,['worked_time'])['worked_time']
                        self.pool.get('df.hr.timesheet.incidence').create(cr,uid,{'employee_id': obj.employee_id.id,
                                                                                  'contract_id': obj.contract_id.id,
                                                                                  'attendance_id': attendance_id,
                                                                                  'date': start_date.strftime("%Y-%m-%d"),
                                                                                  'reason_id': reason_id[0],
                                                                                  'quantity_hour': worked_time},
                                                                                   context)
                        start_date+=timedelta(days=1)
        return result

df_hr_payroll_movement_wzd()

class df_hr_pay_period(osv.osv):
    """
      Solution of Desoft to manage the periods of payment carrying out the closing of the prepayroll
    """
    _name = 'df.hr.pay.period'
    _description = 'Pay period'
    _order = 'start_date desc'

    def _name_get(self, cr, uid, ids, name, args, context=None):
        if not ids:
            return {}
        reads = self.read(cr, uid, ids, ['start_date', 'end_date'], context=context)
        res = {}
        for record in reads:
            name = ''
            start_date = datetime.strptime(record['start_date'],"%Y-%m-%d")
            day=str(start_date.day)
            if start_date.day < 10:
                day = '0'+day
            month= str(start_date.month)
            if start_date.month < 10:
                month = '0'+month
            name = day +'/'+month+'/'+ str(start_date.year) + ' - '
            end_date = datetime.strptime(record['end_date'],"%Y-%m-%d")
            day=str(end_date.day)
            if end_date.day < 10:
                day = '0'+day
            month= str(end_date.month)
            if end_date.month < 10:
                month = '0'+month
            name = name + day +'/'+month+'/'+ str(end_date.year)
            res[record['id']]= name
        return res

    _columns = {
        'name': fields.function(_name_get,type='char',string='Name', size=64),
        'start_date': fields.date('Date From', required=True),
        'end_date': fields.date('Date To', required=True),
        'state': fields.selection([('opened', 'Opened'),('calculated','Calculated'),('closed', 'Closed')],'State'),

    }

    _defaults = {
                 'state':'opened'
                 }

    def calculate(self, cr, uid, ids, context=None):
        """
            Update the state of the current period to calculated and updates the state of the prepayrolls
            for that period that still are in state created to cancelled.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True.

            :raise: osv.except_osv() You can't generate the pay slips, there are still contracts to which it has not been calculated prepayroll.

        """
        prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0]),('state','=','approved')],context=context)
        employees = []
        for prepayroll in self.pool.get('df.hr.prepayroll').browse(cr,uid,prepayroll_ids,context=context):
            for employee in prepayroll.employee_payslip_worked_days_ids:
                employees.append(employee.employee_id.id)
        if not context:
            context = {}
        context['all']=True
        start_date = self.read(cr,uid,ids[0],['start_date'])['start_date']
        end_date = self.read(cr,uid,ids[0],['end_date'])['end_date']
        for employee_id in self.pool.get('hr.employee').search(cr,uid,[('id','not in',employees),'|',('active','=',False),('active','=',True)],context=context):
            if self.pool.get('hr.employee')._all_contracts_in_period( cr, uid, employee_id,start_date,end_date):
                raise osv.except_osv(_('Error'), _("You can't generate the pay slips, there are still contracts to which it has not been calculated prepayroll."))

        self.write(cr,uid,ids,{'state':'calculated'},context)

        prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0]),('state','=','created')])
        if prepayroll_ids:
            wf_service = netsvc.LocalService("workflow")
            for prepayroll_id in prepayroll_ids:
                wf_service.trg_validate(uid, 'df.hr.prepayroll', prepayroll_id, 'cancel', cr)

        return True

    def open(self, cr, uid, ids, context=None):
        """
            Update the state of the current period to opened and updates the state of the prepayrolls
            for that period that are in state canceled to create.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True.

        """
        self.write(cr,uid,ids,{'state':'opened'},context)

        prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0]),('state','=','canceled')])
        if prepayroll_ids:
            wf_service = netsvc.LocalService("workflow")
            for prepayroll_id in prepayroll_ids:
                wf_service.trg_validate(uid, 'df.hr.prepayroll', prepayroll_id, 'create', cr)

        return True

    def close_and_new(self, cr, uid, ids, context=None):
        """
            Update the state of the current period and of the passed prepayrolls of that period to closed
            as well as the state of the prepayrolls for that period that are in state created to cancelled.
            Create the new period of payment according to the frequency of payment of the company.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True.

            :raise: osv.except_osv() You can't close the pay period, there are still contracts to which it has not been calculated prepayroll.

        """
        prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0]),('state','=','approved')],context=context)
        employees = []
        for prepayroll in self.pool.get('df.hr.prepayroll').browse(cr,uid,prepayroll_ids,context=context):
            for employee in prepayroll.employee_payslip_worked_days_ids:
                employees.append(employee.employee_id.id)
                if employee.employee_id.status in ['not_hired','in_hiring'] or employee.employee_id.active == False:
                    self.pool.get('hr.employee').write(cr,uid,employees,{'code':''}, context=context)
        if not context:
            context = {}
        context['all']=True
        start_date = self.read(cr,uid,ids[0],['start_date'])['start_date']
        end_date = self.read(cr,uid,ids[0],['end_date'])['end_date']
        for employee_id in self.pool.get('hr.employee').search(cr,uid,[('id','not in',employees),'|',('active','=',False),('active','=',True)],context=context):
            if self.pool.get('hr.employee')._all_contracts_in_period( cr, uid, employee_id,start_date,end_date):
                raise osv.except_osv(_('Error'), _("You can't close the pay period, there are still contracts to which it has not been calculated prepayroll."))

        self.write(cr,uid,ids,{'state':'closed'},context)
        if prepayroll_ids:
            wf_service = netsvc.LocalService("workflow")
            for prepayroll_id in prepayroll_ids:
                wf_service.trg_validate(uid, 'df.hr.prepayroll', prepayroll_id, 'close', cr)
        prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0]),('state','=','created')])
        if prepayroll_ids:
            wf_service = netsvc.LocalService("workflow")
            for prepayroll_id in prepayroll_ids:
                wf_service.trg_validate(uid, 'df.hr.prepayroll', prepayroll_id, 'cancel', cr)

        start_date = datetime.strptime(start_date,"%Y-%m-%d")
        end_date = datetime.strptime(end_date,"%Y-%m-%d")
        company_id = self.pool.get('res.users')._get_company(cr, uid)
        schedule_pay = self.pool.get('res.company').read(cr, uid, company_id, ['schedule_pay'])['schedule_pay']
        if schedule_pay:
            if schedule_pay == 'monthly':
                start_date = end_date + relativedelta.relativedelta(days= +1)
                end_date += relativedelta.relativedelta(months= +2, day=1, days= -1)
                if end_date.month > start_date.month or end_date.year > start_date.year:
                    end_date = end_date + relativedelta.relativedelta(day=1,days= -1)
            elif schedule_pay == 'biweekly':
                start_date = end_date + relativedelta.relativedelta(days= +1)
                end_date = start_date + relativedelta.relativedelta(days= +14)
                if end_date.month > start_date.month or end_date.year > start_date.year:
                    end_date = end_date + relativedelta.relativedelta(day=1,days= -1)
                else:
                    temp_date = end_date + relativedelta.relativedelta(days= +2)
                    if temp_date.month > start_date.month or temp_date.year > start_date.year:
                        end_date = temp_date + relativedelta.relativedelta(day=1,days= -1)
            elif schedule_pay == 'weekly':
                start_date = end_date + relativedelta.relativedelta(days= +1)
                end_date = start_date + relativedelta.relativedelta(days= +6)
                if end_date.month > start_date.month or end_date.year > start_date.year:
                    end_date = end_date + relativedelta.relativedelta(day=1,days= -1)
                else:
                    temp_date = end_date + relativedelta.relativedelta(days= +4)
                    if temp_date.month > start_date.month or temp_date.year > start_date.year:
                        end_date = temp_date + relativedelta.relativedelta(day=1,days= -1)
            elif schedule_pay == 'daily':
                end_date = start_date = end_date + relativedelta.relativedelta(days= +1)
            start_date = time.strftime("%Y-%m-%d",(start_date.year,start_date.month,start_date.day,0,0,0,0,0,0))
            end_date = time.strftime("%Y-%m-%d",(end_date.year,end_date.month,end_date.day,0,0,0,0,0,0))
            self.create(cr,uid,{'start_date':start_date,'end_date':end_date},context)

        return True

    def write(self, cr, uid, ids, vals,context=None):
        if 'state' in vals and vals['state'] == 'closed':
            prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0])])
            if not prepayroll_ids:
               raise osv.except_osv(_('Error'), _("You can not close this period because it hasn't been used in a prepayroll closure!"))
            #Checking the subsidiary
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]):
                obj_sub_ledger_emp_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('holidays_to_be_payed','=',True)])
                contract_ids  = []
                subsidiary_ids = []
                for record in self.pool.get('df.hr.holidays.subsidiary.ledger.employee').read(cr,uid,obj_sub_ledger_emp_ids,['contract_id']):
                    contract_ids.append(record['contract_id'][0])
                    subsidiary_ids.append(record['id'])
                    if not self.pool.get('hr.payslip.worked_days').search(cr,uid,[('contract_id','=',record['contract_id'][0]),('employee_payslip_worked_days_id.prepayroll_id.pay_period_id','=',ids[0])]):
                        raise osv.except_osv(_('Error'), _("You can not close this period because there are employees with accumulated vacations to be payed!"))

                start_date = self.read(cr,uid,ids[0],['start_date'])['start_date']
                end_date = self.read(cr,uid,ids[0],['end_date'])['end_date']

                if contract_ids:
                    cr.execute("select max(m.id) from df_hr_payroll_movement m \
                                where m.date between %s and %s and \
                                m.contract_id not in %s group by m.contract_id",(start_date,end_date,tuple(contract_ids)))
                    if cr.fetchone():
                        cr.execute("select m.contract_id from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                                    where m.type_id = t.id and t.code ='2' and m.date between %s and %s and \
                                    m.contract_id not in %s and m.id in (select max(m.id) from df_hr_payroll_movement m \
                                    where m.date between %s and %s and \
                                    m.contract_id not in %s group by m.contract_id)",(start_date,end_date,tuple(contract_ids),start_date,end_date,tuple(contract_ids)))
                        r = cr.fetchall()
                        if r:
                            for record in r:
                                sub_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('contract_id','=',r[0]),('payed_done','=',False)])
                                if sub_ids:
                                    subsidiary_ids += sub_ids
                                    res = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')._function_get_total_days_months(cr, uid, sub_ids)
                                    if res[sub_ids[0]] != 0.0:
                                        raise osv.except_osv(_('Error'), _("You can not close this period because there are employees with their contracts closed and they have accumulated vacations not payed!"))
                else:
                    cr.execute("select max(m.id) from df_hr_payroll_movement m \
                                where m.date between %s and %s group by m.contract_id",(start_date,end_date,))
                    if cr.fetchone():
                        cr.execute("select m.contract_id from df_hr_payroll_movement m, df_hr_classifier_payroll_movement_type t \
                                    where m.type_id = t.id and t.code ='2' and m.date between %s and %s and \
                                    m.id in (select max(m.id) from df_hr_payroll_movement m \
                                    where m.date between %s and %s group by m.contract_id)",(start_date,end_date,start_date,end_date,))
                        r = cr.fetchall()
                        if r:
                            for record in r:
                                sub_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('contract_id','=',r[0]),('payed_done','=',False)])
                                if sub_ids:
                                    subsidiary_ids += sub_ids
                                    res = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')._function_get_total_days_months(cr, uid, sub_ids)
                                    if res[sub_ids[0]] != 0.0:
                                        raise osv.except_osv(_('Error'), _("You can not close this period because there are employees with their contracts closed and they have accumulated vacations not payed!"))
                self.pool.get('df.hr.holidays.subsidiary.ledger.employee').write(cr,uid,subsidiary_ids,{'holidays_to_be_payed':False,'payed_done':True})

        if 'start_date' in vals or 'end_date' in vals:
            prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',ids[0]),('state','!=','canceled')])
            if prepayroll_ids:
               raise osv.except_osv(_('Error'), _('You can not modify this pay period because had been used in a prepayroll!'))
        return super(df_hr_pay_period, self).write(cr, uid, ids, vals,context=context)

    def unlink(self, cr, uid, ids, context=None):
        prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','in',ids),('state','!=','canceled')])
        if prepayroll_ids:
                raise osv.except_osv(_('Error'), _('You can not delete this pay period because had been used in a prepayroll!'))
        return super(df_hr_pay_period, self).unlink(cr, uid, ids,context=context)

    def _check_period(self, cr, uid, ids, context=None):
        """
            It verifies that find more than a period of open payment.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

        """
        if self.search(cr, uid, [('id','!=',ids[0]),('state','!=','closed')]):
            return False
        return True

    def _check_same_period(self, cr, uid, ids, context=None):
        """
            It verifies that find more than a period in the same rank of dates.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

        """
        period = self.browse(cr, uid, ids[0],context=context)
        if self.search(cr, uid, [('id','!=',ids[0]),('start_date','=',period.start_date),('end_date','=',period.end_date)],context=context):
            return False
        return True

    def _check_days_period(self, cr, uid, ids, context=None):
        """
            It verifies that the quantity of days of the period is equal to the understanded days
            in the frequency of payment of the company.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

        """
        schedule_pay = self.pool.get('res.users').browse(cr, uid, uid).company_id.schedule_pay
        read = self.read(cr,uid,ids[0],['start_date','end_date','state'])
        if read['state'] == 'opened':
            start_date = datetime.strptime(read['start_date'],"%Y-%m-%d")
            end_date = datetime.strptime(read['end_date'],"%Y-%m-%d")
            diff = end_date - start_date
            if schedule_pay == 'daily':
                if diff.days != 0:
                    return False
            elif schedule_pay == 'weekly':
                if start_date.day == 22:
                    if diff.days < 6:
                        return False
                elif diff.days != 6:
                    return False
            elif schedule_pay == 'biweekly':
                if start_date.month == 2 and start_date.day == 16:
                    if diff.days != 12 and diff.days != 13:
                        return False
                elif start_date.day == 16:
                    if diff.days != 14 and diff.days != 15:
                        return False
                elif diff.days != 14:
                    return False
            else:
                if start_date.month == 2 and (diff.days != 27 and diff.days != 28):
                   return False
                elif start_date.month in [1,3,5,7,8,10,12] and diff.days != 30:
                    return False
                elif start_date.month in [4,6,9,11] and diff.days != 29:
                    return False
        return True

    _constraints = [
                     (_check_period, "You can't have more than one pay period without close.", []),
                     (_check_same_period, "You can't have more than one pay period per date range.", []),
                     (_check_days_period, "The amount of days of the period is different of the schedule pay of the company!", [])
                   ]

df_hr_pay_period()

def generate_current_period_pay(self, cr, uid, context=None):
      """
          Generate the first period of payment when installing the module of prepayroll.

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param context: additional data from the view.

         :return: ID of the model.
      """
      today = datetime.today()
      pay_ids = self.pool.get('df.hr.pay.period').search(cr,uid,[('start_date','<=',str(today))],context = None)
      if not pay_ids:
          company_id = self.pool.get('res.users')._get_company(cr, uid)
          schedule_pay = self.pool.get('res.company').read(cr, uid, company_id, ['schedule_pay'])['schedule_pay']
          if schedule_pay:
              start_date = None
              end_date = None
              if schedule_pay == 'monthly':
                  start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-01',"%Y-%m-%d").date()
                  end_date = datetime.strptime(str(today.year)+'-'+str(today.month +1)+'-01',"%Y-%m-%d").date()
                  end_date += timedelta(days=-1)
              elif schedule_pay == 'biweekly':
                  start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-01',"%Y-%m-%d").date()
                  end_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-15',"%Y-%m-%d").date()
                  if today.day > 15:
                      start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-16',"%Y-%m-%d").date()
                      end_date = datetime.strptime(str(today.year)+'-'+str(today.month +1)+'-01',"%Y-%m-%d").date()
                      end_date += timedelta(days=-1)
              elif schedule_pay == 'weekly':
                  start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-01',"%Y-%m-%d").date()
                  end_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-07',"%Y-%m-%d").date()
                  if today.day >= 8 and today.day <= 14:
                      start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-08',"%Y-%m-%d").date()
                      end_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-14',"%Y-%m-%d").date()
                  elif today.day >= 15 and today.day <= 21:
                      start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-15',"%Y-%m-%d").date()
                      end_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-21',"%Y-%m-%d").date()
                  else:
                      start_date = datetime.strptime(str(today.year)+'-'+str(today.month)+'-22',"%Y-%m-%d").date()
                      end_date = datetime.strptime(str(today.year)+'-'+str(today.month +1)+'-01',"%Y-%m-%d").date()
                      end_date += timedelta(days=-1)
              elif schedule_pay == 'daily':
                  end_date = start_date = today
              return self.pool.get('df.hr.pay.period').create(cr,uid,{'start_date':start_date,'end_date':end_date},context = None)

class res_users(osv.osv):
    """
        Class res_users of Desofts that he inherits for extension of the class OpenERP's res_users.
    """
    _inherit = "res.users"

    def authenticate(self, db, login, password, user_agent_env):
        uid = super(res_users,self).authenticate(db,login,password,user_agent_env)
        if uid:
            #Checking period of pay
            cr = pooler.get_db(db).cursor()
            if self.pool.get('res.users').current_user_belong_to_group(cr, uid,['base.group_hr_user','base.group_hr_manager']):
                 generate_current_period_pay(self,cr,uid,context = {})
                 cr.commit()
            cr.close()
        return uid

res_users()

class df_hr_employee_payslip_worked_days(osv.osv):
    """
        Solution of Desoft to manage the worked time for employee to report in the prepayroll.
    """
    _name = 'df.hr.employee.payslip.worked.days'
    _description = 'Employee worked time in prepayroll'
    _rec_name = 'employee_id'

    _columns = {
        'name': fields.char('Name', size=64),
        'prepayroll_id': fields.many2one('df.hr.prepayroll','Prepayroll',ondelete='cascade'),
        'employee_id': fields.many2one('hr.employee','Employee'),
        'employee_code_id': fields.related('employee_id','code', type='char', string='Code'),
        'employee_ci_id': fields.related('employee_id','identification_id',type='char', string='CI'),
        'payslip_worked_days_ids': fields.one2many('hr.payslip.worked_days','employee_payslip_worked_days_id','Employee worked time'),
        'number_of_days': fields.integer('Number of Days'),
        'number_of_hours': fields.float('Number of Hours'),
        'not_worked_hours': fields.float('Not Worked Hours'),
        'unpunctualitys_hours': fields.float('Unpunctualitys Hours'),
        'extra_hours': fields.float('Extra hours'),

        'license': fields.float('License Time'),
        'resolution': fields.float('Resolution Time'),
        'holiday_days': fields.float('Holiday Days'),

        'cm_common_hospital': fields.float('Days for common disease(accident) at hospital 50%'),
        'cm_common_house': fields.float('Days for common disease(accident) at home 60%'),
        'cm_prof_hospital': fields.float('Days for professional disease(accident work) at hospital 70%'),
        'cm_prof_house': fields.float('Days for professional disease(accident work) at home 80%'),
        'medical_certificate': fields.float('T. Medic. Certif'),
        'saturday_70': fields.float('Sat at 70%'),
        'interruptions': fields.float('Interruptions'),

        'other_time_to_pay':fields.float('Other time to be pay'),

        'nocturnal_hours8':fields.float('Night work hours $0.08'),
        'nocturnal_hours16':fields.float('Night work hours $0.16')
    }

    def fields_view_get(self, cr, uid,view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type=='form' or view_type=='tree' :
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['pay_extra_hours','pay_nocturnity'])
            context['pay_extra_hours'] = read['pay_extra_hours']
            context['pay_nocturnity'] = read['pay_nocturnity']
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
                context['show_subsidy'] = True
            else:
                context['show_subsidy'] = False
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]):
                context['show_holidays'] = True
            else:
                context['show_holidays'] = False
        result = super(df_hr_employee_payslip_worked_days, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        return result

    def _check_employee_prepayroll(self, cr, uid, ids, context=None):
        """
            It verifies that they do not exist two prepayroll in the same period of payment
            with the same employees.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

        """
        prepayroll_id = self.read(cr, uid,ids[0],['prepayroll_id'])['prepayroll_id']
        if prepayroll_id:
            prepayroll_id = self.pool.get('df.hr.prepayroll').browse(cr,uid,prepayroll_id[0])
            employee_prepayroll = self.browse(cr,uid,ids[0])
            if self.search(cr,uid,[('prepayroll_id','!=',prepayroll_id.id),('employee_id','=',employee_prepayroll.employee_id.id),
                                   ('prepayroll_id.pay_period_id.id','=',prepayroll_id.pay_period_id.id),
                                   ('prepayroll_id.state','!=','canceled')]):
                return False
        return True

    _constraints = [
                     (_check_employee_prepayroll, "There is prepayroll in this pay period with some of the selected employees.", []),
                   ]

df_hr_employee_payslip_worked_days()

class df_hr_prepayroll(osv.osv):
    """
        Solution of Desoft to administer the model of the closing of prepayroll
    """
    _name = 'df.hr.prepayroll'
    _description = 'Prepayroll'
    _order = 'name desc'

    _columns = {
        'name': fields.integer('Code', size=64),
        'pay_period_id': fields.many2one('df.hr.pay.period','Pay period',ondelete="cascade"),
        'select_adjusted_values':fields.boolean('Select Adjusted Values'),
        'include_extra_hours':fields.boolean('Include Extra Hours'),
        'unpunctualitys':fields.boolean('Include unpunctualitys', required=False),
        'company_id':fields.many2one('res.company', 'Company'),
        'employee_payslip_worked_days_ids': fields.one2many('df.hr.employee.payslip.worked.days','prepayroll_id','Worked time per employee'),
        'department_ids': fields.many2many('hr.department','df_hr_prepayroll_department','prepayroll_id','department_id','Departments'),
        'state': fields.selection([('created', 'Created'),('canceled', 'Canceled'),('approved', 'Approved'),('closed', 'Closed')],'State')
    }

    _defaults = {
                 'state':'created'
                 }

    def _check_unique_name(self, cr, uid, ids, context=None):
        """
            It verifies that the name is unique

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

            """
        local = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('name', '=', local.name), ('id', '!=',
                    local.id)], context=None, count=True)
        return count == 0

    _constraints = [
                    (_check_unique_name, 'The code must be unique!',[])
                    ]

    def write(self, cr, uid, ids, vals,context=None):
        if 'state' in vals:
            prepayroll = self.browse(cr, uid, ids[0], context=context)
            if vals['state'] == 'canceled':
                if prepayroll.state == 'approved' and prepayroll.pay_period_id.state == 'calculated':
                    raise osv.except_osv(_('Error'), _('You can not cancel a prepayroll calculated in payroll!'))
            elif vals['state'] == 'approved':
                if prepayroll.pay_period_id.state == 'calculated':
                    raise osv.except_osv(_('Error'), _('You can not approve the prepayroll because the pay slips was generated in payroll for this pay period!'))
        return super(df_hr_prepayroll, self).write(cr, uid, ids, vals,context=context)

    def unlink(self, cr, uid, ids, context=None):
        for record in self.browse(cr, uid, ids, context=context):
            if record.state == 'closed':
                raise osv.except_osv(_('Error'), _('You can not delete a prepayroll in closed state!'))
            if record.state == 'approved':
                raise osv.except_osv(_('Error'), _('You can not delete a prepayroll in approved state!'))
        return super(df_hr_prepayroll, self).unlink(cr, uid, ids,context=context)

    def prepayroll_print(self, cr, uid, ids, context=None):
        """
            Configure the action of the report to impress the prepayroll

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: Action of the report
        """
        if context is None:
            context = {}
        report = {
            'type': 'ir.actions.report.xml',
            'report_name': 'Prepayroll report',
            'datas': {
                    'model':'df.hr.prepayroll',
                    'id': ids and ids[0] or False,
                    'ids': ids and ids or []
                },
            #'report_rml':addons.get_module_path("df_hr_prepayroll")+'/report/df_hr_prepayroll_report.rml',
            'report_rml': 'addons/df_hr_prepayroll/report/df_hr_prepayroll_report.rml',
            'context' : context,
            'nodestroy':True,
            }

        return report

    def fields_view_get(self, cr, uid,view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type=='form' or view_type=='tree' :
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['pay_extra_hours','pay_nocturnity'])
            context['pay_extra_hours'] = read['pay_extra_hours']
            context['pay_nocturnity'] = read['pay_nocturnity']
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
                context['show_subsidy'] = True
            else:
                context['show_subsidy'] = False
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]):
                context['show_holidays'] = True
            else:
                context['show_holidays'] = False
        result = super(df_hr_prepayroll, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        return result

    def calculate(self, cr, uid,ids, context=None):
        """
            Offer to execute the closing of the prepayroll in the selected period for the chosen employees

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True

            :raise: osv.except_osv() There are not employees who belongs to the selected departments.

        """
        if context is None:
            context = {}

        obj = self.browse(cr, uid, ids, context=context)[0]

        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')

        employee_ids = []
        employee_payslip_worked_days_ids = []
        for employee in obj.employee_payslip_worked_days_ids:
            employee_ids.append(employee.employee_id.id)
            employee_payslip_worked_days_ids.append(employee.id)

        obj_emp_payslip.unlink(cr,uid,employee_payslip_worked_days_ids,context)

        if employee_ids:

            department_ids = []
            for dep in obj.department_ids:
                department_ids.append(dep.id)

            employee_prepayrolls = calculate_prepayroll(self, cr, uid, employee_ids, obj.pay_period_id.id, obj.select_adjusted_values, obj.unpunctualitys, obj.include_extra_hours, context)
            if employee_prepayrolls:
                for employee_prepayroll in employee_prepayrolls:
                    obj_emp_payslip.write(cr,uid,employee_prepayroll,{'prepayroll_id':obj.id},context)
        else:
            raise osv.except_osv(_("Error"),_("There are not employees who belongs to the selected departments!"))
        return True

df_hr_prepayroll()

class hr_payslip_worked_days(osv.osv):
    """
        Class Payslip Worked Days of Desofts that he inherits for extension of the class Payslip Worked Days of OpenERP
        and administer all the information of the worked time for a closing of prepayroll.
    """
    _inherit = 'hr.payslip.worked_days'

    _columns = {

        'employee_payslip_worked_days_id': fields.many2one('df.hr.employee.payslip.worked.days','Employee worked time in prepayroll',ondelete='cascade'),
        'contract_id': fields.many2one('hr.contract', 'Contract', help="The contract for which applied this input",ondelete="cascade"),
        'payroll_mov_id': fields.many2one('df.hr.payroll.movement', 'Payroll Movement', ondelete="cascade"),
        'cost_center_id': fields.many2one('account.analytic.account', 'Cost Center'),
        'payslip_id': fields.many2one('hr.payslip', 'Pay Slip'),
        'name': fields.char('Description', size=256),
        'sequence': fields.integer('Sequence'),
        'number_of_days': fields.integer('Number of Days'),
        'code':fields.char('Reference', size=64),
        'occupational_cat_name': fields.related('contract_id', 'occupational_cat_id', 'name', type='char', string="Occupational Category", readonly=True),
        'department_id': fields.related('contract_id','department_id', type='many2one', relation='hr.department', string='Department', readonly=True,store=True),
        'not_worked_hours': fields.float('Not Worked Hours'),
        'unpunctualitys_hours': fields.float('Unpunctualitys Hours'),
        'extra_hours': fields.float('Extra hours'),

        'license': fields.float('License Time'),
        'resolution': fields.float('Resolution Time'),
        'holiday_days': fields.float('Holiday Days'),

        'cm_common_hospital': fields.float('Days for common disease(accident) at hospital 50%'),
        'cm_common_house': fields.float('Days for common disease(accident) at home 60%'),
        'cm_prof_hospital': fields.float('Days for professional disease(accident work) at hospital 70%'),
        'cm_prof_house': fields.float('Days for professional disease(accident work) at home 80%'),
        'medical_certificate': fields.float('T. Medic. Certif'),
        'saturday_70': fields.float('Sat at 70%'),
        'interruptions': fields.float('Interruptions'),

        'other_amount_to_pay':fields.float('Other amount to be pay'), #Otro importe a pagar cogerlo de  df.hr.prepayroll.reclamation.amount
        'other_amount_to_discount':fields.float('Other amount to discount'), #Otro importe a descontar cogerlo de df.hr.prepayroll.reclamation.amount

        'other_time_to_pay':fields.float('Other time to be pay'), #Otro tiempo a pagar cogerlo de  df.hr.prepayroll.reclamation.time
        'other_time_to_discount':fields.float('Other time to discount'), #Otro tiempo a descontar cogerlo de  df.hr.prepayroll.reclamation.time

        'nocturnal_hours8':fields.float('Night work hours $0.08'),
        'nocturnal_hours16':fields.float('Night work hours $0.16'),

        'other_reason_to_pay_ids': fields.one2many('df.hr.prepayroll.other.incidence.to.be.pay', 'prepayroll_id','Other incidences to be pay'),
    }

    def fields_view_get(self, cr, uid,view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type=='form' or view_type=='tree' :
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['pay_extra_hours','pay_nocturnity'])
            context['pay_extra_hours'] = read['pay_extra_hours']
            context['pay_nocturnity'] = read['pay_nocturnity']
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
                context['show_subsidy'] = True
            else:
                context['show_subsidy'] = False
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]):
                context['show_holidays'] = True
            else:
                context['show_holidays'] = False
        result = super(hr_payslip_worked_days, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        return result

    _defaults = {
        'license':0.0,
        'resolution':0.0,
        'holiday_days':0.0,
        'cm_common_hospital':0.0,
        'cm_common_house':0.0,
        'cm_prof_house':0.0,
    }

hr_payslip_worked_days()

class df_hr_prepayroll_other_incidence_to_be_pay(osv.osv):
    """
        Desoft's solution to manage other incidences to be pay
    """
    _name = 'df.hr.prepayroll.other.incidence.to.be.pay'
    _description = 'Other incidences to be pay'
    _rec_name = 'reason_id'
    _columns = {
        'reason_id':fields.many2one('hr.action.reason', 'Reason', required=True),
        'hours':fields.float('Hours', required=True),
        'prepayroll_id':fields.many2one('hr.payslip.worked_days', 'Prepayroll',ondelete='cascade'),
    }

df_hr_prepayroll_other_incidence_to_be_pay()

class hr_contract(osv.osv):
    """
        Class Contract of Desofts that he inherits for extension of the class OpenERP's Contract
        and add the fields struct_id, payment_method and schedule_pay to this.
    """
    _inherit = 'hr.contract'
    _columns = {
         'struct_id': fields.many2one('hr.payroll.structure', 'Method pay'),
         'payment_method': fields.related('struct_id','payment_method', string='Payment method', type="char"),
         'schedule_pay': fields.related('employee_id','company_id','schedule_pay',  type='selection',selection = df_hr_contract.SCHEDULE_PAY, string="Scheduled Pay", readonly=True,store=True),
    }

    def _get_default_struct_id(self, cr, uid, context=None):
         """
            Return the value by default to the field struct_id.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param context: additional data from the view.

            :return:
                * The first element of the ids list of the model hr.payroll.structure
            """
         ids = self.pool.get('hr.payroll.structure').search(cr, uid, [('name', '=', 'Sueldista')])
         return ids[0] if ids else None

    def _get_default_schedule_pay(self, cr, uid, context=None):
         """
            Return the value by default to the field schedule_pay.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param context: additional data from the view.

            :return:
                *  Value by default to the field schedule_pay
            """
         id = self.pool.get('res.users').browse(cr,uid,uid).company_id.id
         cr.execute("select c.schedule_pay from res_company c where c.id = %s" % (str(id),))
         return cr.fetchall()[0][0]

    _defaults = {
         'struct_id':_get_default_struct_id,
         'schedule_pay':_get_default_schedule_pay,
    }

    def create(self, cr, uid, values, context=None):
        pay_period = self.pool.get('df.hr.pay.period').search(cr,uid,[('start_date','<=',values['date_start']),('end_date','>=',values['date_start'])],context=context)
        if not pay_period:
            raise osv.except_osv(_("Error"),_("There is not a period pay created on the date start of the contract."))
        else:
            state = self.pool.get('df.hr.pay.period').browse(cr,uid,pay_period[0],context).state
            if state == 'closed' or state == 'calculated':
                raise osv.except_osv(_("Error"),_("The date start of the contract that you are trying to create is on a period pay that is closed or calculated."))
        if 'struct_id' in values:
            payment_method = self.pool.get('hr.payroll.structure').read(cr, uid, values['struct_id'], ['payment_method'])['payment_method']
            values['method_pay'] =  payment_method
        return super(hr_contract, self).create(cr, uid, values, context)

    def write(self, cr, uid, ids, vals, context):
        if 'struct_id' in vals:
            payment_method = self.pool.get('hr.payroll.structure').read(cr, uid, vals['struct_id'], ['payment_method'], context=context)['payment_method']
            vals['method_pay'] =  payment_method
        if 'state' in vals and vals['state'] == 'approved':
            #If module df_hr_holidays is installed
            contract = self.browse(cr,uid,ids[0])
            if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]) and contract.accumulate_holidays:
                #Searching cancel contracts in the current period that accumulate holidays and they are not going to be payed
                pay_period_id = self.pool.get('df.hr.pay.period').search(cr,uid,[('start_date','<=',contract.date_start),('end_date','>=',contract.date_start)],context=context)
                if pay_period_id:
                    pay_period = self.pool.get('df.hr.pay.period').browse(cr,uid,pay_period_id[0],context)
                    mov_ids = self.pool.get('df.hr.payroll.movement').search(cr,uid,[('date','>=',pay_period.start_date),('date','<=',pay_period.end_date),('employee_id','=',contract.employee_id.id),('type_id.code','=','2')])
                    for record in self.pool.get('df.hr.payroll.movement').read(cr,uid,mov_ids,['contract_id']):
                         sub_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('contract_id','=',record['contract_id'][0]),('holidays_to_be_payed','=',False)])
                         if sub_ids:
                             total_days = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')._function_get_total_days_months(cr,uid,sub_ids)
                             total_amount = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')._function_get_total_amount_months(cr,uid,sub_ids)
                             sub_ledger_emp_id = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').create(cr,uid,{'contract_id':ids[0],
                                                                                                                           'employee_id': contract.employee_id.id,
                                                                                                                           'total_days_months':total_days[sub_ids[0]],
                                                                                                                           'total_amounts_months':total_amount[sub_ids[0]],
                                                                                                                           }, context=context)
                             subsidiary_ledger = self.pool.get('df.hr.holidays.subsidiary.ledger').create(cr, uid, {'subsidiary_ledger_employee_id':sub_ledger_emp_id,
                                                                                                                    'days_months':total_days[sub_ids[0]],
                                                                                                                    'amounts_months':total_amount[sub_ids[0]],
                                                                                                                    'annotation_date':contract.date_start,
                                                                                                                    'operation':"transfer",
                                                                                                                    'state':"approved",
                                                                                                                    }, context=context)
                             self.pool.get('df.hr.holidays.subsidiary.ledger.employee').unlink(cr,uid,sub_ids)
        return super(hr_contract, self).write(cr, uid, ids, vals, context)

    def onchange_struct_id(self, cr, uid, ids,struct_id, context=None):
        """
            Update the values of the fields payment_method and method_pay
            in case of change the value of the field struct_id.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param struct_id: ID of the method pay.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
        """
        if struct_id:
            payment_method = self.pool.get('hr.payroll.structure').read(cr,uid,struct_id,['payment_method'])['payment_method']
            return {'value':{'payment_method':payment_method,'method_pay':payment_method}}
        else:
            return {}

hr_contract()

class hr_payroll_structure(osv.osv):
    """
        Class Salary Structure of Desofts that he inherits for extension of the class OpenERP's Salary Structure
        and add the field payment_method to this.
    """
    _inherit = 'hr.payroll.structure'
    _columns = {
         'payment_method': fields.selection(df_hr_contract.METHOD_PAY,"Method Pay"),
    }

    _defaults = {
                  'payment_method': 'salaried',
                 }

hr_payroll_structure()

class hr_employee(osv.osv):
    """
        Class Employee of Desofts that he inherits for extension of the class Employee of OpenERP
        and add the field struct_id to this.
    """
    _inherit = 'hr.employee'
    _columns = {
         'struct_id': fields.related('contract_id','struct_id', string='Method Pay', type="many2one",relation="hr.payroll.structure"),
    }

hr_employee()


def calculate_prepayroll(self,cr, uid, employee_ids, pay_period_id, select_adjusted_values , unpunctualitys, include_extra_hours, context=None):
     """
         Carry out the calculation of the time to pay and to discount, in order that is used for the payroll.
         Moreover the time for employee on account of holidays, medical certificates, license of maternity,
         resolution, saturdays to 70% and interruptions.

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param employee_ids: Ids of the model employee.
         :param pay_period_id: Id of the model Pay period.
         :param unpunctualitys: Specify if you want to include to him the unpunctualitys.
         :param include_extra_hours: Specify if you want to include to him the overtimes.
         :param context: additional data from the view.

         :return: dictionary with Description of the action of the model df.hr.holidays.subsidiary.ledger.wzd
     """
     if context is None:
         context = {}

     company_id = self.pool.get('res.users')._get_company(cr,uid)
     read = self.pool.get('res.company').read(cr,uid,company_id,['pay_extra_hours','pay_nocturnity'])
     pay_extra_hours = read['pay_extra_hours']
     pay_nocturnity = read['pay_nocturnity']

     if employee_ids and pay_period_id:

         pay_period_read = self.pool.get('df.hr.pay.period').read(cr,uid,pay_period_id,['start_date','end_date'])
         date_start = datetime.strptime(pay_period_read['start_date'],"%Y-%m-%d").date()
         date_end = datetime.strptime(pay_period_read['end_date'],"%Y-%m-%d").date()

         employee_prepayrolls = []

         #Iterating for each record
         cr.execute("SELECT * FROM public.calculate_prepayroll(%s, %s)\
                WHERE calculate_prepayroll.employee_id in %s",(date_start,date_end,tuple(employee_ids),))

         list_values = cr.fetchall()

         cr.execute("SELECT \
                        qry.employee_id, \
                        qry.contract_id, \
                        qry.mov_id, \
                        count(qry.*) as account_amount \
                    FROM ( \
                            SELECT * FROM public.account_amount(%s, %s)\
                                WHERE account_amount.employee_id in %s \
                         ) qry \
                    GROUP BY \
                        qry.employee_id, \
                        qry.contract_id, \
                        qry.mov_id", (date_start, date_end, tuple(employee_ids),))

         dicc_account = {}
         accounts = cr.fetchall()
         for record in accounts:
             dicc_account[str(record[0]) + ':' + str(record[1]) + ':' + str(record[2])] = record[3]

         PREPAYROLL = {}

         dif = {}
         dif_value = 0.0
         dif_value_days = 0.0

         sum_worked_days = 0.0
         sum_not_worked_days = 0.0
         sum_worked_hours = 0.0
         sum_not_worked_hours = 0.0
         sum_work_days_adjust_cc =0.0
         sum_work_time_adjust_cc = 0.0
         not_worked_days_contract = 0

         employee_prepayrolls = []

         list_len = len(list_values)
         change_record = False

         vacation_install = False

         # Defining pooler objects before for stament.
         # modified by irabaza
         watch_component_obj = self.pool.get('df.hr.watch.component')
         employee_obj = self.pool.get('hr.employee')
         module_obj = self.pool.get('ir.module.module')
         contract_obj = self.pool.get('hr.contract')
         holidays_sub_ledger_emp_obj = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
         payslip_worked_days_obj = self.pool.get('hr.payslip.worked_days')
         emp_payslip_worked_days_obj = self.pool.get('df.hr.employee.payslip.worked.days')

         for record in list_values:

             emp_id = record[0]
             contract_id = record[1]
             mov_id = record[2]
             account_id = record[3]

             if not mov_id:
                 continue

            #Updating the attendances
             watch_component_obj.process_employee_attendances(cr,uid,emp_id,context)
             nocturnal_pay = employee_obj.read(cr,uid,emp_id,['nocturnal_pay'])['nocturnal_pay']

             work_day_month = record[10]
             work_time_month = record[14]
             work_time_daily = record[6]
             struct_id = record[5]

             key = str(emp_id) + ':' + str(contract_id) + ':' + str(mov_id) + ':' + str(account_id)

             worked_hours = record[16]
             not_worked_hours = record[17]
             worked_days = record[18]
             not_worked_days = record[19]

             work_days_contract = record[8]

             #Calculating not worked time per vacations
             vacations = 0.0
             if module_obj.search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]):
                 vacation_install = True
                 vacations = record[33]

             #Calculating not worked time per license, resolution and medical certificate
             license = 0.0
             cm_common_house = 0.0
             cm_prof_house = 0.0
             cm_common_hospital = 0.0
             cm_prof_hospital = 0.0
             certificate = 0.0

             if module_obj.search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
                 if vacation_install:
                     license = record[34]
                     cm_common_house = record[35]
                     cm_prof_house = record[36]
                     cm_common_hospital = record[37]
                     cm_prof_hospital = record[38]
                     certificate = record[39]
                 else:
                     license = record[33]
                     cm_common_house = record[34]
                     cm_prof_house = record[35]
                     cm_common_hospital = record[36]
                     cm_prof_hospital = record[37]
                     certificate = record[38]

             if struct_id == 'salaried':

                 workable_days_cc = record[12]

                 work_time_cc = record[13]

                 if worked_days != 0:
                    if workable_days_cc != (worked_days + not_worked_days) and certificate > 0:
                        diference_days = workable_days_cc - (worked_days + not_worked_days)
                        diference_hours = work_time_cc - (worked_hours + not_worked_hours)
                        certificate_days = certificate/record[6]
                        if abs(diference_days) <= certificate_days:
                            not_worked_days += diference_days
                            not_worked_hours += diference_hours
                            cm_common_house += (cm_common_house/certificate)*diference_hours
                            cm_prof_house += (cm_prof_house/certificate)*diference_hours
                            cm_common_hospital += (cm_common_hospital/certificate)*diference_hours
                            cm_prof_hospital += (cm_prof_hospital/certificate)*diference_hours
                            certificate += diference_hours
                        else:
                            not_worked_days -= certificate_days
                            not_worked_hours -= certificate
                            cm_common_house = 0.0
                            cm_prof_house = 0.0
                            cm_common_hospital = 0.0
                            cm_prof_hospital = 0.0
                            certificate = 0.0

                 if worked_days != 0:
                     if workable_days_cc != (worked_days + not_worked_days):
                        working_hours_tmp = worked_hours
                        working_hours_tmp = work_time_cc - not_worked_hours

                        working_days_tmp = worked_days
                        working_days_tmp = workable_days_cc - not_worked_days

                        if working_days_tmp > 0:
                            worked_hours = working_hours_tmp
                            worked_days = round(working_days_tmp,0)
                        else:
                           if  dicc_account[str(emp_id) + ':' + str(contract_id) + ':' + str(mov_id)] > 1:
                               dif[key] = {'work_time_cc':work_time_cc,'workable_days_cc':workable_days_cc}
                               dif_value += abs(work_time_cc - (worked_hours + not_worked_hours))
                               dif_value_days += abs(workable_days_cc - (worked_days + not_worked_days))
                           else:
                               worked_hours = 0.0
                               not_worked_hours = work_time_cc
                               worked_days = 0.0
                               not_worked_days = workable_days_cc
                 else:
                     if workable_days_cc != (worked_days + not_worked_days):
                        if dicc_account[str(emp_id) + ':' + str(contract_id) + ':' + str(mov_id)] > 1:
                            dif[key] = {'work_time_cc':work_time_cc,'workable_days_cc':workable_days_cc}
                            dif_value += abs(work_time_cc - (worked_hours + not_worked_hours))
                            dif_value_days += abs(workable_days_cc - (worked_days + not_worked_days))
                        else:
                            not_worked_hours = work_time_cc
                            not_worked_days = workable_days_cc

                 if worked_days == 0 or worked_hours < 0:
                     worked_hours = 0.0

             if worked_days == 0 and struct_id != 'salaried':
                 worked_hours = 0.0

             sum_worked_days += worked_days
             sum_not_worked_days += not_worked_days
             sum_worked_hours += worked_hours
             sum_not_worked_hours += not_worked_hours
             sum_work_days_adjust_cc += workable_days_cc
             sum_work_time_adjust_cc += work_time_cc
             not_worked_days_contract += not_worked_days

             #Calculating reclamations
             other_time_to_pay = record[20]
             other_time_to_discount = record[21]
             other_amount_to_pay = record[22]
             other_amount_to_discount = record[23]

             #Calculating not worked time per interruptions, saturdays 70%
             interruptions = record[24]
             saturdays70 = record[25]

             resolution = record[26]

             #Calculating unpunctualitys
             unpunctualitys_hours = 0.0
             if unpunctualitys:
                 unpunctualitys_minutes = record[27]
                 unpunctualitys_hours = record[28]

                 unpunctualitys_minutes =  unpunctualitys_minutes * 60
                 unpunctualitys_hours += math.ceil((unpunctualitys_minutes - 30 if unpunctualitys_minutes > 30 else 0.0)/60)

             #Calculating extra hours
             extra_hours = 0.0
             if pay_extra_hours and include_extra_hours:
                 extra_hours = record[29]

             #Calculating nocturnal hours
             nocturnal_hours8 = 0.0
             nocturnal_hours16 = 0.0
             if pay_nocturnity and nocturnal_pay:
                 nocturnal_hours8 = record[30]
                 nocturnal_hours16 = record[31]

             # Searching for others incidences to pay
             other_incidences = []
             if record[32]:
                 other_incidences = [(0,0,{'reason_id':int(record1.split(':')[0]),'hours':float(record1.split(':')[1])})
                                     for record1 in record[34].split(',')]

             record_poss = list_values.index(record)
             if (record_poss + 1) != list_len:
                 next_value = list_values[record_poss+1]
                 emp_next = next_value[0]
                 contract_next = next_value[1]
                 mov_next = next_value[2]
                 change_record = emp_next != emp_id or contract_id != contract_next or mov_id != mov_next
                 change_contract = emp_next != emp_id or contract_id != contract_next
             else:
                  change_record = True
                  change_contract = True

             # By liquefying holidays
             if change_contract:
                 tmp = not_worked_days_contract
                 not_worked_days_contract = 0
                 change_contract = False

                 read_contract = contract_obj.read(cr,uid,contract_id,['state','contract_code','accumulate_holidays'])
                 if read_contract['state'] == 'cancel' and (read_contract['contract_code'] == '1' or read_contract['accumulate_holidays'] == True):
                     sub_ids = holidays_sub_ledger_emp_obj.search(cr,uid,[('contract_id','=',int(contract_id)),('holidays_to_be_payed','=',True)])
                     if sub_ids:
                         total_days_months = holidays_sub_ledger_emp_obj.read(cr,uid,sub_ids[0],['total_days_months'])['total_days_months']
                         vacations += total_days_months
#                 elif not (read_contract['contract_code'] == '1' or read_contract['accumulate_holidays'] == True):
#                     vacations += (work_day_month-tmp)*9.09/100


             PREPAYROLL[key] = {'worked_days':worked_days,
                                'not_worked_days': not_worked_days,
                                'worked_hours':worked_hours,
                                'not_worked_hours':not_worked_hours,
                                'unpunctualitys_hours':unpunctualitys_hours,
                                'license': license,
                                'resolution': resolution,
                                'holiday_days': vacations,
                                'cm_common_hospital':cm_common_hospital,
                                'cm_common_house':cm_common_house,
                                'cm_prof_hospital':cm_prof_hospital,
                                'cm_prof_house':cm_prof_house,
                                'medical_certificate':certificate,
                                'saturday_70':saturdays70,
                                'interruptions':interruptions,
                                'extra_hours':extra_hours,
                                'other_amount_to_pay': other_amount_to_pay,
                                'other_amount_to_discount': other_amount_to_discount,
                                'other_time_to_pay':other_time_to_pay,
                                'other_time_to_discount':other_time_to_discount,
                                'nocturnal_hours8':nocturnal_hours8,
                                'nocturnal_hours16':nocturnal_hours16,
                                'other_reason_to_pay_ids':other_incidences,
                                }
             if change_record:

                 tmp_sum_worked_days = sum_worked_days
                 tmp_sum_not_worked_days = sum_not_worked_days
                 tmp_sum_worked_hours = sum_worked_hours
                 tmp_sum_not_worked_hours = sum_not_worked_hours
                 tmp_sum_work_days_adjust_cc = sum_work_days_adjust_cc
                 tmp_sum_work_time_adjust_cc = sum_work_time_adjust_cc

                 sum_worked_days = 0.0
                 sum_not_worked_days = 0.0
                 sum_worked_hours = 0.0
                 sum_not_worked_hours = 0.0
                 sum_work_days_adjust_cc = 0.0
                 sum_work_time_adjust_cc = 0.0
                 change_record = False
                 #Adjusting hours and days per employee, contract, payroll movement
                 if dif_value != 0.0 and dif_value_days != 0.0:
                     if dif_value <= tmp_sum_worked_hours and dif_value_days <= tmp_sum_worked_days:
                         for rec in PREPAYROLL.keys():
                             if rec.startswith(str(emp_id) + ':' + str(contract_id) + ':' + str(mov_id)):
                                 if (tmp_sum_worked_days + tmp_sum_not_worked_days) > tmp_sum_work_days_adjust_cc or (tmp_sum_worked_hours + tmp_sum_not_worked_hours) > tmp_sum_work_time_adjust_cc:
                                     PREPAYROLL[rec]['worked_hours']-=(PREPAYROLL[rec]['worked_hours']/tmp_sum_worked_hours)*dif_value
                                     PREPAYROLL[rec]['worked_days']-=round((PREPAYROLL[rec]['worked_days']/tmp_sum_worked_days)*dif_value_days,0)
                                 elif (tmp_sum_worked_days + tmp_sum_not_worked_days) < tmp_sum_work_days_adjust_cc or (tmp_sum_worked_hours + tmp_sum_not_worked_hours) > tmp_sum_work_time_adjust_cc:
                                     PREPAYROLL[rec]['worked_hours']+=(PREPAYROLL[rec]['worked_hours']/tmp_sum_worked_hours)*dif_value
                                     PREPAYROLL[rec]['worked_days']+=round((PREPAYROLL[rec]['worked_days']/tmp_sum_worked_days)*dif_value_days,0)

                     else:
                         for rec in PREPAYROLL.keys():
                             if rec.startswith(str(emp_id) + ':' + str(contract_id) + ':' + str(mov_id)):
                                if dif.has_key(rec):
                                    PREPAYROLL[rec]['worked_hours'] = 0.0
                                    PREPAYROLL[rec]['not_worked_hours'] = dif[rec]['work_time_cc']
                                    PREPAYROLL[rec]['worked_days'] = 0.0
                                    PREPAYROLL[rec]['not_worked_days'] = dif[rec]['workable_days_cc']
                     dif = {}
                     dif_value = 0.0
                     dif_value_days = 0.0

         employee_payslips = {}

         for rec in PREPAYROLL.keys():

             rec_ids = rec.split(':')

             emp_id = rec_ids[0]
             contract_id = rec_ids[1]
             mov_id = rec_ids[2]
             account_id = rec_ids[3]

             if not employee_payslips.has_key(emp_id):
                employee_payslips[emp_id] = []

             payslip_id = payslip_worked_days_obj.create(cr, uid,
                                         {
                                             'contract_id': contract_id,
                                             'payroll_mov_id':mov_id,
                                             'cost_center_id': account_id,
                                             'number_of_days':PREPAYROLL[rec]['worked_days'],
                                             'number_of_hours':PREPAYROLL[rec]['worked_hours'],
                                             'not_worked_hours':PREPAYROLL[rec]['not_worked_hours'],
                                             'unpunctualitys_hours': PREPAYROLL[rec]['unpunctualitys_hours'],
                                             'license': PREPAYROLL[rec]['license'],
                                             'resolution': PREPAYROLL[rec]['resolution'],
                                             'holiday_days': PREPAYROLL[rec]['holiday_days'],
                                             'cm_common_hospital':PREPAYROLL[rec]['cm_common_hospital'],
                                             'cm_common_house':PREPAYROLL[rec]['cm_common_house'],
                                             'cm_prof_hospital':PREPAYROLL[rec]['cm_prof_hospital'],
                                             'cm_prof_house':PREPAYROLL[rec]['cm_prof_house'],
                                             'medical_certificate':PREPAYROLL[rec]['medical_certificate'],
                                             'saturday_70':PREPAYROLL[rec]['saturday_70'],
                                             'interruptions':PREPAYROLL[rec]['interruptions'],
                                             'extra_hours':PREPAYROLL[rec]['extra_hours'],
                                             'other_amount_to_pay': PREPAYROLL[rec]['other_amount_to_pay'],
                                             'other_amount_to_discount': PREPAYROLL[rec]['other_amount_to_discount'],
                                             'other_time_to_pay':PREPAYROLL[rec]['other_time_to_pay'],
                                             'other_time_to_discount':PREPAYROLL[rec]['other_time_to_discount'],
                                             'nocturnal_hours8':PREPAYROLL[rec]['nocturnal_hours8'],
                                             'nocturnal_hours16':PREPAYROLL[rec]['nocturnal_hours16'],
                                             'other_reason_to_pay_ids':PREPAYROLL[rec]['other_reason_to_pay_ids'],
                                         }, context=context)

             employee_payslips[emp_id].append(payslip_id)

         for key_emp in employee_payslips.keys():
             obj_emp_payslip_id = emp_payslip_worked_days_obj.create(cr,uid,{'employee_id':key_emp},context)
             values = {
                     'number_of_days':0.0,
                     'number_of_hours':0.0,
                     'not_worked_hours':0.0,
                     'unpunctualitys_hours':0.0,
                     'license': 0.0,
                     'resolution': 0.0,
                     'holiday_days': 0.0,
                     'cm_common_hospital':0.0,
                     'cm_common_house':0.0,
                     'cm_prof_hospital':0.0,
                     'cm_prof_house':0.0,
                     'medical_certificate':0.0,
                     'saturday_70':0.0,
                     'interruptions':0.0,
                     'extra_hours':0.0,
                     'other_time_to_pay':0.0,
                     'nocturnal_hours8':0.0,
                     'nocturnal_hours16':0.0}

             for employee_payslip in employee_payslips[key_emp]:
                 payslip_worked_days_obj.write(cr,uid,employee_payslip,{'employee_payslip_worked_days_id': obj_emp_payslip_id},context)
                 elem = payslip_worked_days_obj.browse(cr,uid,employee_payslip,context)
                 values['number_of_days'] += elem.number_of_days
                 values['number_of_hours'] += elem.number_of_hours
                 values['not_worked_hours'] += elem.not_worked_hours
                 values['unpunctualitys_hours'] += elem.unpunctualitys_hours
                 values['license'] += elem.license
                 values['resolution'] += elem.resolution
                 values['holiday_days'] += elem.holiday_days
                 values['cm_common_hospital'] += elem.cm_common_hospital
                 values['cm_common_house'] += elem.cm_common_house
                 values['cm_prof_hospital'] += elem.cm_prof_hospital
                 values['cm_prof_house'] += elem.cm_prof_house
                 values['medical_certificate']+=elem.medical_certificate
                 values['saturday_70'] += elem.saturday_70
                 values['interruptions'] += elem.interruptions
                 values['extra_hours'] += elem.extra_hours
                 values['other_time_to_pay'] += elem.other_time_to_pay
                 values['nocturnal_hours8'] += elem.nocturnal_hours8
                 values['nocturnal_hours16'] += elem.nocturnal_hours16

             employee_prepayrolls.append(obj_emp_payslip_id)
             emp_payslip_worked_days_obj.write(cr,uid,obj_emp_payslip_id,values,context)

     return employee_prepayrolls
