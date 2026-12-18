# -*- coding: utf-8 -*-
'''
Created on 18/05/2012

@author: Desoft Hlg
'''

from osv import fields, osv
import time
import netsvc
from df_hr_base import *
from df_hr import *
from datetime import datetime, timedelta, date
from dateutil.relativedelta import relativedelta
from tools.translate import _
#import addons

class df_hr_holidays_subsidiary_ledger_crosstab(osv.osv_memory):
        """
        Desoft's solution to establish the necessary adjustments of the holidays subsidiary ledger
        """
        _name = 'df.hr.holidays.subsidiary.ledger.crosstab'

        def _created_by_function(self, cr, uid, ids, field, arg, context=None):
            """
            Listing the employees that can accomplish an adjustment

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments
            :param context: additional data from the view.

            :return:
                * String lists of the ids of the employees that can create the adjustment in format
            If the ids list is not empty

                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees that can create the adjustment in format
            """
            list = self._get_employees_who_create_adjust(cr, uid)
            value = str(list) if list else '[]'
            if ids:
                return dict((id, value) for id in ids)
            return value

        def _get_employees_who_create_adjust(self, cr, uid, ids=None, context=None):
            """
            Return the employees that can accomplish an adjustment

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return:
                * List of associated employees the actual user that belongs to the groups
                  Manager of Human Capital or Officer of Human Capital
            """
            list = []
            if not context:
                context = {}
            context['all'] = True
            obj_res_user = self.pool.get('res.users')
            if obj_res_user.current_user_belong_to_group(cr, uid, 'base.group_hr_manager',context = context) or obj_res_user.current_user_belong_to_group(cr, uid, 'base.group_hr_user',context = context):
                list = self.pool.get('hr.employee')._get_employee_current_user(cr, uid,context = context)
            return list

        _columns = {
                'contract_id':fields.many2one('hr.contract','Contract', ondelete="cascade", required = True , domain="[('state','=','approved'),('employee_id','=',employee_id)]"),
                'employee_id':fields.many2one('hr.employee','Employee', help="Name of Employee", ondelete="cascade", required = True),
                'subsidiary_ledger_wzd_id':fields.many2one('df.hr.holidays.subsidiary.ledger.wzd','Adjust', ondelete="cascade"),
                'days_months': fields.float('days', required=True, digits=(4,2), help="Time in days or hours that the employee has accumulated or enjoyed in the period for vacation concept, the value is also stored starting"),
                'amounts_months': fields.float('amounts', required=True, digits=(6,2), help="The amount that the worker has been accrued or paid during the period for the holiday concept, the value is also stored starting"),
                'create_by': fields.many2one('hr.employee', "Create by", help="Employee belonging to the group HR Officer."),
                'create_by_function':fields.function(_created_by_function, method=True,type='char',invisible=True),
            }

        def _get_default_adjust_responsible(self, cr, uid, context=None):
            """
            Return the values for lack of the field create_by

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param context: additional data from the view.

            :return:
                * List of employees that they can create an adjustment
            """
            list_employee_ids = self._get_employees_who_create_adjust(cr, uid)
            return list_employee_ids[0] if len(list_employee_ids) == 1 else None

        _defaults = {
                      'create_by_function': lambda self, cr, uid, context:self._created_by_function(cr, uid, None, None, None,context),
                      'create_by':_get_default_adjust_responsible,
                    }

        def onchange_employee(self,cr, uid, ids,employee_id,contract_id,context=None):
            """
            Update the values of the fields days_months and amounts_months
            in case of change the values of the fields employee_id and contract_id

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the employee.
            :param contract_id: ID of the contract.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field
            """
            if employee_id and contract_id:
                obj_sub_ledger_emp = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
                sub_ledger_emp_id = obj_sub_ledger_emp.search(cr,uid,[('contract_id','=',contract_id)])
                if sub_ledger_emp_id:
                    read = obj_sub_ledger_emp.read(cr,uid,sub_ledger_emp_id,['total_days_months'])
                    days_months = read[0]['total_days_months']
                    return {'value':{'days_months':days_months,'amounts_months':0.0}}
                else:
                    return {'value':{'days_months':0.0,'amounts_months':0.0}}
            return {'value':{}}

        def onchange_days_months(self,cr, uid, ids,days_months,employee_id,context=None):
            """
            Verify every time that he changes the value of the field days_months
            that the accumulated days do not exceed the peak from days to accumulate at the company

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the employee.
            :param days_months: Days accumulated in the holidays subsidiary ledger.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: Empty dictionary

            :raise: osv.except_osv() If the number of accumulated days exceeds the maximum number from days to accumulate at the company

            """
            if days_months and employee_id:
                status_employee = self.pool.get('hr.employee').read(cr,uid,employee_id,['status'])['status']
                max_days_accum_holi = self.pool.get('res.users').browse(cr,uid,uid).company_id.max_days_accum_holi
                if days_months > max_days_accum_holi and status_employee != 'license':
                    raise osv.except_osv(_('Error'),_("The number of days must be lower than or equal to %s. This value is the maximum number of days allowed to accumulate for the employee's holidays in the company.") % str(max_days_accum_holi))
            return {'value':{}}

        def _check_business_days(self, cr, uid, ids, context=None):
            """
            Verify that the accumulated days not exceed the peak
            from days to accumulate at the company

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True

            :raise: osv.except_osv() If the number of accumulated days exceeds the maximum number from days to accumulate at the company

            """
            max_days_accum_holi = self.pool.get('res.users').browse(cr,uid,uid).company_id.max_days_accum_holi
            obj = self.browse(cr,uid,ids[0])
            days_months = obj.days_months
            employee_id = obj.employee_id.id
            status_employee = self.pool.get('hr.employee').read(cr,uid,employee_id,['status'])['status']
            if days_months > max_days_accum_holi and status_employee != 'license':
                raise osv.except_osv(_('Error'),_("The number of days must be lower than or equal to %s. This value is the maximum number of days allowed to accumulate for the employee's holidays in the company.") % str(max_days_accum_holi))
            return True

        def _check_unique_employee_contract(self, cr, uid, ids, context=None):
            """
            Verify that the contract for employee not be repetitive

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

            """
            obj = self.browse(cr,uid,ids[0])
            if self.search(cr,uid,[('id','!=',obj.id),('employee_id','=',obj.employee_id.id),('contract_id','=',obj.contract_id.id)]):
                return False
            return True

        _constraints = [
                         (_check_business_days, 'The number of business days must be less or equal to the maximum number of days allowed for the company.', []),
                         (_check_unique_employee_contract, "The contract per employee can't be repeated.", []),
                       ]

df_hr_holidays_subsidiary_ledger_crosstab()

class df_hr_holidays_subsidiary_ledger_wzd(osv.osv_memory):
    """
    Holidays Subsidiary ledger wizard
    """
    _name = 'df.hr.holidays.subsidiary.ledger.wzd'

    _columns = {
                'crosstab_ids': fields.one2many('df.hr.holidays.subsidiary.ledger.crosstab','subsidiary_ledger_wzd_id','Subsidiary ledger employee.'),
    }

    def adjust_values(self, cr, uid, ids, context=None):
         """
         Accomplish the adjustment of the values of the holidays subsidiary ledger

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param context: additional data from the view.

         :return: dictionary with Description of the action of the model df.hr.holidays.subsidiary.ledger.employee

         """
         obj = self.browse(cr,uid,ids[0])
         if obj.crosstab_ids:
             obj_subsidiary_ledger = self.pool.get('df.hr.holidays.subsidiary.ledger')
             obj_sub_ledger_emp = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
             for cross in obj.crosstab_ids:
                 sub_ledger_emp_id = obj_sub_ledger_emp.search(cr, uid,[('contract_id','=',cross.contract_id.id)] , context=context)
                 days_months = 0.0
                 if not sub_ledger_emp_id:
                     sub_id = obj_sub_ledger_emp.create(cr,uid,{
                                                                'contract_id':cross.contract_id.id,
                                                                'employee_id':cross.employee_id.id,
                                                                'total_days_months':cross.days_months,
                                                                'total_amounts_months':0.0
                                                               },context = context)
                     sub_ledger_emp_id = [sub_id]
                     days_months = cross.days_months
                 else:
                     read = obj_sub_ledger_emp.read(cr,uid,sub_ledger_emp_id,['total_days_months'])
                     days_months = cross.days_months - read[0]['total_days_months']
                 sub_id = self.pool.get('df.hr.holidays.subsidiary.ledger').create(cr, uid,{'subsidiary_ledger_employee_id':sub_ledger_emp_id[0],
                                                                                            'days_months':days_months,
                                                                                            'amounts_months':0.0,
                                                                                            'annotation_date':time.strftime('%Y-%m-%d'),
                                                                                            'operation':"adjust",
                                                                                            'state':'created',
                                                                                            'create_by':cross.create_by.id,
                                                                                           })
                 self.pool.get('df.hr.holidays.subsidiary.ledger').write(cr, uid,[sub_id],{'state':'approved'},context = context)
             models_data = self.pool.get('ir.model.data')
             tree_view = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_employee_view_tree')
             form_view = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_employee_view_form')
             return  {
                  'view_type': 'form',
                  'view_mode': 'tree',
                  'res_model': 'df.hr.holidays.subsidiary.ledger.employee',
                  'view_id': False,
                  'views': [(tree_view and tree_view[1] or False, 'tree'),
                            (form_view and form_view[1] or False, 'form')],
                  'type': 'ir.actions.act_window',
                  'target': 'current',
                  'context':context,
                }

df_hr_holidays_subsidiary_ledger_wzd()

