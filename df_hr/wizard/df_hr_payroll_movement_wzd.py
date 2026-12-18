# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import time
from tools.translate import _
import addons
from df_hr import df_hr_contract

class df_hr_payroll_movement_wzd(osv.osv_memory):
    """Wizard for saving data of payroll movements"""
    _name = 'df.hr.payroll.movement.wzd'

    def _get_type_code(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for obj in self.browse(cr, uid, ids, context=context):
            res[obj.id] = obj.type_id.code
        return res

    def _get_type_code_change(self, cr, uid, ids, context=None):
        return self.pool.get('df.hr.payroll.movement.wzd').search(cr, uid, [('type_id', 'in', ids)])

    _columns = {
         'contract_id': fields.many2one('hr.contract','Contract'),
         'employee_id': fields.many2one('hr.employee','Employee',required=True,ondelete='cascade'),
         'type_id': fields.many2one('df.hr.classifier.payroll.movement.type', 'Type'),
         'type_code': fields.function(_get_type_code, string='Type Code', type='char',
                                     store={
                                               'df.hr.payroll.movement.wzd': (lambda self, cr, uid, ids, c=None: ids, ['type_id'], 10),
                                               'df.hr.classifier.payroll.movement.type': (_get_type_code_change, ['code'], 10),
                                        }),
         'motive_id': fields.many2one('df.hr.classifier.payroll.movement.motive', 'Motive'),
         'date': fields.date('Date', help='Movement Effective Date.', required=True),
         'notes': fields.text(string='Notes'),
#         --------------------
         'job_id':fields.char('Job', size = 256),
         'working_hours_id': fields.char('Employee Working Schedule',size = 256),
         'position_id':fields.char('Position',size = 256),
         'department_id':fields.char('Department', size = 256),
         'dep_id': fields.many2one('hr.department','Department'),
         'salary_scale': fields.float('Scale Salary',digits=(6,2)),
         'basic_salary': fields.float('Basic Salary',digits=(6,2),help="Sum of the scale salary plus the additional pays included in basic."),
         'total_salary': fields.float('Total Salary',digits=(6,2),help="Sum of the scale salary plus all the additional pays."),
         'salarial_group_id': fields.char('Salary Group',size = 128),
         'method_pay': fields.selection(df_hr_contract.METHOD_PAY, 'Method Pay', select=True),
         'schedule_pay': fields.selection(df_hr_contract.SCHEDULE_PAY, 'Scheduled Pay', select=True),
         'occupational_cat_id': fields.char('Occupational Category',size = 128),
         'contract_type':fields.char('Contract Type', size = 256),
         'other_payment_ids': fields.many2many("df.hr.payroll.movement.other.payment","df_hr_payroll_movement_other_pay_rel","movement_id","other_pay_id", string='Other Payments'),
         'show_btn':fields.boolean('Show btn'),

         'work_time_daily':fields.float('Worked Hours Daily'),
         'work_time_month':fields.float('Worked Hours Monthly(Average)'),
         'work_day_month':fields.integer('Worked Days Monthly(Average)'),

    }

    def onchange_type(self, cr, uid,ids,type_id, context=None):
        """ Updates type code """
        if type_id:
            code = self.pool.get('df.hr.classifier.payroll.movement.type').browse(cr,uid,type_id).code
            return {'value':{'type_code':code}}
        else:
            return {}

    def fields_view_get(self, cr, uid, view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        if not context:
            context = {}
        result = super(df_hr_payroll_movement_wzd, self).fields_view_get(cr, uid, view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        if view_type == 'form' and 'fields' in result and 'type_id' in result['fields'] and 'default_show_btn' in context and not context['default_show_btn']:
            result['fields']['type_id']['domain'] = [('code','not in',('1','2'))]
            #result['fields']['motive_id']['domain'] = [('code','in',('1','2'))]
        return result

    def approved_payroll_movement(self, cr, uid,ids, context=None):
        """ Approves payroll movement and save data """
        obj = self.browse(cr,uid,ids[0])
        vals = {}
        vals['date'] = obj.date
        vals['type_id'] = obj.type_id.id
        vals['motive_id'] = obj.motive_id.id
        vals['notes'] = obj.notes
        vals['employee_id'] = obj.employee_id.id
        vals['contract_id'] = obj.contract_id.id
        vals['job_id'] = obj.job_id
        vals['working_hours_id'] = obj.working_hours_id
        vals['method_pay'] = obj.method_pay
        vals['schedule_pay'] = obj.schedule_pay
        vals['position_id'] = obj.position_id
        vals['department_id'] = obj.department_id
        vals['dep_id'] = obj.dep_id.id
        vals['occupational_cat_id'] = obj.occupational_cat_id
        vals['salarial_group_id'] = obj.salarial_group_id
        vals['salary_scale'] = obj.salary_scale
        vals['basic_salary'] = obj.basic_salary
        vals['total_salary'] = obj.total_salary
        vals['contract_type'] = obj.contract_type
        vals['work_time_daily'] = obj.work_time_daily
        vals['work_time_month'] = obj.work_time_month
        vals['work_day_month'] = obj.work_day_month

        movement_id = self.pool.get('df.hr.payroll.movement').create(cr,uid,vals, context=context)
        if 'default_other_payment_ids' in context and context['default_other_payment_ids']:
            list_ids =  context['default_other_payment_ids']
            self.pool.get('df.hr.payroll.movement').write(cr,uid,[movement_id],{'other_payment_ids':[(6,0,list_ids)]}, context=context)
        if context and 'contract_id' in context and 'contract_op' in context:
            if context['contract_op'] == 'approve':
                self.pool.get('hr.contract').write(cr,uid,[obj.contract_id.id],{'state':'approved'},context = context)
            elif context['contract_op'] == 'cancel':
                self.pool.get('hr.contract').write(cr,uid,[obj.contract_id.id],{'state':'cancel'},context = context)

        if obj.type_id.code == '1':
            self.pool.get('hr.employee').write(cr,uid,[obj.employee_id.id],{'active':True}, context=context)
            #In case the employee Administrator would be the one who approve the contract
            APPROVED_BY_NAME = obj.contract_id.approved_by.name.upper()
            ADMIN_NAMES = ['ADMIN','ADMINISTRATOR','ADMINISTRADOR']
            if APPROVED_BY_NAME in ADMIN_NAMES and uid == 1:
                 cont_ids = self.pool.get('hr.contract').search(cr,uid,[('employee_id','=',obj.contract_id.approved_by.id)],context=context)
                 if cont_ids:
                     self.pool.get('hr.contract').write(cr,uid,cont_ids,{'state':'cancel'},context=context)
                     self.pool.get('hr.contract').unlink(cr,uid,cont_ids,context=context)
                 self.pool.get('hr.employee').write(cr,uid,[obj.contract_id.approved_by.id ],{'active':False}, context=context)

            if not obj.employee_id.code:
                form_view = self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr', 'df_hr_employee_code_wzd_view_form')
                if not context:
                    context = {}
                context['default_employee_id'] = obj.employee_id.id
                context['default_photo'] = obj.employee_id.photo
                result = self.pool.get('hr.employee')._get_code_info(cr,uid,[obj.employee_id.id],context=context)[obj.employee_id.id]
                context['default_code_from_id_number'] = result['code_from_id_number']
                context['default_code_equal_id_card'] = result['code_equal_id_card']
                context['default_code_length'] = result['code_length']
                context['default_use_id_card'] = result['use_id_card']
                context['default_id_card_length'] = result['id_card_length']
                if result['code_from_id_number']:
                    identification_id = self.pool.get('hr.employee').read(cr,uid,obj.employee_id.id,['identification_id'],context=context)['identification_id']
                    code = identification_id[-result['code_length']:]
                    context['default_code'] = code
                    if result['code_equal_id_card']:
                        context['default_otherid'] = code
                return {
                          'name':_("Employee's info"),
                          'type': 'ir.actions.act_window',
                          'context':context,
                          'view_type': 'form',
                          'view_mode': 'form',
                          'res_model': 'df.hr.employee.code.wzd',
                          'views': [(form_view and form_view[1] or False, 'form')],
                          'target': 'new',
                       }

        elif obj.type_id.code == '2':
             #Loading default values for the working trajectory
             self.pool.get('hr.employee').write(cr,uid,[obj.employee_id.id ],{'active':False,'otherid':None, 'code':'','user_id':None}, context=context)
             dict_vals = {}
             dict_vals['movement_id'] = movement_id
             dict_vals['default_employee_id'] = obj.employee_id.id
             dict_vals['default_date_start'] = obj.contract_id.date_start
             list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', obj.employee_id.id), ('date', '<=', obj.date)], order="date desc", limit=1, context = context)
             if list_ids:
                 movement = self.pool.get('df.hr.payroll.movement').browse(cr, uid,list_ids[0])
                 if movement.type_id.code != '2':
                     dict_vals['default_date_start'] = movement.date

             dict_vals['default_date_end'] = obj.date
             dict_vals['default_job'] = obj.job_id
             dict_vals['default_entity'] = self.pool.get('res.users').browse(cr,uid,uid).company_id.name
             dict_vals['default_change'] = obj.motive_id.name
             dict_vals['default_function'] = ''
             models_data = self.pool.get('ir.model.data')
             # Get form and tree views
             form_view = models_data.get_object_reference(cr, uid, 'df_hr', 'df_hr_working_trajectory_wzd_view_form')
             return  {
                      'name':_('Working Trajectory'),
                      'context':dict_vals,
                      'view_type': 'form',
                      'view_mode': 'form',
                      'res_model': 'df.hr.employee.working.trajectory.wzd',
                      'view_id': False,
                      'views': [(form_view and form_view[1] or False, 'form')],
                      'type': 'ir.actions.act_window',
                      'target': 'new',
                    }
        return {
                  'type': 'ir.actions.act_window',
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'hr.contract',
                  'domain':[('employee_id.active','=',True)],
                  'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr', 'df_hr_contract_item_menu')[1]
               }

    def save_payroll_movement(self, cr, uid,ids, context=None):
        """ Save payroll movement data """
        obj = self.browse(cr,uid,ids[0])
        vals = {}
        vals['date'] = obj.date
        vals['type_id'] = obj.type_id.id
        vals['motive_id'] = obj.motive_id.id
        vals['notes'] = obj.notes
        vals['employee_id'] = obj.employee_id.id
        vals['contract_id'] = obj.contract_id.id
        vals['job_id'] = obj.job_id
        vals['working_hours_id'] = obj.working_hours_id
        vals['method_pay'] = obj.method_pay
        vals['schedule_pay'] = obj.schedule_pay
        vals['position_id'] = obj.position_id
        vals['department_id'] = obj.department_id
        vals['dep_id'] = obj.dep_id.id
        vals['occupational_cat_id'] = obj.occupational_cat_id
        vals['salarial_group_id'] = obj.salarial_group_id
        vals['salary_scale'] = obj.salary_scale
        vals['basic_salary'] = obj.basic_salary
        vals['total_salary'] = obj.total_salary
        vals['contract_type'] = obj.contract_type
        vals['work_time_daily'] = obj.work_time_daily
        vals['work_time_month'] = obj.work_time_month
        vals['work_day_month'] = obj.work_day_month

        movement_id = self.pool.get('df.hr.payroll.movement').create(cr,uid,vals, context=context)
        if 'default_other_payment_ids' in context and context['default_other_payment_ids']:
            self.pool.get('df.hr.payroll.movement').write(cr,uid,[movement_id],{'other_payment_ids':[(6,0,context['default_other_payment_ids'])]}, context=context)

        #Updating the contract
        values = {}
        if 'job' in context and context['job']:
             values['job_id'] = context['job']
        if 'other_payment' in context:
             if context['other_payment']:
                 values['other_payment_ids'] = [(6,0,context['other_payment'])]
             else:
                 values['other_payment_ids'] = [(6,0,[])]
        if values:
            self.pool.get('hr.contract').write(cr,uid,[obj.contract_id.id],values,context = context)

        #Updating the working trajectory
        dict_vals = {}
        if  obj.type_id.code == '2' or obj.type_id.code == '5': #Baja o Cambio de Cargo
             if  obj.type_id.code == '2':
                 self.pool.get('hr.employee').write(cr,uid,[obj.employee_id.id ],{'active':False,'otherid':None, 'code':'','user_id':None}, context=context)
             #Loading default values for the working trajectory
             dict_vals['default_employee_id'] = obj.employee_id.id
             dict_vals['default_date_start'] = obj.contract_id.date_start
             list_ids = self.pool.get('df.hr.payroll.movement').search(cr, uid, [('employee_id', '=', obj.employee_id.id), ('date', '<=', obj.date)], order="date desc", limit=1, context = context)
             if list_ids:
                 movement = self.pool.get('df.hr.payroll.movement').browse(cr, uid,list_ids[0])
                 if movement.type_id.code != '2':
                     dict_vals['default_date_start'] = movement.date
             dict_vals['default_date_end'] = obj.date
             dict_vals['default_job'] = self.pool.get('hr.job').name_get(cr,uid,[context['old_job'] if 'old_job' in context else contract.job_id.id])[0][1]
             dict_vals['default_entity'] = self.pool.get('res.users').browse(cr,uid,uid).company_id.name
             dict_vals['default_change'] = obj.motive_id.name
             dict_vals['default_function'] = ''
             dict_vals['movement_id'] = movement_id
             models_data = self.pool.get('ir.model.data')
             # Get form and tree views
             form_view = models_data.get_object_reference(cr, uid, 'df_hr', 'df_hr_working_trajectory_wzd_view_form')
             return  {
                      'name':_('Working Trajectory'),
                      'context':dict_vals,
                      'view_type': 'form',
                      'view_mode': 'form',
                      'res_model': 'df.hr.employee.working.trajectory.wzd',
                      'view_id': False,
                      'views': [(form_view and form_view[1] or False, 'form')],
                      'type': 'ir.actions.act_window',
                      'target': 'new',
                    }

        return self.pool.get('df.hr.payroll.movement').print_annexe(cr, uid, [movement_id], context=context)

df_hr_payroll_movement_wzd()

class df_hr_employee_working_trajectory_wzd(osv.osv_memory):
    """ Wizard for saving the working trajectory of the employee """

    _name = 'df.hr.employee.working.trajectory.wzd'
    _description = 'Employee Working Trajectory'

    _columns = {
        'employee_id': fields.many2one("hr.employee", "Employee",),
        'date_start': fields.date('From',),
        'date_end': fields.date('To'),
        'job':fields.char("Job", size=128),
        'entity':fields.char("Entity", size=128),
        'change':fields.char("Cause of the Change",size=254),
        'function':fields.char("Function", size=128),
    }

    def save_info(self, cr, uid,ids, context=None):
        """ Saves the working trajectory data """
        reads = self.read(cr,uid,ids[0],[])
        reads.pop('id')
        for key in reads.keys():
            if isinstance(reads[key],tuple):
               reads[key] = reads[key][0]
        self.pool.get('df.hr.employee.working.trajectory').create(cr,uid,reads, context=context)
        if context and 'movement_id' in context:
            if self.pool.get('df.hr.payroll.movement').browse(cr,uid,context['movement_id']).type_id.code != '2':
                return self.pool.get('df.hr.payroll.movement').print_annexe(cr, uid, [context['movement_id']], context=context)
        return {'type': 'ir.actions.act_window_close'}

df_hr_employee_working_trajectory_wzd()