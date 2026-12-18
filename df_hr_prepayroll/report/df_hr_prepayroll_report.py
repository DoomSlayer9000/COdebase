#-*- coding:utf-8 -*-
import time
from osv import osv
from report import report_sxw
from datetime import datetime, date, timedelta
import addons
from df_hr import *

class df_hr_prepayroll_report(report_sxw.rml_parse):
    """
        Desoft's solution to print the report of prepayroll.
    """
    totales = {}

    def __init__(self, cr, uid, name, context=None):
        super(df_hr_prepayroll_report, self).__init__(cr, uid, name, context=context)
        self.totales = {}
        self.localcontext.update({
                                'cr': cr,
                                'uid': uid,
                                'totales': self.totales,
                                'get_employees': self.get_employees,
                                'get_employee_value':self.get_employee_value,
                                'get_amount_department': self.get_amount_department,
        })

    def get_employees(self,cr,uid,prepayroll_id,department_id):
        """
             Return the employees that it is listed in the report of the prepayroll.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later,
            :param prepayroll_id: ID of the model Prepayroll,
            :param department_id: ID of the model Department.

            :return: List of employees.

        """
        result = []

        obj_prepayroll = self.pool.get('df.hr.prepayroll')
        emp_payslip_ids = obj_prepayroll.read(cr, uid,prepayroll_id,['employee_payslip_worked_days_ids'])['employee_payslip_worked_days_ids']

        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')

        obj_payslip = self.pool.get('hr.payslip.worked_days')

        for payslip_worked_days_ids in obj_emp_payslip.read(cr, uid,emp_payslip_ids,['payslip_worked_days_ids']):
            for payslip_id in payslip_worked_days_ids['payslip_worked_days_ids']:
                contract_id = obj_payslip.read(cr,uid,payslip_id,['contract_id'])['contract_id'][0] if obj_payslip.read(cr,uid,payslip_id,['contract_id'])['contract_id'] else None
                if contract_id:
                    department = self.pool.get('hr.contract').read(cr,uid,contract_id,['department_id'])['department_id'][0] if self.pool.get('hr.contract').read(cr,uid,contract_id,['department_id'])['department_id'] else None
                    if department and department_id == department:
                        result.append(payslip_worked_days_ids['id'])
                        break
        return result

    def get_employee_value(self,cr,uid,emp_payslip_id,clave):
        """
             Return the values in the closing for employee.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later,
            :param emp_payslip_id: ID of the Employee,
            :param clave: Key of the required value.

            :return: dictionary with
                * keys: Key of the required value
                * values: Value as appropriate

        """
        res = {clave:0.0}
        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')
        if clave == 'employee_id':
            res[clave]= obj_emp_payslip.read(cr,uid,emp_payslip_id,[clave])[clave][1]
        else:
            if clave == 'employee_code_id' or clave == 'employee_ci_id':
                res[clave]= obj_emp_payslip.read(cr,uid,emp_payslip_id,[clave])[clave]
            else: res[clave]= round(obj_emp_payslip.read(cr,uid,emp_payslip_id,[clave])[clave],2)
        return res

    def get_amount_department(self,cr,uid,prepayroll_id,department_id,clave):
        """
             Return the total for department according to the key specified.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later,
            :param prepayroll_id: ID of the Prepayroll,
            :param department_id: ID of the Department,
            :param clave: Key of the required value.

            :return: dictionary with
                * keys: Key of the required value
                * values: Value as appropriate

        """
        res = {clave:0.0}

        obj_prepayroll = self.pool.get('df.hr.prepayroll')
        emp_payslip_ids = obj_prepayroll.read(cr, uid,prepayroll_id,['employee_payslip_worked_days_ids'])['employee_payslip_worked_days_ids']


        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')

        obj_payslip = self.pool.get('hr.payslip.worked_days')

        for payslip_worked_days_ids in obj_emp_payslip.read(cr, uid,emp_payslip_ids,['payslip_worked_days_ids']):
            for payslip_id in payslip_worked_days_ids['payslip_worked_days_ids']:
                contract_id = obj_payslip.read(cr,uid,payslip_id,['contract_id'])['contract_id'][0] if obj_payslip.read(cr,uid,payslip_id,['contract_id'])['contract_id'] else None
                if contract_id:
                    department = self.pool.get('hr.contract').read(cr,uid,contract_id,['department_id'])['department_id'][0] if self.pool.get('hr.contract').read(cr,uid,contract_id,['department_id'])['department_id'] else None
                    if department and department_id == department:
                        res[clave] += round(obj_emp_payslip.read(cr,uid,payslip_worked_days_ids['id'],[clave])[clave],2)
                        break

        vTotal = self.totales.get(clave,0.0)
        vTotal += res[clave]
        self.totales[clave] = round(vTotal,2)

        return res

dir = addons.get_module_path("df_hr_prepayroll")+'/report/df_hr_prepayroll_report.rml'
report_sxw.report_sxw('report.Prepayroll report',          #nombre del reporte
                      'df.hr.prepayroll',                        #model de la cual se toman los datos del reporte
                      dir,                                  #direccion del reporte .rml
                      parser=df_hr_prepayroll_report,
                      header=False)  #