class df_hr_holidays_subsidiary_ledger_employee(osv.osv):

    """
    Desoft's solution to manage the holidays subsidiary ledger for employee at the company
    """
    _name = 'df.hr.holidays.subsidiary.ledger.employee'
    _rec_name = 'employee_id'

    def subsidiary_ledger_adjusting(self, cr, uid, ids, context=None):
         """
         The assistant to accomplish an adjustment of the values of the subsidiary ledger raises

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param context: additional data from the view.

         :return: dictionary with Description of the action of the model df.hr.holidays.subsidiary.ledger.wzd
         """
         cross_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.crosstab').search(cr,uid,[],context = context)
         self.pool.get('df.hr.holidays.subsidiary.ledger.crosstab').unlink(cr,uid,cross_ids,context = context)
         if not context:
            context = {}
         res_users_obj = self.pool.get('res.users')
         user_id = res_users_obj.browse(cr, uid, uid)

         context.update({'lang': user_id.context_lang})

         models_data = self.pool.get('ir.model.data')
        # Get form and tree views
         form_view = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_wzd_view_form')
         return  {
                  'name':_('Adjust Values'),
                  'context':context,
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'df.hr.holidays.subsidiary.ledger.wzd',
                  'view_id': False,
                  'views': [(form_view and form_view[1] or False, 'form')],
                  'type': 'ir.actions.act_window',
                  'target': 'new',
                }

    #   Total of days accumulated until the current operation

    def _function_get_total_days_months(self, cr, uid, ids, field_name=None, args=None, context=None):

        """
         Return the total of days accumulated in the holidays subsidiary ledger
         to this date for employee

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param field_name: Names of fields.
         :param args: User defined arguments
         :param context: additional data from the view.

         :return: dictionary with
             * keys: ID of model object
             * values: Days accrued to date
         """
        res = {}.fromkeys(ids,0.0)
        obj_sub_ledger = self.pool.get('df.hr.holidays.subsidiary.ledger')
        for subsidiary_ledger_emp in self.browse(cr, uid, ids, context=context):
            days_months = 0.0
            for subsidiary_ledger in subsidiary_ledger_emp.subsidiary_ledger:
                if subsidiary_ledger.days_months:
                    days_months += subsidiary_ledger.days_months
            res[subsidiary_ledger_emp.id] =  days_months
        return res

    def _function_get_total_amount_months(self, cr, uid, ids, field_name=None, args=None, context=None):
        return {}.fromkeys(ids,0.0)

    def show_btn(self, cr, uid, ids, name=None, arg=None, context=None):
        """
         It allows visualizing the buttons to sell out or not vacation
         to them at the moment of giving fall to the employee.

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param name: Names of fields.
         :param arg: User defined arguments
         :param context: additional data from the view.

         :return: dictionary with
             * keys: ID of model object
             * values: dictionary with values in true or false for the fields show btn1 show btn2
         """

        res = {}.fromkeys(ids,None)
        for obj in self.browse(cr, uid, ids, context):
            if obj.contract_id.state == 'cancel' and not obj.payed_done:
                res[obj.id] = {}
                if not obj.holidays_to_be_payed:
                    res[obj.id]['show_btn1'] = True
                    res[obj.id]['show_btn2'] = False
                else:
                    res[obj.id]['show_btn2'] = True
                    res[obj.id]['show_btn1'] = False
            else:
                res[obj.id] = {'show_btn1':False,'show_btn2':False}
        return res

    _columns = {
                'contract_id':fields.many2one('hr.contract','Contract', ondelete="cascade", required = True),
                'employee_id':fields.many2one('hr.employee','Employee', help="Name of Employee", ondelete="cascade", required = True),
                'subsidiary_ledger': fields.one2many('df.hr.holidays.subsidiary.ledger','subsidiary_ledger_employee_id','Subsidiary ledger employee'),
                'total_days_months':fields.function(_function_get_total_days_months, string='Days accrued', type='float', help="Days accrued to date"),
                'total_amounts_months':fields.function(_function_get_total_amount_months, string='Amounts accrued', type='float', help="Amount accrued to date"),
                'company_id':fields.many2one('res.company', 'Company'),
                'payed_done':fields.boolean('Holidays payed'),
                'holidays_to_be_payed':fields.boolean('Holidays to be payed'),
                'show_btn1':fields.function(show_btn, string='Show Btn1', type='boolean',multi="_btn"),
                'show_btn2':fields.function(show_btn, string='Show Btn2', type='boolean',multi="_btn"),
               }

    _defaults = {
                'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.hr.holidays.subsidiary.ledger.employee', context=c),
    }

    def pay_vacations(self, cr, uid, ids, context=None):
         """
         Establish the value of the field holidays_to_be_payed in true

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param context: additional data from the view.
         """
         self.write(cr,uid,ids,{'holidays_to_be_payed':True})

    def not_pay_vacations(self, cr, uid, ids, context=None):
         """
         Establish the value of the field holidays_to_be_payed in false

         :param self: the self object of class Python,
         :param cr: the current row, from the database cursor,
         :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
         :param ids: ids that referenced in the view.
         :param context: additional data from the view.
         """
         self.write(cr,uid,ids,{'holidays_to_be_payed':False})

    def _check_unique_employee(self, cr, uid, ids, context=None):
            """
            Verify that the contract for employee not be repetitive

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False

            """
            obj = self.browse(cr,uid,ids[0],context=context)
            if self.search(cr,uid,[('id','!=',obj.id),('employee_id','=',obj.employee_id.id),('contract_id','=',obj.contract_id.id)],context=context):
                return False
            return True

    _constraints = [
                     (_check_unique_employee, "The contract per employee can't be repeated.", []),
                   ]

df_hr_holidays_subsidiary_ledger_employee()

class df_hr_holidays_subsidiary_ledger(osv.osv):
    """
    Desoft's solution to manage the operations
    on the holidays subsidiary ledger at the company
    """
    _name = "df.hr.holidays.subsidiary.ledger"
    _description = "Holiday subsidiary ledger"

    def register_initial_charge(self, cr, uid,*args):
         """
            The entrance believe in the holidays subsidiary ledger
            for all those employees that their work contracts belong
            to undetermined guy or determined that they accumulate vacations
            with the values for the accumulated days and amount accumulated in zero.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param *args: User defined arguments
         """
         contract_ids = self.pool.get('hr.contract').search(cr,uid,['|',('contract_code','=','1'),('accumulate_holidays','=',True)])
         if contract_ids:

             obj_subsidiary_ledger_employee = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
             obj_employee = self.pool.get('hr.employee')

             for cont in self.pool.get('hr.contract').browse(cr,uid,contract_ids):
                 subdidiary_id = self.search(cr,uid,[('subsidiary_ledger_employee_id.contract_id','=',cont.id)])
                 if not subdidiary_id:
                      subsidiary_ledger_employee = obj_subsidiary_ledger_employee.create(cr,uid,{ 'contract_id':cont.id,
                                                                                                  'employee_id':cont.employee_id.id,
                                                                                                  'total_days_months':0.0,
                                                                                                  'total_amounts_months':0.0,
                                                                                                })
                      subsidiary_ledger = self.create(cr, uid, {'subsidiary_ledger_employee_id':subsidiary_ledger_employee,
                                                                'days_months':0.0,
                                                                'amounts_months':0.0,
                                                                'annotation_date':time.strftime('%Y-%m-%d'),
                                                                'operation':"initial",
                                                                })

    def close_initial_charge(self, cr, uid,*args):
         """
             Accomplish the closedown of the initial load of the sholidays subsidiary ledger

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param *args: User defined arguments

             :return: dictionary with Description of the action of the model df.hr.holidays.subsidiary.ledger.employee
         """
         context = {}
         user = self.pool.get('res.users').browse(cr, uid, uid)
         context.update({'lang': user.context_lang})

         user = self.pool.get('res.users').browse(cr,uid,uid)
         if user.company_id and not user.company_id.holidays_initial_charge_done:
             self.pool.get('res.company').write(cr,uid,[user.company_id.id],{'holidays_initial_charge_done':True}, context=context)
         self.pool.get('df.hr.init.config')._update_holidays_menus(cr,uid,None)
         action = {
                'type': 'ir.actions.act_window',
                'view_type': 'tree',
                'view_mode': 'tree,form',
                'res_model': 'df.hr.holidays.subsidiary.ledger.employee',
                'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_subsidiary_ledger_employee_view_tree')[1],
                'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holiday_sl_consultation_item_menu')[1]
            }
         return action

    def create(self, cr, uid, vals,context=None):
        if 'subsidiary_ledger_employee_id' in vals:
            operation_ids = self.search(cr, uid,[('subsidiary_ledger_employee_id','=',vals['subsidiary_ledger_employee_id']),('operation','!=','initial')] , context=context)
            if operation_ids:
                register_ids = self.search(cr, uid,[('subsidiary_ledger_employee_id','=',vals['subsidiary_ledger_employee_id'])] , context=context)
                self.write(cr,uid,register_ids,{'show_register':False})
        return super(df_hr_holidays_subsidiary_ledger, self).create(cr, uid ,vals, context=context)

    def _function_get_total_time(self, cr, uid, ids, field_name = None, args = None, context=None):
        """
             Total of days accumulated until the current operation

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param field_name: Names of fields.
             :param args: User defined arguments
             :param context: additional data from the view.

             :return: dictionary with
                 * keys: ID of model object
                 * values: Total of days accumulated until the current operation

         """
        res = {}
        for subsidiary_ledger in self.browse(cr, uid, ids, context=context):
            other_time = 0.0
            list_ids = self.search(cr, uid,[('subsidiary_ledger_employee_id','=',subsidiary_ledger.subsidiary_ledger_employee_id.id),('id','<=',subsidiary_ledger.id)] , context=context)
            for tmp in self.browse(cr, uid, list_ids, context=context):
                if tmp.days_months:
                    other_time += tmp.days_months
            res[subsidiary_ledger.id] =  other_time
        return res

    def _function_get_total_amount(self, cr, uid, ids, field_name=None, args=None, context=None):
        """
             Total of amount accumulate until the current operation

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param field_name: Names of fields.
             :param args: User defined arguments
             :param context: additional data from the view.

             :return: dictionary with
                 * keys: ID of model object
                 * values: Total of amount accumulate until the current operation

         """
        res = {}
        for subsidiary_ledger in  self.browse(cr, uid, ids, context=context):
            other_amounts = 0.0
            list_ids = self.search(cr, uid,[('subsidiary_ledger_employee_id','=',subsidiary_ledger.subsidiary_ledger_employee_id.id),('id','<=',subsidiary_ledger.id)] , context=context)
            for tmp in self.browse(cr, uid, list_ids, context=context):
                if tmp.amounts_months:
                    other_amounts += tmp.amounts_months
            res[subsidiary_ledger.id] =  other_amounts
        return res

    def _get_operation(self, cursor, user_id, context=None):
        return (
                ('initial', 'Initial charge'),
                ('automatic', 'Automatic charge'),
                ('transfer','Transfer'))

    def is_overpassed_max_accum_holi(self, cr, uid, ids, name, arg, context=None):
        """
             If it is the accumulated days they surpass or they will surpass
             in next month the quantity from maximum days to accumulate in the entity

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param name: Names of fields.
             :param arg: User defined arguments
             :param context: additional data from the view.

             :return: dictionary with
                 * keys: ID of model object
                 * values: True or False

         """
        res = {}
        for record in self.browse(cr, uid, ids, context):
            is_overpassed = False
            max_days_accum_holi = self.pool.get("res.company").read(cr, uid, record.subsidiary_ledger_employee_id.employee_id.company_id.id, ['max_days_accum_holi'], context)
            status_employee = self.pool.get('hr.employee').read(cr,uid,record.subsidiary_ledger_employee_id.employee_id.id,['status'])['status']
            if max_days_accum_holi:
                is_overpassed = True if (record.days_accrued >= max_days_accum_holi['max_days_accum_holi'] or record.days_accrued+2.1816 >= max_days_accum_holi['max_days_accum_holi']) and status_employee != 'license' else False
            res[record.id] = is_overpassed
        return res

    def subsidiary_ledger_close(self, cr, uid, ids, context=None):
         """
             Establish like pass mark the state of the operation.

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param context: additional data from the view.

         """
         return self.write(cr, uid, ids, {'state':'approved'},context)

    def _funtion_get_last_operation_employee(self, cr, uid, ids, field_name=None, args=None, context=None):
        """
             Show that gives value to the field show_register, in order to filter the records of operations
             of the holidays subsidiary ledger that will be shown in the initial load.

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param field_name: Names of fields.
             :param args: User defined arguments
             :param context: additional data from the view.

             :return: dictionary with
                 * keys: ID of model object
                 * values: True or False
         """
        res = {}
        for subsidiary_ledger in self.browse(cr, uid, ids, context=context):
            operation_ids = self.search(cr, uid,[('subsidiary_ledger_employee_id','=',subsidiary_ledger.subsidiary_ledger_employee_id.id),('operation','!=','initial')] , context=context)
            if operation_ids:
                res[subsidiary_ledger.id] = False
            else:
                res[subsidiary_ledger.id] = True
        return res

    def _get_contract_name(self, cr, uid, ids, field_name=None, args=None, context=None):
        """
             Return the name of the contract of the record.

             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
             :param ids: ids that referenced in the view.
             :param field_name: Names of fields.
             :param args: User defined arguments
             :param context: additional data from the view.

             :return: dictionary with
                 * keys: ID of model object
                 * values: name of the contract of the record.
         """
        res = {}.fromkeys(ids,'')
        for obj in self.browse(cr, uid, ids, context=context):
            if obj.subsidiary_ledger_employee_id.contract_id:
                r = self.pool.get('hr.contract').name_get(cr,uid,[obj.subsidiary_ledger_employee_id.contract_id.id],context = context)[0]
                res[obj.id] = r[1]
        return res

    _columns = {
                'name': fields.related('subsidiary_ledger_employee_id', 'employee_id','full_name', type='char', string="Employee", store = True),
                'contract_name': fields.function(_get_contract_name, string='Contract', type='char',),
                'subsidiary_ledger_employee_id': fields.many2one('df.hr.holidays.subsidiary.ledger.employee','Subsidiary ledger',ondelete='cascade'),
                'operation':fields.selection([('initial','Initial charge'),('automatic','Automatic charge'),('transfer','Transfer'),('adjust','Adjust Values')],'Operation type'),
                'annotation_date': fields.date('Annotation date', required=True, help="Date of annotation"),
                'payroll_number': fields.integer('payroll number', help="Number of payroll that is the basis for the annotation"),
                'days_months': fields.float('days', required=True, digits=(4,2), help="Time in days or hours that the employee has accumulated or enjoyed in the period for vacation concept, the value is also stored starting"),
                'amounts_months': fields.float('amounts', required=True, digits=(6,2), help="The amount that the worker has been accrued or paid during the period for the holiday concept, the value is also stored starting"),
                'amounts_accrued': fields.function(_function_get_total_amount, string='amounts accrued', type='float', help="Amount accrued to date, is the sum of all amounts less amounts accrued enjoyed"),
                'days_accrued': fields.function(_function_get_total_time, string='days accrued', type='float', help="Accrued vacation time in days or hours until the date of the last entry is the result of the sum of the accumulated time and subtract time enjoyed "),
                'is_overpassed_max_accum_holi': fields.function(is_overpassed_max_accum_holi, type='boolean', string='Is Overpassed the days to accumulate for holidays',store=True),
                'state': fields.selection([('created', 'Created'),('approved', 'Approved')],string='State'),
                'show_register': fields.function(_funtion_get_last_operation_employee, string='Show register', type='boolean', help="Records that contain only initial load", store=True),
                'create_by': fields.many2one('hr.employee', "Create by",readonly=True, help="Employee belonging to the group HR Officer."),
                }

    _defaults = {
                 'state':"created",
                 'show_register': True,
                }

    def onchange_days_months(self,cr, uid, ids,days_months,operation,employee_id,context=None):
            """
                Verify every time that he changes the value of the field days_months
                that the accumulated days do not exceed the peak from days to accumulate at the company

                :param self: the self object of class Python,
                :param cr: the current row, from the database cursor,
                :param uid: the current user’s ID. This parameter is currently not used as every
                    operation to get data is made as super admin. Though, it could be usefull later.
                :param ids: ids that referenced in the view.
                :param employee_id: ID of the employee.
                :param days_months: Days accumulated in the holidays subsidiary ledger.
                :param operation: Type of operation of the record.
                :param context: additional data from the view.

                :return: dictionary with
                    * key: Attribute value
                    * values: Empty dictionary

                :raise: osv.except_osv() If the number of accumulated days exceeds the maximum number from days to accumulate at the company

            """
            if days_months and operation == 'initial':
                max_days_accum_holi = self.pool.get('res.users').browse(cr,uid,uid).company_id.max_days_accum_holi
                status_employee = self.pool.get('hr.employee').read(cr,uid,employee_id,['status'])['status']
                if days_months > max_days_accum_holi and status_employee != 'license':
                    raise osv.except_osv(_('Error'),_("The number of days must be lower than or equal to %s. This value is the maximum number of days allowed to accumulate for the employee's holidays in the company.") % str(max_days_accum_holi))
            return {'value':{}}

    def _check_business_days(self, cr, uid, ids, context=None):
            """
            Verify that the accumulated days not exceed the peak
            from days to accumulate at the company

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True

            :raise: osv.except_osv() If the number of accumulated days exceeds the maximum number from days to accumulate at the company

            """
            max_days_accum_holi = self.pool.get('res.users').browse(cr,uid,uid).company_id.max_days_accum_holi
            obj = self.browse(cr,uid,ids[0])
            days_months = obj.days_months
            employee_id = obj.subsidiary_ledger_employee_id.employee_id.id
            status_employee = self.pool.get('hr.employee').read(cr,uid,employee_id,['status'])['status']
            if days_months > max_days_accum_holi and status_employee != 'license':
                raise osv.except_osv(_('Error'),_("The number of days must be lower than or equal to %s. This value is the maximum number of days allowed to accumulate for the employee's holidays in the company.") % str(max_days_accum_holi))
            return True

    _constraints = [
                       (_check_business_days, 'The number of business days must be less or equal to the maximum number of days allowed for the company.', []),
                   ]

