# -*- coding: utf-8 -*-
'''
Created on 31/01/2013

@author: sucel
'''

import time
from osv import osv, fields
from tools.translate import _
from datetime import datetime, timedelta
import math
from df_hr import *
from df_hr_timesheet import *
from dateutil import relativedelta
from df_hr_prepayroll import df_hr_prepayroll
#import addons
import logging


class df_hr_prepayroll_configuration(osv.osv_memory):
    """
        Solution of Desoft that manages the configuration of the closing of the prepayroll.
    """
    _name = 'df.hr.prepayroll.configuration'
    _columns = {
        'name': fields.integer('Code', size=64),
        'department_ids':fields.many2many('hr.department','df_hr_prepayroll_conf_department','prepayroll_conf_id','department_id', 'Departments'),
        'employee_ids':fields.many2many('hr.employee','df_hr_prepayroll_conf_employee','prepayroll_conf_id','employee_id', 'Employees',domain=['|',('active','=',True),('active','=',False)]),
        'select_adjusted_values':fields.boolean('Select Adjusted Values'),
        'include_extra_hours':fields.boolean('Include Extra Hours'),
        'pay_period_id': fields.many2one('df.hr.pay.period','Pay period',domain=[('state','in',['opened','calculated']),('end_date','<=',time.strftime('%Y-%m-%d'))]),
        'workable_days': fields.integer('Workable Days',readonly=True,store=True),
        'unpunctualitys':fields.boolean('Include unpunctualitys', required=False)
    }

    def _get_default_days(self, cr, uid, context=None):
        """
            Returns by default the working days in the company, for a year between two dates it.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param context: additional data from the view.

            :return:
                * The working days in the company.
            """
        year = datetime.now().year
        date_start = time.strftime('%Y-%m-01')
        date_end = str(datetime.now() + relativedelta.relativedelta(months= +1, day=1, days= -1))[:10]
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        value = self.pool.get('res.company').workable_days_amount(cr,uid,company_id,str(year),date_start,date_end)
        return value

    def onchange_period(self,cr,uid,ids,period_id,department_ids, context=None):
        """
            Update the values of the fields workable_days and employee_ids
            in case of change the value of the field period_id

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param period_id: ID of the period.
            :param department_ids: IDs of the department.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
        """
        if period_id:
            period = self.pool.get('df.hr.pay.period').browse(cr,uid,period_id)
            start_date = datetime.strptime(period.start_date,"%Y-%m-%d")
            company_id = self.pool.get('res.users')._get_company(cr,uid)
            workable_days = self.pool.get('res.company').workable_days_amount(cr,uid,company_id,start_date.year,period.start_date,period.end_date)
            employee_hired_period = []
            if department_ids and department_ids[0][2]:
                dept_ids = []
                for dep_id in department_ids[0][2]:
                    dept_ids.append(dep_id)
                employee_hired_period = df_hr_contract.employee_hired_rank_dates(self,cr,dept_ids,period.start_date,period.end_date)
            return {'value':{'workable_days':workable_days,'employee_ids':employee_hired_period},
                    'domain':{'employee_ids':"[('id','in'," + str(employee_hired_period) + "),'|',('active','=',"+ str(False) +"),('active','=',"+ str(True) +")]"}}
        return {'value':{'workable_days':0,'employee_ids':[]},
                         'domain':{'employee_ids':"[('id','in'," + str([]) + "),'|',('active','=',"+ str(False) +"),('active','=',"+ str(True) +")]"}}

    def onchange_department(self,cr,uid,ids,period_id,department_ids,context=None):
        """
            Update the values of the field employee_ids
            in case of change the value of the field department_ids.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param period_id: ID of the period.
            :param department_ids: IDs of the department.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
        """
        if period_id and department_ids and department_ids[0][2]:
            departments = []
            for id in department_ids[0][2]:
                departments.append(id)
            period = self.pool.get('df.hr.pay.period').browse(cr,uid,period_id)
            employee_hired_period = df_hr_contract.employee_hired_rank_dates(self,cr,departments,period.start_date,period.end_date)
            return {'value':{'employee_ids':employee_hired_period},
                             'domain':{'employee_ids':"[('id','in'," + str(employee_hired_period) + "),'|',('active','=',"+ str(False) +"),('active','=',"+ str(True) +")]"}}
        return {'value': {'employee_ids':[]},
                          'domain':{'employee_ids':"[('id','in'," + str([]) + "),'|',('active','=',"+ str(False) +"),('active','=',"+ str(True) +")]"}}

    _defaults = {
                 'name': 1,
                 }

    def create(self,cr,uid,vals,context=None):
        cr.execute('DELETE FROM df_hr_prepayroll_conf_employee')
        cr.execute('DELETE FROM df_hr_prepayroll_conf_department')
        return super(df_hr_prepayroll_configuration,self).create(cr, uid, vals,context=context)

    def calculate(self, cr, uid,ids, context=None):
        """
             Executes the procedure that carries out the closing of the prepayroll after it verifies
             that the code is unique and that not carries out to him two closes for the same period
             with the same employees. It obtains the coming data of the closing and creates the model
             of the prepayroll.

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param context: additional data from the view.

             :return: dictionary with Description of the action of the model df.hr.prepayroll

         """
        if context is None:
            context = {}

        obj = self.browse(cr, uid, ids, context=context)[0]

        if self.pool.get('df.hr.prepayroll').search(cr, uid, [('name', '=', obj.name)], context=context):
            raise osv.except_osv(_("Error"),_("The code must be unique!"))

        company_id = self.pool.get('res.users')._get_company(cr,uid)
        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')

        if obj.employee_ids:
            department_ids = []
            for dep in obj.department_ids:
                department_ids.append(dep.id)
            employee_ids = []
            for emp in obj.employee_ids:
                employee_ids.append(emp.id)

            if obj_emp_payslip.search(cr,uid,[('employee_id','in',employee_ids),
                                              ('prepayroll_id.pay_period_id.id','=',obj.pay_period_id.id),
                                              ('prepayroll_id.state','!=','canceled')],context=context):
                raise osv.except_osv(_("Error"),_("There is prepayroll in this pay period with some of the selected employees."))

            start_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            logging.info("Calculate prepayroll - BEGIN at: " + start_datetime)
            employee_prepayrolls = df_hr_prepayroll.calculate_prepayroll(self, cr, uid, employee_ids, obj.pay_period_id.id, obj.select_adjusted_values, obj.unpunctualitys, obj.include_extra_hours, context)
            if employee_prepayrolls:
                prepayroll_id = self.pool.get('df.hr.prepayroll').create(cr,uid,{'name':obj.name,
                                                                                 'pay_period_id':obj.pay_period_id.id,
                                                                                 'select_adjusted_values':obj.select_adjusted_values,
                                                                                 'include_extra_hours':obj.include_extra_hours,
                                                                                 'unpunctualitys':obj.unpunctualitys,
                                                                                 'company_id':company_id,
                                                                                 'department_ids':[(6, 0, department_ids)]},context)
                for employee_prepayroll in employee_prepayrolls:
                    obj_emp_payslip.write(cr,uid,employee_prepayroll,{'prepayroll_id':prepayroll_id},context)
            end_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            logging.info("Calculate prepayroll - END at: " + end_datetime)
        else:
            raise osv.except_osv(_("Error"),_("There are not employees who belongs to the selected departments!"))
        models_data = self.pool.get('ir.model.data')
        tree_view = models_data.get_object_reference(cr, uid, 'df_hr_prepayroll', 'df_hr_prepayroll_view_tree')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_prepayroll', 'df_hr_prepayroll_view_form')
        return  {
              'view_type': 'form',
              'view_mode': 'tree,form',
              'res_model': 'df.hr.prepayroll',
              'view_id': False,
              'views': [(tree_view and tree_view[1] or False, 'tree'),
                        (form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'current',
              'context':context,
            }

df_hr_prepayroll_configuration()




# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