df_hr_holidays_subsidiary_ledger()

class df_hr_holidays_vacation_planning(osv.osv):
    """
        Desoft's solution to manage the planning of the vacations of the company employees
    """
    _name = "df.hr.holidays.vacation.planning"
    _description = "Vacation planning"

    def _get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id):
        """
            Return the quantity of labored days between two dates for an employee

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the model employee
            :param context: additional data from the view.

            :return: Once an auxiliary show was called

            """
        return get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id)

    def unlink(self, cr, uid, ids, context=None):
        for rec in self.browse(cr, uid, ids, context=context):
            if rec.state<>'draft':
                raise osv.except_osv(_('Warning!'),_('You cannot delete a leave which is not in draft state!'))
            obj_request = self.pool.get('df.hr.holidays.vacation.request')
            request_id = obj_request.search(cr, uid,[('employee_id','=',rec.employee_id.id),('date_start','=', rec.date_start),('date_end','=', rec.date_end),('state','=','draft')] , context=context)
            if request_id:
                obj_request.unlink(cr, uid, ids, context)
        return super(df_hr_holidays_vacation_planning, self).unlink(cr, uid, ids, context)

    def _function_get_date_starting(self, cr, uid, args, context=None):
        """
            Return the starting date the employee once the record was associated
            to validates to split of whom he can make the planning of his vacations.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: Starting date the employee once the record was associated
            to validates to split of whom he can make the planning of his vacations

            """
        employee_id = self.pool.get('hr.employee')._employee_default_get(cr, uid),
        list_ids = self.search(cr, uid,[('employee_id','in',employee_id[0])] , order='id', context=context)
        date_fin = time.strftime("%Y-%m-%d")
        for tmp in self.browse(cr, uid, list_ids, context=context):
            date_fin = tmp.date_end
        return date_fin

    def _get_total_acumulate_day(self, cr, uid, employee_id, holiday_id, date_start, context=None):
        """
            Return the total of accumulated days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param employee_id: ID of the employee.
            :param holiday_id: ID of the planning on a vacation.
            :param date_start: Starting date of the actual planning.
            :param context: additional data from the view.

            :return: Accumulated days

        """
        remaining_days = 0.0
        business_days = 0.0

        if holiday_id:
            list_ids = self.search(cr, uid,[('employee_id','=',employee_id),('id','<', holiday_id),('state','!=','refuse')] , context=context)
        else:
            list_ids = self.search(cr, uid,[('employee_id','=',employee_id),('state','!=','refuse')] , context=context)

        if list_ids:
            last = list_ids[len(list_ids)-1]
            date_fin = self.read(cr, uid, last, ['date_end'])['date_end']
            remaining_days = self.read(cr, uid, last, ['remaining_days'])['remaining_days']
            business_days = (self._get_number_of_day_worker(cr, uid, date_fin , date_start,employee_id)-1)*9.09/100 + remaining_days
        elif employee_id:
            obj = self.pool.get('df.hr.holidays.subsidiary.ledger')
            obj_sub = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
            contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'])['contract_id']
            list_ids = obj.search(cr, uid, [('subsidiary_ledger_employee_id.employee_id','=',employee_id),('subsidiary_ledger_employee_id.contract_id','=',contract_id[0])])
            obj_sub_ids = obj_sub.search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id[0])])
            if list_ids:
                last = list_ids[len(list_ids)-1]
                annotation_date = obj.read(cr, uid, last, ['annotation_date'])
                total_days_months = obj_sub.read(cr, uid, obj_sub_ids[0], ['total_days_months'])['total_days_months']
            date_fin = annotation_date['annotation_date']
            business_days = (self._get_number_of_day_worker(cr, uid, date_fin , date_start,employee_id)-1)*9.09/100
            if business_days < 0:
               business_days = total_days_months
            else: business_days += total_days_months

        return business_days

    #   days accumulated function

    def _function_get_total_acumulate_days(self, cr, uid, ids, field_name, args, context=None):
        """
             Return the value to the field accumulated_days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total of days accumulated of the employee once the record was associated to.

        """
        res = {}
        for holiday in self.read(cr, uid, ids, ['id','company_id','employee_id','date_start', 'date_end'], context=context):
        # Get the latest planned vacation and from there calculate the difference in days
            res[holiday['id']] =  self._get_total_acumulate_day(cr, uid, holiday['employee_id'][0], holiday['id'], holiday['date_start'], context=context )
        return res

    def _function_get_total_business_days(self, cr, uid, ids, field_name=None, args=None, context=None):
        """
             Return the value to the field business_days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total of business days of the employee once the record was associated to.

        """
        res = {}
        for holiday in self.read(cr, uid, ids, ['id','date_start', 'date_end', 'employee_id'], context=context):
            business_days = self._get_number_of_day_worker(cr, uid, holiday['date_start'], holiday['date_end'],holiday['employee_id'][0])
            res[holiday['id']] =  business_days
        return res

    def get_total_days_to_discount(self, cr, uid, date_start, date_end, emp_id,context=None):
        """
             Adding up days to deduct to an employee according to his work schedule.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the employee.
            :param context: additional data from the view.

            :return: Total from days to deduct

        """
        if emp_id:
            obj_emp = self.pool.get('hr.employee')
            contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
            read = self.pool.get('hr.contract').read(cr,uid,contract_id,['work_time_daily','working_hours'])
            worked_time = 0
            work_schedule_id = read['working_hours'][0]
            work_time_daily = read['work_time_daily']
            shift_ids = df_hr_job_schedule.get_shifts_rank_dates_no_free(self,cr, uid, work_schedule_id, date_start, date_end, context)
            for shift_id in shift_ids:
                worked_time += self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id,['worked_time'])['worked_time']
            days_to_discount = worked_time/ work_time_daily
        else:
            days_to_discount = 0.0
        return days_to_discount

    def _function_get_total_days_to_discount(self, cr, uid, ids, field_name, args, context=None):
        """
             Return the value to the field days_to_discount.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total from days to deduct of the employee once the record was associated to.

        """
        res = {}
        for holiday in self.read(cr, uid, ids, ['id','date_start', 'date_end','employee_id'], context=context):
            res[holiday['id']] =  self.get_total_days_to_discount(cr, uid, holiday['date_start'],holiday['date_end'],holiday['employee_id'][0])
        return res

    def _get_total_days_remaining_days(self, cr, uid, employee_id, holiday_id, accumulated_days, days_to_discount,  context=None):
        """
             Return the total of remaining days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param employee_id: ID of the employee.
            :param holiday_id: ID of model object.
            :param accumulated_days: Accumulated days.
            :param days_to_discount: Days to deduct.
            :param context: additional data from the view.

            :return: Total of remaining days of the employee

        """
        if holiday_id:
            list_ids = self.search(cr, uid,[('employee_id','=',employee_id),('id','<', holiday_id)] , context=context)
        else:
            list_ids = self.search(cr, uid,[('employee_id','=',employee_id)] , context=context)
        sum_acumulate = True
        for tmp in self.browse(cr, uid, list_ids, context=context):
            sum_acumulate = False
        if sum_acumulate:
            business_days = accumulated_days - days_to_discount
        else:
            business_days = accumulated_days - days_to_discount
        return business_days

    def _function_get_total_days_remaining_days(self, cr, uid, ids, field_name, args, context=None):
        """
             Return the value to the field remaining_days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total of remaining days of the employee.

        """
        res = {}
        for holiday in self.browse(cr, uid, ids, context=context):
            accumulated_days = self._get_total_acumulate_day(cr, uid, holiday.employee_id.id, holiday.id, holiday.date_start, context=context )
            days_to_discount =  self.get_total_days_to_discount(cr, uid, holiday.date_start, holiday.date_end,holiday.employee_id.id)
            res[holiday['id']] = self._get_total_days_remaining_days(cr, uid, holiday.employee_id.id, holiday.id, accumulated_days, days_to_discount, context=context )
        return res

    def _get_number_of_days(self, date_start, date_end):
        """
            Returns a float equals to the timedelta between two dates given as string.

            :param self: the self object of class Python,
            :param date_start: Starting date.
            :param date_end: Date end

            :return: He tells her apart in day between two dates
        """

        DATE_FORMAT = "%Y-%m-%d"
        from_dt = datetime.strptime(date_start, DATE_FORMAT)
        to_dt = datetime.strptime(date_end, DATE_FORMAT)
        timedelta = to_dt - from_dt
        diff_day = timedelta.days
        return diff_day

    def onchange_date_start(self, cr, uid, ids, employee_id, date_start):
        """
             Update the values of the business days, date end, accumulated days,
             days to deduct and day remaining every time that the value changes the starting date.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee_id: ID of the empleyee.
            :param date_start: Starting date.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field

        """
        result = {}
        if date_start:
            accumulated_days = self._get_total_acumulate_day(cr, uid, employee_id, ids, date_start, context=None)
            date_start_tmp = datetime.strptime(date_start, "%Y-%m-%d")
            date_end = date_start_tmp+ timedelta(days=7)
            days_to_discount = 0.0
            remaining_days = 0.0
            business_days = self._get_number_of_day_worker(cr, uid, date_start, str(date_end.date()),employee_id)
            if employee_id:
                days_to_discount= self.get_total_days_to_discount(cr, uid, date_start, str(date_end.date()),employee_id)
                remaining_days= self._get_total_days_remaining_days(cr, uid, employee_id, ids,accumulated_days, days_to_discount)
            return {'value':{'business_days':business_days,'date_end':date_end.strftime('%Y-%m-%d'),'accumulated_days':accumulated_days,'days_to_discount':days_to_discount,'remaining_days':remaining_days}}

    def onchange_date_end(self, cr, uid, ids, date_start, date_end, employee_id, accumulated_days, days_to_discount):
        """
             Update the values of the business days, days to deduct and remaining days
             every time that the value of the date changes end of the employee.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param date_start: Starting date.
            :param date_end: End date.
            :param employee_id: ID of the employee.
            :param accumulated_days: Accumulated days.
            :param days_to_discount: Days to deduct.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field

        """
        result = {}
        if date_start and date_end:

            business_days = self._get_number_of_day_worker(cr, uid, date_start, date_end, employee_id)
            result['value'] = {
                'business_days': business_days}
            if employee_id:
                days_to_discount= self.get_total_days_to_discount(cr, uid, date_start, date_end,employee_id)
                remaining_days= self._get_total_days_remaining_days(cr, uid, employee_id, ids,accumulated_days, days_to_discount)
                result['value'] = {
                    'business_days': business_days,
                    'days_to_discount':days_to_discount,
                    'remaining_days':remaining_days
                }
            return result
        result['value'] = {
            'business_days': 0,
        }
        return result

    def onchange_employee(self,cr, uid, ids,employee,date_start,date_end,context=None):
        """
             Update the values of the business days, accumulated days, days to deduct and remaining days
             every time that the value of the employee changes.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param employee: ID of the employee.
            :param date_start: Starting date.
            :param date_end: End date.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field

        """
        if employee:
            accumulated_days = self._get_total_acumulate_day(cr, uid, employee, ids, date_start, context)
            business_days = self._get_number_of_day_worker(cr, uid, date_start, date_end,employee)
            days_to_discount= self.get_total_days_to_discount(cr, uid, date_start, date_end,employee)
            remaining_days= self._get_total_days_remaining_days(cr, uid, employee, ids, accumulated_days, days_to_discount)

            return {'value':{'accumulated_days':accumulated_days,'business_days':business_days,'days_to_discount':days_to_discount,'remaining_days':remaining_days}}
        else:
             business_days = self._get_number_of_day_worker(cr, uid, date_start, date_end,employee)
             return {'value':{'accumulated_days':0,'business_days':business_days,'days_to_discount':0,'remaining_days':0}}

    def _employees_function(self, cr, uid, ids, field, arg, context=None):
        """
             Return employees contracts than belong to the user logged
             that his work contract is undetermined or determined that he accumulates vacations.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments
            :param context: additional data from the view.

            :return:
                * String lists of the ids of the employees.
            If the ids list is not empty

                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees.

        """
        if not context:
            context = {}
        context['all'] = True
        return employees_function(self, cr, uid, ids, field, arg, context = context)

    def _approved_by_function(self, cr, uid, ids, field, arg, context=None):
        """
            List the employees that can approve the planning on a vacation

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments
            :param context: additional data from the view.

            :return:
                * String lists of the ids of the employees that can approve the planning on a vacation

            If the ids list is not empty

                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees that can approve the planning on a vacation
            """
        list = self._get_employees_who_approved_vacations(cr, uid)
        if ids:
            employee_id = self.read(cr,uid,ids[0],['employee_id'])['employee_id']
            if employee_id and employee_id[0] in list:
                list.remove(employee_id[0])
        value = str(list) if list else '[]'
        if ids:
            return dict((id, value) for id in ids)
        return value

    def _get_employees_who_approved_vacations(self, cr, uid, ids=None, context=None):
        """
            Return the employees that can approve the planning on a vacation

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return:
                * List of associated employees the actual user that belongs to the groups
                 HR Approve vacation
        """
        list = []
        if not context:
            context = {}
        context['all'] = True
        if self.pool.get('res.users').current_user_belong_to_group(cr, uid, 'df_hr_holidays.group_df_hr_approve_vacation',context = context):
            list = self.pool.get('hr.employee')._get_employee_current_user(cr, uid,context = context)
        return list

    def _create_request(self, cr, uid, ids=None, context=None):
        """
            Creating a request of planned vacations the employee
            in the period understood in planning on a vacation.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :raise: But he can create the request a share of notification specifying
                    the reason for her throws which one it could not be created and
                    update the status from the planning to pass mark.

        """
        reads = self.read(cr,uid,self.search(cr,uid,[]),['state','employee_id','date_start','date_end'])
        for record in reads:
            if record['state']=='confirm'and datetime.strptime(record['date_start'],'%Y-%m-%d').date()<=datetime.now().date():
                obj_request = self.pool.get('df.hr.holidays.vacation.request')
                try:
                    obj_request.create(cr, uid, {
                                                 'employee_id':record['employee_id'][0],
                                                 'type':'pla',
                                                 'date_start':record['date_start'],
                                                 'date_end':record['date_end'],
                                                 'reporting_date':str(datetime.now())
                                                }, context=context)
                except Exception, e:
                      return {
                                  'tag': 'action_notify',
                                  'params': {
                                             'title': _('The request related to this planing could not be created because:'),
                                             'text': e.value,
                                             'sticky': True,
                                           },
                                  'type': 'ir.actions.client',
                                  'keep_content': True,
                              }
                finally:
                      self.write(cr, uid, ids, {'state':'approved','approve_by': context['approve_by']},context)

    _columns = {
                'company_id': fields.many2one('res.company','Company', help="Name of entity"),
                'employee_id':fields.many2one('hr.employee','Employee', help="Name of Employee", required=True, ondelete="cascade"),
                'employee_function':fields.function(_employees_function, method=True,type='char', invisible=True),
                'approved_by_function':fields.function(_approved_by_function, method=True,type='char',invisible=True),
                'state': fields.selection([('draft','New'),('confirm','Confirm'),('approved','Approved'),('refuse','Refuse')],string='State',  ondelete="cascade"),
                'approve_by': fields.many2one('hr.employee', "Approve by", help="Employee belonging to the group HR Approve vacation."),
                'accumulated_days':fields.function(_function_get_total_acumulate_days, string='Accumulated days', type='float', help="Days that accumulates the employee for time to work to enjoy the holidays.", store = True),
                'date_start': fields.date('Date start', required=True, help="Date of commencement of the holiday"),
                'date_end': fields.date('Date end', required=True, help="Date of end of the holiday"),
                'business_days':fields.function(_function_get_total_business_days, string='Business days', type='float', help="Business day between the start date and the end date.", store = True),
                'days_to_discount':fields.function(_function_get_total_days_to_discount, string='Days to discount', type='float', store = True, help="Number of days to deduct in worked time and money for vacations."),
                'remaining_days':fields.function(_function_get_total_days_remaining_days, string='Remaining days', type='float', store = True, help="Days with whom the employee has to plan them as holidays."),

                }

    def _check_end_date(self, cr, uid, ids, context=None):
        """
            Verify that the date end be posterior on the date of start.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
        for holiday in self.read(cr, uid, ids, ['date_start', 'date_end','employee_id','business_days'], context=context):
             if holiday['date_start'] and holiday['date_end']:
                 if holiday['date_start'] > holiday['date_end']: #or self._get_number_of_day_worker(cr, uid, holiday['date_start'], holiday['date_end'],holiday['employee_id'][0]) < 7:
                     return False
        return True

    def _check_business_days(self, cr, uid, ids, context=None):
        """
            Verify provided that the employee is not in license of maternity
            that working days do not exceed the total from maximum days to accumulate at the company.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
        reads = self.read(cr, uid, ids, ['business_days','company_id','date_start', 'date_end','employee_id'], context=context)
        for holiday in reads:
            max_days_accum_holi = self.pool.get("res.company").read(cr, uid, holiday['company_id'][0], ['max_days_accum_holi'], context)
            status_employee = self.pool.get('hr.employee').read(cr,uid,holiday['employee_id'][0],['status'])['status']
            if max_days_accum_holi:
                business_days = self._get_number_of_day_worker(cr, uid, holiday['date_start'], holiday['date_end'],holiday['employee_id'][0])
                if business_days > max_days_accum_holi['max_days_accum_holi'] and status_employee != 'license':
                    return False
        return True

    def _check_start_date_contract(self, cr, uid, ids, context=None):
         """
            Verify that the starting date not be previous to the starting date
            of the contract and than for a new planning not be previous to the present-day date.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
         for holiday in self.read(cr, uid, ids, ['date_start','state','employee_id'], context=context):
             if holiday['employee_id'] and holiday['date_start']:
                contract_id = self.pool.get('hr.employee').read(cr, uid, holiday['employee_id'][0], ['contract_id'], context)
                if contract_id and contract_id['contract_id']:
                    date_start_contract = self.pool.get('hr.contract').read(cr, uid, contract_id['contract_id'][0], ['date_start'], context)
                    contract_year = datetime.strptime(date_start_contract['date_start'],"%Y-%m-%d").year
                    if contract_year == datetime.now().year:
                        if datetime.strptime(holiday['date_start'], "%Y-%m-%d") < datetime.strptime(date_start_contract['date_start'], "%Y-%m-%d"):
                            return False
                if holiday['state']=='draft':
                    if datetime.strptime(holiday['date_start'],"%Y-%m-%d").date() < datetime.date(datetime.now()):
                        return False
         return True

    def _check_start_date_anotation(self, cr, uid, ids, context=None):
         """
            Verify that the starting date not be previous to the date of note
            of the last entrance in the holidays subsidiary ledger one belonging to the employee.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
         for holiday in self.read(cr, uid, ids, ['date_start','employee_id'], context=context):
             if holiday['employee_id'] and holiday['date_start']:
                obj = self.pool.get('df.hr.holidays.subsidiary.ledger')
                list_ids = obj.search(cr, uid, [('subsidiary_ledger_employee_id.employee_id','=',holiday['employee_id'][0])])
                if list_ids:
                    last = list_ids[len(list_ids)-1]
                    annotation_date = obj.read(cr, uid, last, ['annotation_date'])
                    if datetime.strptime(holiday['date_start'], "%Y-%m-%d").date() <= datetime.strptime(annotation_date['annotation_date'], "%Y-%m-%d").date():
                        return False
         return True

    def _check_new_record(self, cr, uid, ids, context=None):
        """
            Verify that two plannings not exist for a same employee in status of underhand dates.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
        for holiday in self.browse(cr,uid,ids,context):
            start_date = datetime.strptime(holiday.date_start,"%Y-%m-%d")
            end_date = datetime.strptime(holiday.date_end,"%Y-%m-%d")
            list_ids = self.search(cr,uid,[('id','!=',holiday.id),('employee_id','=',holiday.employee_id.id)],context=context)
            for holi in self.browse(cr,uid,list_ids,context):
                start = datetime.strptime(holi.date_start,"%Y-%m-%d")
                end = datetime.strptime(holi.date_end,"%Y-%m-%d")
                if start_date >= start and  start_date <= end:
                    return False
                if end_date >= start and  end_date <= end:
                    return False
                if start >= start_date and start <= end_date:
                    return False
                if end >= start_date and end <= end_date:
                    return False
        return True

    def _check_employee_id(self, cr, uid, ids, context=None):
        """
            Verify than the employee this hired.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """

        for holiday in self.read(cr, uid, ids, ['employee_id'], context=context):
             obj_emp = self.pool.get('hr.employee')
             id = holiday['employee_id'][0]
             if not obj_emp._is_hired(cr, uid, [id])[id]:
                 return False
        return True

    def _check_remaining_days(self, cr, uid, ids, context=None):
        """
            Verify that the remaining days be bigger than zero.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
        remaining_days = self._function_get_total_days_remaining_days(cr, uid, ids, None, None,context)
        if remaining_days[ids[0]] and remaining_days[ids[0]] < 0:
                 return False
        return True

    def holidays_planning_confirm(self, cr, uid, ids, context=None):
         """
           Update the status of the planning to confirmed, to exist in valid employee
           to approve planning update the value of the approved field for with this value.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

        """
         approve_by = self._get_employees_who_approved_vacations(cr, uid, ids, context)
         if approve_by != None:
            employee_id = self.read(cr,uid,ids[0],['employee_id'])['employee_id']
            if employee_id and employee_id[0] in approve_by:
               approve_by.remove(employee_id[0])
            if len(approve_by) > 1 or len(approve_by) == 0:
               approve_by= None
            elif approve_by:
               approve_by = approve_by[0]
         return self.write(cr, uid, ids, {'state':'confirm', 'approve_by':approve_by},context)

    def holidays_planning_draft(self, cr, uid, ids, context=None):
        """
           Update the status of the planning to draft and the value of the field establishes approve_by falsely.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

        """
        return self.write(cr, uid, ids, {'state':'draft','approve_by': False},context)

    def holidays_planning_approved(self, cr, uid, ids, context=None):
        """
            If a valid employee to approve planning exists
            you update the status from the same one to approved.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :raise:  osv.except_osv If there does not exist a valid employee to approve planning
                        the system will require selecting an employee that can approve the plan.

        """
        approved_by = self.read(cr,uid,ids,['approve_by'])[0]['approve_by']
        if approved_by:
           if not context:
                context = {}
           context['approve_by'] = approved_by[0]
           return self._create_request(cr, uid,ids,context = context)
        else:
           raise osv.except_osv(_('Error'),_("Select the employee that will approve the plan!"))

    def holidays_planning_refuse(self, cr, uid, ids,context=None):
        """
            If a valid employee to refuse planning exists
            you update the status from the same one to refuse.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :raise:  osv.except_osv If there does not exist a valid employee to refuse planning
                        the system will require selecting an employee that can refuse the plan.

        """
        approved_by = self.read(cr,uid,ids,['approve_by'])[0]['approve_by']
        if approved_by:
            return self.write(cr, uid, ids, {'state': 'refuse'},context)
        else:
            raise osv.except_osv(_('Error'),_("Select the employee that will refuse the plan!"))

    _constraints = [
        (_check_business_days, 'Error! The number of business days must be less or equal to the maximum number of days to accumulate holiday.', []),
        (_check_end_date, 'Error! The end date must be at least 7 business days after the date start.', []),
        (_check_start_date_contract, 'Error! The start date be after the start date of the employees contract and the current date.', []),
        (_check_remaining_days,  "The number of remaining days must be greater or equal 0 !", ['remaining_days']),
        (_check_employee_id,  "The employee is not contrated",[]),
        (_check_new_record,"The record could not be added because the employee already has a vacation planning in this date range.", []),
       ]

    def _get_default_vacation_responsible(self, cr, uid, context=None):
         """
            Return the values of the field by default approve_by.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param context: additional data from the view.

            :return: Returns the employees that can approve the planning on a vacation.

        """
         list_employee_ids = self._get_employees_who_approved_vacations(cr, uid)
         return list_employee_ids[0] if len(list_employee_ids)==1 else None

    _defaults = {
        'date_start': lambda self, cr, uid, c: self.pool.get('df.hr.holidays.vacation.planning')._function_get_date_starting(cr, uid, 'df.hr.holidays.vacation.planning', context=c),
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.hr.holidays.vacation.planning', context=c),
        'state':"draft",
        'employee_function': lambda self, cr, uid, context:self._employees_function(cr, uid, None, None, None, context),
        'approved_by_function': lambda self, cr, uid, context:self._approved_by_function(cr, uid, None, None, None,context),
        'approve_by':_get_default_vacation_responsible,
        }

df_hr_holidays_vacation_planning()


#----------------------
#    General methods
#----------------------

def employees_function(self, cr, uid, ids, field, arg, context=None):
        """
             Return employees contracts than belong to the user logged
             that his work contract is undetermined or determined that he accumulates vacations.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments
            :param context: additional data from the view.

            :return:
                * String lists of the ids of the employees.
            If the ids list is not empty

                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees.

        """
        res=[]
        emp=self.pool.get('hr.employee')
        obj_contract = self.pool.get('hr.contract')
        hired_employees=emp._get_hired_employees(cr, uid, ids)
        employees_current_user = emp._get_subordinate_employees_current_user(cr, uid, context = context)
        for e in employees_current_user:
            active_contract_id = obj_contract.search(cr,uid,[('employee_id','=',e),'|',('contract_code','=','1'),('accumulate_holidays','=',True)])
            if e in hired_employees and active_contract_id:
                res.append(e)
            else: continue
        if not ids:
            return str(res)
        else:
            return dict((var_id, str(res)) for var_id in ids)

def get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id):
    """
        Return the quantity of labored days between two dates for an employee

        :param self: the self object of class Python,
        :param cr: the current row, from the database cursor,
        :param uid: the current user’s ID. This parameter is currently not used as every
            operation to get data is made as super admin. Though, it could be usefull later.
        :param date_start: Starting date of the period to have in account.
        :param date_end: Date of end of the period to have in account.
        :param emp_id: ID of the model employee.
        :param context: additional data from the view.

        :return: The quantity of labored days between two dates for an employee

    """
    start = datetime.strptime(date_start,"%Y-%m-%d")
    end = datetime.strptime(date_end,"%Y-%m-%d")
    business_days = 0.0
    if emp_id:
        obj_emp = self.pool.get('hr.employee')
        contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
        if contract_id:
            job_id=self.pool.get('hr.contract').read(cr,uid,contract_id,['job_id'])['job_id']
            if job_id:
                work_day_off=self.pool.get('hr.job').read(cr,uid,job_id[0],['work_day_off'])['work_day_off']
            read = self.pool.get('hr.contract').read(cr,uid,contract_id,['work_time_daily','working_hours'])
            work_schedule_id = read['working_hours'][0]
            while start <= end:
                shift_ids = df_hr_job_schedule.get_shift_date(self,cr, uid, work_schedule_id, str(start.date()))
                if shift_ids and shift_ids[0]:
                    worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_ids[0],['worked_time'])['worked_time']
                    if worked_time != 0 or work_day_off:
                        business_days += 1
                start+=timedelta(days=1)
    else:
        business_days = 0.0
    return business_days

class df_hr_holidays_vacation_request(osv.osv):
    """
        Desoft's solution to manage the request of the vacations of the company employees
    """
    _name = "df.hr.holidays.vacation.request"
    _description = "Vacation request"

    def _get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id):
        """
            Return the quantity of labored days between two dates for an employee

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the model employee
            :param context: additional data from the view.

            :return: Once an auxiliary show was called

            """
        return get_number_of_day_worker(self, cr, uid, date_start, date_end, emp_id)

    def _function_get_date_starting(self, cr, uid, args, context=None):
        """
            Return the starting date the employee once the record was associated
            to validates to split of whom he can make the request of his vacations.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: Starting date the employee once the record was associated
            to validates to split of whom he can make the request of his vacations

        """
        res = {}
        employee_id = self.pool.get('hr.employee')._employee_default_get(cr, uid),
        list_ids = self.search(cr, uid,[('employee_id','in',employee_id[0])] , order='id', context=context)
        date_fin = time.strftime("%Y-%m-%d")
        for tmp in self.browse(cr, uid, list_ids, context=context):
            date_fin = tmp.date_end
        return date_fin

    #Day to discount

    def get_total_days_to_discount(self, cr, uid, date_start, date_end, emp_id,context=None):
        """
             Adding up days to deduct to an employee according to his work schedule.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param date_start: Starting date of the period to have in account.
            :param date_end: Date of end of the period to have in account.
            :param emp_id: ID of the employee.
            :param context: additional data from the view.

            :return: Total from days to deduct

        """
        if emp_id:
            obj_emp = self.pool.get('hr.employee')
            contract_id = obj_emp.read(cr,uid,emp_id,['contract_id'])['contract_id'][0]
            read = self.pool.get('hr.contract').read(cr,uid,contract_id,['work_time_daily','working_hours'])
            worked_time = 0
            work_schedule_id = read['working_hours'][0]
            work_time_daily = read['work_time_daily']
            shift_ids = df_hr_job_schedule.get_shifts_rank_dates_no_free(self,cr, uid, work_schedule_id, date_start, date_end, context)
            for shift_id in shift_ids:
                worked_time += self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id,['worked_time'])['worked_time']
            days_to_discount = worked_time/ work_time_daily
        else:
            days_to_discount = 0.0
        return days_to_discount

    def _function_get_total_days_to_discount(self, cr, uid, ids, field_name, args, context=None):
        """
             Return the value to the field days_to_discount.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total from days to deduct of the employee once the record was associated to.

        """
        res = {}
        for holiday in self.read(cr, uid, ids, ['id','date_start', 'date_end','employee_id'], context=context):
            res[holiday['id']] =  self.get_total_days_to_discount(cr, uid, holiday['date_start'],holiday['date_end'],holiday['employee_id'][0],context)
        return res

    def _employees_function(self, cr, uid, ids, field, arg, context=None):
        """
             Return employees contracts than belong to the user logged
             that his work contract is undetermined or determined that he accumulates vacations.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments
            :param context: additional data from the view.

            :return:
                * String lists of the ids of the employees.
            If the ids list is not empty

                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees.

        """
        if not context:
            context = {}
        context['all'] = True
        return employees_function(self, cr, uid, ids, field, arg, context=context)

    def _approved_by_function(self, cr, uid, ids, field, arg, context=None):
        """
            List the employees that can approve the request on a vacation

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field: Names of fields.
            :param arg: User defined arguments
            :param context: additional data from the view.

            :return:
                * String lists of the ids of the employees that can approve the planning on a vacation

            If the ids list is not empty

                dictionary with
                * keys: ID of model object
                * values: String lists of the ids of the employees that can approve the planning on a vacation
            """
        list = self._get_employees_who_approved_vacations(cr, uid)
        if ids:
            employee_id = self.read(cr,uid,ids[0],['employee_id'])['employee_id']
            if employee_id and employee_id[0] in list:
                list.remove(employee_id[0])
        value = str(list) if list else '[]'
        if ids:
            return dict((id, value) for id in ids)
        return value

    def _get_employees_who_approved_vacations(self, cr, uid, ids=None, context=None):
        """
            Return the employees that can approve the request on a vacation

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return:
                * List of associated employees the actual user that belongs to the groups
                 HR Approve vacation
        """
        list = []
        if not context:
            context = {}
        context['all'] = True
        if self.pool.get('res.users').current_user_belong_to_group(cr, uid, 'df_hr_holidays.group_df_hr_approve_vacation',context = context):
            list = self.pool.get('hr.employee')._get_employee_current_user(cr, uid,context = context)
        return list

    def _get_total_acumulate_days(self, cr, uid,employee_id, date_start,context=None,holiday_id = None):
        """
            Return the total of accumulated days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param employee_id: ID of the employee.
            :param holiday_id: ID of the planning on a vacation.
            :param date_start: Starting date of the actual planning.
            :param context: additional data from the view.

            :return: Accumulated days

        """
        res ={}

        if holiday_id:
            list_ids = self.search(cr, uid,[('employee_id','=',employee_id), ('id','<',holiday_id),('state','!=','refuse')] , context=context)
        else: list_ids = self.search(cr, uid,[('employee_id','=',employee_id),('state','!=','refuse')] , context=context)

        if list_ids:
            last = list_ids[len(list_ids)-1]
            acumulate_days = self.read(cr,uid,last,['remaining_days'])['remaining_days']
        elif employee_id:
            obj_sub = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
            contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'])['contract_id']
            obj_sub_ids = obj_sub.search(cr,uid,[('employee_id','=',employee_id),('contract_id','=',contract_id[0])])
            acumulate_days = obj_sub.read(cr, uid, obj_sub_ids[0], ['total_days_months'])['total_days_months']

        res['days_accrued'] = acumulate_days
        return res

    def _function_get_total_acumulate_days(self, cr, uid, ids, name, args, context=None):
        """
             Return the value to the field accumulated_days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total of days accumulated of the employee once the record was associated to.

        """
        res = {}
        for holiday in self.read(cr, uid, ids, ['id','company_id','employee_id','date_start', 'date_end'], context=context):
        # Get the latest planned vacation and from there calculate the difference in days
            res[holiday['id']] =  self._get_total_acumulate_days(cr, uid, holiday['employee_id'][0], holiday['date_start'], context, holiday['id'])['days_accrued']
        return res

    def _get_total_days_remaining_days(self, cr, uid, accumulated_days, days_to_discount,context=None):
        """
             Return the total of remaining days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param accumulated_days: Accumulated days.
            :param days_to_discount: Days to deduct.
            :param context: additional data from the view.

            :return: Total of remaining days of the employee

        """
        remaining_days = accumulated_days - days_to_discount
        return remaining_days

    def _function_get_total_days_remaining_days(self, cr, uid, ids, field_name, args, context=None):
        """
             Return the value to the field remaining_days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total of remaining days of the employee.

        """
        res = {}
        for holiday in self.browse(cr, uid, ids, context=context):
            accumulated_days = self._get_total_acumulate_days(cr, uid, holiday.employee_id.id, holiday.date_start, context, holiday.id )
            days_to_discount =  self.get_total_days_to_discount(cr, uid, holiday.date_start, holiday.date_end,holiday.employee_id.id)
            res[holiday['id']] = self._get_total_days_remaining_days(cr, uid, accumulated_days['days_accrued'], days_to_discount, context=context )
        return res

    #   Total of business days accumulated by employee

    def _function_get_total_business_days(self, cr, uid, ids, name, args, context=None):
        """
             Return the value to the field business_days.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Total of business days of the employee once the record was associated to.

        """
        res = {}
        for holiday in self.read(cr, uid, ids, ['id','date_start', 'date_end','employee_id'], context=context):
            business_days = self._get_number_of_day_worker(cr, uid, holiday['date_start'], holiday['date_end'],holiday['employee_id'][0])
            res[holiday['id']] =  business_days
        return res

    def unlink(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['employee_id'], context=context)
        for rec in self.browse(cr, uid, ids, context=context):
            if rec.state<>'draft' and rec.state != 'closed':
                raise osv.except_osv(_('Warning!'),_('You cannot delete a leave which is not in draft or closed state!'))
            if rec.type == 'pla':
                planning_id = self.pool.get('df.hr.holidays.vacation.planning').search(cr,uid,[('employee_id','=',rec.employee_id.id),('date_start','=',rec.date_start),('date_end','=',rec.date_end)])
                if planning_id and rec.date_start >= str(datetime.now()):
                   raise osv.except_osv(_('Error!'),_('Can not delete a request that is still in planning!'))
        super(df_hr_holidays_vacation_request, self).unlink(cr, uid, ids, context)
        for read in reads:
            status_changed = self.pool.get('hr.employee').read(cr, uid,read['employee_id'][0],['status_changed'])['status_changed']
            self.pool.get('hr.employee').write(cr, uid,[read['employee_id'][0]],{'status_changed': not status_changed},context)
        return True

    def write(self, cr, uid, ids,values, context=None):
        super(df_hr_holidays_vacation_request, self).write(cr, uid, ids,values, context=context)
        if 'state' in values and values['state'] == 'validate':
            reads = self.read(cr, uid, ids, ['employee_id'], context=context)
            for read in reads:
                status_changed = self.pool.get('hr.employee').read(cr, uid,read['employee_id'][0],['status_changed'])['status_changed']
                self.pool.get('hr.employee').write(cr, uid,[read['employee_id'][0]],{'status_changed': not status_changed},context)
        return True

    _columns = {
                'company_id': fields.many2one('res.company','Company', help="Name of entity"),
                'employee_id':fields.many2one('hr.employee','Employee', help="Name of Employee",required=True,domain="[('status','!=','not_hired'),('status','!=','in_hiring')]", ondelete="cascade"),
                'accumulated_days':fields.function(_function_get_total_acumulate_days, method=True, string='Accumulated days', type='float', help="Number of days accumulated time worked by the employee to enjoy the holidays.", store = True),
                'remaining_days':fields.function(_function_get_total_days_remaining_days, string='Remaining days', type='float', store = True, help="Days with whom the employee has to plan them as holidays."),
                'days_to_discount':fields.function(_function_get_total_days_to_discount, string='Days to discount', type='float', store = True, help="Number of days to deduct in worked time and money for vacations."),
                'reporting_date': fields.date('Reporting date', required=True, help="Date of reporting"),
                'date_start': fields.date('Start date', required=True, help="Date of commencement of the holiday"),
                'date_end': fields.date('End date', required=True, help="Date of end of the holiday"),
                'state': fields.selection([('draft', 'New'), ('confirm', 'Waiting Approval'), ('refuse', 'Refused'),
                                           ('validate1', 'Waiting Second Approval'), ('validate', 'Approved'), ('cancel', 'Cancelled'),('closed', 'Closed'),('paid', 'Paid')],
                                          'State',  ondelete="cascade",readonly=True, help='The state is set to \'Draft\', when a holiday request is created.\
                                          \nThe state is \'Waiting Approval\', when holiday request is confirmed by user.\
                                          \nThe state is \'Refused\', when holiday request is refused by manager.\
                                          \nThe state is \'Approved\', when holiday request is approved by manager.\
                                          \nThe state is \'Closed\', when holiday request is closed by manager.'),
                'user_id':fields.related('employee_id', 'user_id', type='many2one', relation='res.users', string='User', store=True),
                'employee_function':fields.function(_employees_function,method=True,type='char'),
                'approved_by_function':fields.function(_approved_by_function,method=True,type='char'),
                'approve_by1': fields.many2one('hr.employee', 'Immediate boss', invisible=False, help="Employee belonging to the group manager HR Approve vacation ."),
                'approve_by2': fields.many2one('hr.employee', 'Authorized Superior', invisible=False, help="Employee belonging to the group HR Approve vacation ."),
                'parent_id': fields.many2one('df.hr.holidays.vacation.request', 'Parent'),
                'linked_request_ids': fields.one2many('df.hr.holidays.vacation.request', 'parent_id', 'Linked Requests',),
                'type':fields.selection([
                    ('unp','Unpostponable'),
                    ('pla','Planned')],'Cause', select=True, readonly=True, required=True),
                'paid':fields.boolean('Paid'),
                'business_days':fields.function(_function_get_total_business_days, string='Business days', type='float', store = True,help="Business day between the start date and the end date."),
                'to_enjoy':fields.boolean('To enjoy'),
            }

    def _check_start_date_pay_period(self, cr, uid, ids, context=None):
         """
            End of the last closed period verifies that the starting date of the request be posterior to date.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user's ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
         """
         for holiday in self.read(cr, uid, ids, ['date_start','employee_id'], context=context):
             if holiday['employee_id'] and holiday['date_start']:
                obj = self.pool.get('df.hr.pay.period')
                if obj:
                    list_ids = obj.search(cr, uid, [('state','=','closed')])
                    if list_ids:
                        last = list_ids[len(list_ids)-1]
                        end_date = obj.read(cr, uid, last, ['end_date'])
                        if datetime.strptime(holiday['date_start'], "%Y-%m-%d").date() <= datetime.strptime(end_date['end_date'], "%Y-%m-%d").date():
                            return False
         return True

    def _check_acumulated_days(self, cr, uid, ids, context=None):
        """
            Verify that I have the contract of the employee days accumulated in the holidays subsidiary ledger.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
         """
        obj = self.browse(cr,uid,ids[0])
        contract_id = self.pool.get('hr.employee').read(cr,uid,obj.employee_id.id,['contract_id'])['contract_id']
        result = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr, uid, [('employee_id','=',obj.employee_id.id),('contract_id','=',contract_id[0])],context=context)
        if result and self.pool.get('df.hr.holidays.subsidiary.ledger.employee').browse(cr, uid, result[0]).total_days_months == 0:
            return False
        return True

    def _check_dates_reporting(self, cr, uid, ids, context=None):
        """
            Verify that the date of report this in the one valid status
            between the starting date and 7 later days to this.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
         """
        dates_start = self.read(cr, uid, ids,['date_start'], None)
        reporting_dates = self.read(cr, uid, ids,['reporting_date'], None)
        for date_start in dates_start:
            range =  datetime.strptime(date_start['date_start'],"%Y-%m-%d")+ timedelta(days=7)
            for reporting_date in reporting_dates:
                if datetime.strptime(reporting_date['reporting_date'],"%Y-%m-%d") > range:
                    return False
        return True

    def _check_remaining_days(self, cr, uid, ids, context=None):
        """
            Verify that the remaining days be bigger or the same as zero.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
        holiday = self.browse(cr,uid,ids[0],context)
        accumulated_days = self._get_total_acumulate_days(cr, uid, holiday.employee_id.id,holiday.date_start, context,holiday.id)['days_accrued']
        days_to_discount =  self.get_total_days_to_discount(cr, uid, holiday.date_start, holiday.date_end,holiday.employee_id.id)
        remaining_days = self._get_total_days_remaining_days(cr, uid, accumulated_days, days_to_discount,context)
        if remaining_days and remaining_days< 0:
             return False
        return True

    def _check_new_record(self, cr, uid, ids, context=None):
        """
            Verify that two requests not exist for a same employee in status of underhand dates.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
        for holiday in self.browse(cr,uid,ids,context):
            start_date = datetime.strptime(holiday.date_start,"%Y-%m-%d")
            end_date = datetime.strptime(holiday.date_end,"%Y-%m-%d")
            list_ids = self.search(cr,uid,[('id','!=',holiday.id),('employee_id','=',holiday.employee_id.id)],context=context)
            for holi in self.browse(cr,uid,list_ids,context):
                start = datetime.strptime(holi.date_start,"%Y-%m-%d")
                end = datetime.strptime(holi.date_end,"%Y-%m-%d")
                if start_date >= start and  start_date <= end:
                    return False
                if end_date >= start and  end_date <= end:
                    return False
                if start >= start_date and start <= end_date:
                    return False
                if end >= start_date and end <= end_date:
                    return False
        return True

    def _check_start_date_contract(self, cr, uid, ids, context=None):
         """
            Verify that the starting date not be previous to the starting date
            of the contract and than for a new request not be previous to the present-day date.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True or False
        """
         for holiday in self.read(cr, uid, ids, ['date_start','state','employee_id'], context=context):
             if holiday['employee_id'] and holiday['date_start']:
                contract_id = self.pool.get('hr.employee').read(cr, uid, holiday['employee_id'][0], ['contract_id'], context)
                if contract_id and contract_id['contract_id']:
                    date_start_contract = self.pool.get('hr.contract').read(cr, uid, contract_id['contract_id'][0], ['date_start'], context)
                    contract_year = datetime.strptime(date_start_contract['date_start'],"%Y-%m-%d").year
                    if contract_year == datetime.now().year:
                        if datetime.strptime(holiday['date_start'], "%Y-%m-%d") < datetime.strptime(date_start_contract['date_start'], "%Y-%m-%d"):
                            return False
                if holiday['state']=='draft':
                    if datetime.strptime(holiday['date_start'],"%Y-%m-%d").date() < datetime.date(datetime.now()):
                        return False
         return True

    _constraints = [
                    (_check_acumulated_days, "The employee has not accumulated days to request vacations!", []),
                    (_check_remaining_days, "The number of remaining days must be greater or equal 0 !", ['remaining_days']),
                    (_check_dates_reporting, 'Reporting date is not valid', []),
                    (_check_new_record,'The record could not be added because the employee already has a vacation request in this date range.', []),
                    (_check_start_date_pay_period,"'Error! The start date be after the end date of the last pay period close.", []),
                    (_check_start_date_contract, 'Error! The start date be after the start date of the employees contract.', []),
                   ]

    def onchange_dates(self,cr, uid, ids,reporting_date,date_start,date_end,employee_id,context=None):
        """
             Update the values of the reporting date, date end and accumulated days
             every time that the value of the date changes end of the date start.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param date_start: Starting date.
            :param date_end: End date.
            :param employee_id: ID of the employee.
            :param company_id: ID of the company.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field

        """
        year = datetime.strptime(date_start,"%Y-%m-%d").year
        if year < 1900:
           raise osv.except_osv(_('Error'),_("The year of the start date is outside a valid range!"))
        if reporting_date != date_start:
              reporting_date = date_start
        if date_end != date_start:
              date_end = date_start
        if employee_id:
            accumulated_days = self._get_total_acumulate_days(cr, uid,employee_id,date_start,context)
            return {'value':{'reporting_date':reporting_date,'date_end':date_end,'accumulated_days':accumulated_days['days_accrued']}}
        else:
            return {'value':{'reporting_date':reporting_date,'date_end':date_end}}

    def onchange_date_end(self,cr, uid, ids,employee_id,date_start,date_end,company_id,context=None):
        """
             Update the values of the business days, days to deduct, accumulated_days and remaining days
             each time than the values of the fields the employee_id and date_end change.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param date_start: Starting date.
            :param date_end: End date.
            :param employee_id: ID of the employee.
            :param company_id: ID of the company.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field

        """
        business_days = 0.0
        remaining_days = 0.0
        days_to_discount =0.0
        accumulated_days = {'days_accrued':0.0}
        if employee_id:
            contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'])['contract_id']
            result = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr, uid, [('employee_id','=',employee_id),('contract_id','=',contract_id[0])])
            if self.pool.get('df.hr.holidays.subsidiary.ledger.employee').browse(cr, uid, result[0]).total_days_months == 0.0:
                raise osv.except_osv(_('Error'),_("The employee has not accumulated days to request vacations!"))
            else:
                start_date = datetime.strptime(date_start,"%Y-%m-%d")
                end_date = datetime.strptime(date_end,"%Y-%m-%d")
                if date_start and date_end:
                    business_days = self.pool.get('res.company').workable_days_amount(cr, uid, company_id, start_date.year,start_date, end_date)
                    days_to_discount = self.get_total_days_to_discount(cr, uid,date_start,date_end,employee_id)
                    accumulated_days = self._get_total_acumulate_days(cr, uid,employee_id,date_start,context)
                    remaining_days = self._get_total_days_remaining_days(cr, uid, accumulated_days['days_accrued'], days_to_discount,context)
        return {'value':{'accumulated_days':accumulated_days['days_accrued'],'business_days':business_days,'remaining_days':remaining_days,'days_to_discount':days_to_discount}}

    def onchange_state_paid(self,cr, uid, ids,paid,context=None):
        """
             Update the status of the request on a vacation every time that the value of the field
             changes paid, paid if the value of the field is true, approved if it is false.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param paid: Value of the field paid.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: New value of the field

        """
        if paid:
           self.write(cr, uid, ids, {'state':'paid'},context)
           return {'value':{'state':'paid'}}
        self.write(cr, uid, ids, {'state':'validate'},context)
        return {'value':{'state':'validate'}}

    def set_to_draft(self, cr, uid, ids, context=None):
        """
             Initialize the shows of the workflow and update the status of the request in draft.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True

        """
        if self.read(cr, uid, ids[0],['paid'], None)['paid']:
           return False
        self.write(cr, uid, ids, {
            'state': 'draft',
            'approve_by1': False,
            'approve_by2': False,
        },context)
        wf_service = netsvc.LocalService("workflow")
        for id in ids:
            wf_service.trg_delete(uid, 'df.hr.holidays.vacation.request', id, cr)
            wf_service.trg_create(uid, 'df.hr.holidays.vacation.request', id, cr)
        to_unlink = []
        for record in self.browse(cr, uid, ids, context=context):
            for record2 in record.linked_request_ids:
                self.set_to_draft(cr, uid, [record2.id], context=context)
                to_unlink.append(record2.id)
        if to_unlink:
            self.unlink(cr, uid, to_unlink, context)
        return True

    def holidays_request_confirm(self, cr, uid, ids, context=None):
        """
           Update the status of the request to confirm, to exist in valid employee
           to approve request update the value of the approved field for with this value.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

        """
        approve_by = self._get_employees_who_approved_vacations(cr, uid, ids, context)
        if approve_by != None:
            employee_id = self.read(cr,uid,ids[0],['employee_id'])['employee_id']
            if employee_id and employee_id[0] in approve_by:
               approve_by.remove(employee_id[0])
            if len(approve_by) > 1 or len(approve_by) == 0:
               approve_by= None
            elif approve_by:
               approve_by = approve_by[0]
        return self.write(cr, uid, ids, {'state':'confirm','approve_by':approve_by},context)

    def holidays_request_validate(self, cr, uid, ids, context=None):
        """
            If a valid employee to approve request exists
            you update the status from the same one to validate1.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :raise:  osv.except_osv If there does not exist a valid employee to approve request
                        the system will require selecting an employee that can approve the plan.

        """
        approved_by = self.read(cr,uid,ids,['approve_by1'])[0]['approve_by1']
        if approved_by:
            if self.read(cr, uid, ids[0],['type'], None)['type'] == 'pla':
                self.write(cr, uid, ids, {'state':'validate'},context)
                self.holidays_timesheet(cr, uid, ids, context)
                data_holiday = self.browse(cr, uid, ids)
                holiday_ids = []
                for record in data_holiday:
                    holiday_ids.append(record.id)
                    wf_service = netsvc.LocalService("workflow")
                    for holiday_id in holiday_ids:
                        wf_service.trg_validate(uid, 'df.hr.holidays.vacation.request', holiday_id, 'confirm', cr)
                        wf_service.trg_validate(uid, 'df.hr.holidays.vacation.request', holiday_id, 'validate', cr)
            else:
                self.write(cr, uid, ids, {'state':'validate1'},context)
        else:
            raise osv.except_osv(_('Error'),_("Select the employee that will approve the request!"))
        return True

    def holidays_request_validate2(self, cr, uid, ids, context=None):
        """
            If a valid employee to approve request exists
            you update the status from the same one to validate.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :raise:  osv.except_osv If there does not exist a valid employee to approve request
                        the system will require selecting an employee that can approve the plan.

        """
        approved_by = self.read(cr,uid,ids,['approve_by2'])[0]['approve_by2']
        if approved_by:
            self.write(cr, uid, ids, {'state':'validate'},context)
            self.holidays_timesheet(cr, uid, ids, context)
            data_holiday = self.browse(cr, uid, ids)
            holiday_ids = []
            for record in data_holiday:
                holiday_ids.append(record.id)
                wf_service = netsvc.LocalService("workflow")
                for holiday_id in holiday_ids:
                    wf_service.trg_validate(uid, 'df.hr.holidays.vacation.request', holiday_id, 'confirm', cr)
                    wf_service.trg_validate(uid, 'df.hr.holidays.vacation.request', holiday_id, 'validate', cr)
                    wf_service.trg_validate(uid, 'df.hr.holidays.vacation.request', holiday_id, 'second_validate', cr)
        else:
            raise osv.except_osv(_('Error'),_("Select the employee that will approve the request!"))
        return True

    def holidays_timesheet(self, cr, uid, ids, context=None):
        return True

    def holidays_request_refuse(self, cr, uid, ids, approval, context=None):
        """
            If a valid employee to refuse request exists
            you update the status from the same one to refuse.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param approval: Indicate if it is the first or the second approval
            :param context: additional data from the view.

            :raise:  osv.except_osv If there does not exist a valid employee to refuse planning
                        the system will require selecting an employee that can refuse the plan.

        """
        if approval == 'first_approval':
             approved_by = self.read(cr,uid,ids,['approve_by1'])[0]['approve_by1']
             if approved_by:
                self.write(cr, uid, ids, {'state': 'refuse'},context)
                if self.read(cr, uid, ids[0],['type'], None)['type'] == 'pla':
                    self.holidays_cancel(cr, uid, ids, context=context)
             else:
                 raise osv.except_osv(_('Error'),_("Select the employee that will refuse the request!"))
        else:
            manager_rh =self.read(cr,uid,ids,['approve_by2'])[0]['approve_by2']
#            if manager_rh and validate_field_approve(self, cr, uid, manager_rh[0], 'request'):
            if manager_rh:
                self.write(cr, uid, ids, {'state': 'refuse'},context)
                self.holidays_cancel(cr, uid, ids, context=context)
            else:
                 raise osv.except_osv(_('Error'),_("Select the employee that will refuse the request!"))
        return True
#

    def holidays_request_closed(self, cr, uid, ids, context=None):
        """
            Update the status of the request to closed

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True

            :raise:  osv.except_osv To close a request approved this must be paid!.

        """
        if self.read(cr, uid, ids[0],['paid'], None)['paid']:
            self.write(cr, uid, ids, {'state':'closed'},context)
            self.holidays_cancel(cr, uid, ids, context=context)
            return True
        else:
            raise osv.except_osv(_('Error'),_("To close a request approved this must be paid!"))

    def holidays_cancel(self, cr, uid, ids, context=None):
        """
            The transition in the workflow realizes the cancelled status

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: True
        """
        for record in self.browse(cr, uid, ids):
            wf_service = netsvc.LocalService("workflow")
            for request in record.linked_request_ids or []:
                wf_service.trg_validate(uid, 'df.hr.holidays.vacation.request', request.id, 'cancel', cr)
        return True

    def holidays_request_print(self, cr, uid, ids, context=None):
        """
            Configure the action of the report to impress the request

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
        report = {}
        request_type = self.read(cr, uid, ids[0], ['type'], context=context)
        # Unpostponable requests
        if request_type['type'] == 'unp':
            report = {
                'type': 'ir.actions.report.xml',
                'report_name': 'df_hr_request_unp_report',
                'datas': {
                    'model':'df.hr.holidays.vacation.request',
                    'id': ids and ids[0] or False,
                    'ids': ids and ids or []
                },
                #'report_rml':addons.get_module_path("df_hr_holidays")+'/report/df_hr_holidays_unp_report.rml',
                'report_rml': 'addons/df_hr_holidays/report/df_hr_holidays_unp_report.rml',
                'context' : context,
                'nodestroy':True,
            }
        #Planned requests
        if request_type['type'] == 'pla':
            report = {
                'type': 'ir.actions.report.xml',
                'report_name': 'df_hr_request_pla_report',
                'datas': {
                    'model':'df.hr.holidays.vacation.request',
                    'id': ids and ids[0] or False,
                    'ids': ids and ids or []
                },
                #'report_rml':addons.get_module_path("df_hr_holidays")+'/report/df_hr_holidays_pla_report.rml',
                'report_rml': 'addons/df_hr_holidays/report/df_hr_holidays_pla_report.rml',
                'context' : context,
                'nodestroy':True,
            }

        return report

    _defaults = {
        'date_start': lambda self, cr, uid, c: self.pool.get('df.hr.holidays.vacation.request')._function_get_date_starting(cr, uid, 'df.hr.holidays.vacation.request', context=c),
        'date_end': lambda *a : time.strftime("%Y-%m-%d"),
        'reporting_date': lambda *a : time.strftime("%Y-%m-%d"),
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.hr.holiday.vacation.request', context=c),
        'state': 'draft',
        'user_id': lambda obj, cr, uid, context: uid,
        'employee_function': lambda self, cr, uid, context:self._employees_function(cr, uid, None, None, None, context),
        'approved_by_function': lambda self, cr, uid, context:self._approved_by_function(cr, uid, None, None, None, context),
        'to_enjoy':True,

    }

df_hr_holidays_vacation_request()

if ('on_holidays', 'On Holidays') not in df_hr_employee.STATUS:
    df_hr_employee.STATUS.append(('on_holidays', 'On Holidays'))

class hr_employee(osv.osv):
    """
        Class Employee of Desofts that he inherits for extension of the class Employee of OpenERP
        and that implements methods correlated to the administration of the vacations of the employee.
    """
    _inherit = 'hr.employee'

    def _get_vacation_employees(self, cr, uid, ids, context=None):
        """
            Return the list of employees with requests on a vacation.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: List of employees with requests on a vacation.

        """
        emp_ids = []
        for record in self.pool.get('df.hr.holidays.vacation.request').read(cr, uid,ids,['employee_id']):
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
               holidays = self.pool.get('df.hr.holidays.vacation.request').search(cr,uid,[('employee_id','=',id),('date_end','>=',today),('state','=','validate')])
               if holidays:
                   res[id] = 'on_holidays'
        return res

    def _function_get_total(self, cr, uid, ids,field_name=None, args = None, context=None):
        """
             Return the value to the fields vacation_day and amounts_day.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param field_name: Names of fields.
            :param args: User defined arguments
            :param context: additional data from the view.

            :return: dictionary with
             * keys: ID of model object
             * values: Totals of accumulated days and accumulated amount.

        """
        res = {}
        for employee in self.browse(cr,uid,ids,context=context):
            obj_sl = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
            list_sl_ids = obj_sl.search(cr, uid,[('employee_id', '=', employee.id),('contract_id', '=', employee.contract_id.id)], context=context)
            if list_sl_ids:
                value = 'total_days_months'
                if field_name[0] == 'amounts_day':
                    value = 'total_amounts_months'
                res[employee.id] = {field_name[0]:obj_sl.read(cr,uid,list_sl_ids[0],[value])[value]}
            else: res[employee.id] = {field_name[0]:0.0}
        return res

    def _employee_default_get(self, cr, uid):
        employee_id = self.search(cr, uid, [('user_id','=',uid)], context=None)
        return employee_id

    def _vacation_day_default_get(self, cr,uid, ids, field_name, args, context=None):
        employee = self.browse(cr, uid,  [('user_id', '=', uid)], context=context)
        return employee.vacation_day

    df_hr_employee.STATUS_STORE['df.hr.holidays.vacation.request'] = (_get_vacation_employees , ['date_start','date_end','state'], 10)

    _columns = {
                'status': fields.function(_get_status, string='Status', type='selection', selection= df_hr_employee.STATUS, store = df_hr_employee.STATUS_STORE),
                'vacation_day':fields.function(_function_get_total,multi='total', string='days accrued', type='float', help="Accrued vacation time in days or hours"),
                'amounts_day':fields.function(_function_get_total,multi='total', string='amounts accrued', type='float', help="The amount that the worker has been accrued"),
                'vacation_planning_ids':fields.one2many('df.hr.holidays.vacation.planning','employee_id','Vacation planning'),
                'vacation_request_ids':fields.one2many('df.hr.holidays.vacation.request','employee_id','Vacation request'),
    }

hr_employee()

class res_company(osv.osv):
    """
        Class Compañía of Desofts that he inherits for extension of the class OpenERP's Company
        and add fields Maximum of days to accumulate for holidays and Holidays Initial Charge Done to this.
    """
    _inherit = "res.company"

    _columns = {
                 'max_days_accum_holi': fields.integer('Maximum of days to accumulate for holidays'),
                 'holidays_initial_charge_done': fields.boolean('Holidays Initial Charge Done'),
                }
    _defaults = {
                 'max_days_accum_holi':24,
                 'holidays_initial_charge_done':False
                }
res_company()

class hr_contract(osv.osv):
    """
        Class Contract of Desofts that he inherits for extension of the class OpenERP's Contract
        and add the field accumulate_holidays to this.
    """

    _inherit = 'hr.contract'

    _columns = {
                 'accumulate_holidays': fields.boolean('Accumulate Holidays'),
               }

    _defaults = {
                 'accumulate_holidays': True,
                }

    def onchange_contract_type(self, cr, uid, ids, type_id, context=None):
        """
             The value of the field updates accumulate_holidays to true
             if the contract belongs to undetermined type.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param type_id: ID of the type of contract.
            :param context: additional data from the view.

            :return: dictionary with
                * key: Attribute value
                * values: dictionary with
                        * keys: Field of the model to update
                        * values: True

        """
        if not type_id:
            return {}
        res = super(hr_contract,self).onchange_contract_type(cr, uid, ids, type_id, context)
        contract_code = self.pool.get('hr.contract.type').read(cr, uid, type_id, ['code'])['code']
        if contract_code == '1':
            res['value']['accumulate_holidays'] = True
        return res

    def write(self, cr, uid, ids,values, context=None):
        if 'state' in values and  values['state'] == 'approved':
            read = self.read(cr,uid,ids[0],['type_id','accumulate_holidays'])
            type_code = self.pool.get('hr.contract.type').read(cr,uid,read['type_id'][0],['code'])['code']
            if type_code == '1' or read['accumulate_holidays']:
                emp_id = None
                if 'employee_id' in values:
                    emp_id = values['employee_id']
                else:
                    emp_id = self.browse(cr,uid,ids[0], context=context).employee_id.id

                subdidiary_id = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('employee_id','=',emp_id),('contract_id','=',ids[0])], context=context)
                if not subdidiary_id:
                      subsidiary_ledger_employee = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').create(cr,uid,{'contract_id':ids[0],
                                                                                                                             'employee_id':emp_id,
                                                                                                                             'total_days_months':0.0,
                                                                                                                             'total_amounts_months':0.0,
                                                                                                                            }, context=context)
                      date_start = self.read(cr,uid,ids,['date_start'], context=context)
                      subsidiary_ledger = self.pool.get('df.hr.holidays.subsidiary.ledger').create(cr, uid, {'subsidiary_ledger_employee_id':subsidiary_ledger_employee,
                                                                                                             'days_months':0.0,
                                                                                                             'amounts_months':0.0,
                                                                                                             'annotation_date':date_start[0]['date_start'],
                                                                                                             'operation':"initial",
                                                                                                             'state':"approved",
                                                                                                            }, context=context)
        return super(hr_contract, self).write(cr, uid, ids,values, context=context)

    def unlink(self, cr, uid, ids, context=None):
        for read in self.read(cr,uid,ids,['state']):
            if read['state'] == 'cancel':
                sub_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('contract_id','=',read['id']),'|',('holidays_to_be_payed','=',True),('payed_done','=',False)], context=context)
                res = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')._function_get_total_days_months(cr, uid, sub_ids)
                if sub_ids and res[sub_ids[0]] != 0.0:
                    raise osv.except_osv(_('Error'),_("You can't delete this contract because the employee has accumulated vacations. You have to pay the vacations.") )
        return super(hr_contract, self).unlink(cr, uid, ids,context=context)

hr_contract()

class df_hr_payroll_movement_wzd(osv.osv_memory):
    """
        Assistant class of the motion of payroll that it enables showing the data
        of the motion of payroll that is going to be created or modified.
    """
    _inherit = 'df.hr.payroll.movement.wzd'

    def approved_payroll_movement(self, cr, uid,ids, context=None):
        """
            It allows specifying if he wishes that they cancel off or not vacation
            to them when the motion of created payroll belongs to guy it descends
            to the employee and the employee has days of accumulated vacations.

            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param ids: ids that referenced in the view.
            :param context: additional data from the view.

            :return: Action of the model df.hr.holidays.cancel.contract.wzd
        """
        result = super(df_hr_payroll_movement_wzd,self).approved_payroll_movement(cr, uid,ids, context)
        obj = self.browse(cr,uid,ids[0])
        if obj.type_id.code == '2' and (obj.contract_id.contract_code == '1' or obj.contract_id.accumulate_holidays):
            subsidiary_ledger_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('contract_id','=',obj.contract_id.id)])
            if subsidiary_ledger_ids:
                res = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')._function_get_total_days_months(cr, uid, subsidiary_ledger_ids)
                if subsidiary_ledger_ids and res[subsidiary_ledger_ids[0]] != 0.0:
                    context = {}
                    context['action_result'] = result
                    context['contract_id'] = obj.contract_id.id
                    models_data = self.pool.get('ir.model.data')
                    # Get form and tree views
                    form_view = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holidays_cancel_contract_wzd_view_form')
                    return  {
                             'name':_("Notificación"),
                             'context':context,
                             'view_type': 'form',
                             'view_mode': 'form',
                             'res_model': 'df.hr.holidays.cancel.contract.wzd',
                             'view_id': False,
                             'views': [(form_view and form_view[1] or False, 'form')],
                             'type': 'ir.actions.act_window',
                             'target': 'new',
                    }
        return result

df_hr_payroll_movement_wzd()
