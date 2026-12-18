#!/usr/bin/env python
#-*- coding: utf-8 -*-
'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import re
import time
from df_hr_base import *
from df_hr import *
import df_hr_shift_resource_calendar_change
import datetime
import os
from dateutil import relativedelta
from df_hr_base.df_hr_utils import _check_unique

class hr_action_reason(osv.osv):
    """Reason of the employee absences"""

    _inherit = "hr.action.reason"
    _columns = {
        'name': fields.char('Cause', size=64, required=True, help='Specifies the cause.'),
        'code': fields.char('Code', size=5, required=False, help='Specifies the code of the cause in three characters.'),
        'type': fields.selection([('deduct', 'Deduct'), ('no_deduct', 'No Deduct')], "Type"),
        'is_domain': fields.boolean("Is domain"),
        'to_be_pay': fields.boolean('To be pay', help='Specifies whether the cause is to be pay or not.'),
    }

    def _check_code(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('code',))


    _constraints = [
        (_check_unique, 'The cause must be unique!', ['name']),
        (_check_code, 'The code must be unique!', ['code'])
    ]

    _sql_constraints = [
        ('code_unique', 'unique(code)','The code must be unique!'),
        ('name_unique', 'unique(name)','The cause must be unique!'),
    ]
    _defaults = {
            'type': 'no_deduct',
            'is_domain':False,
            'to_be_pay':False,
    }

    _order = 'type'

    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        if not context or not context.get('reason_nc',False):
            domain = domain if domain else []
            domain.append(('code', '!=', 'NC'))
        return super(hr_action_reason, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)

    def search(self, cr, user, args, offset=0, limit=None, order=None, context=None, count=False):
        if not context or not context.get('reason_nc',False):
            args = args if args else []
            args.append(('code', '!=', 'NC'))
        return super(hr_action_reason, self).search(cr, user, args, offset, limit, order, context, count)

    def name_search(self, cr, user, name='', args=None, operator='ilike', context=None, limit=100):
        if not context or not context.get('reason_nc',False):
            args = args if args else []
            args.append(('code', '!=', 'NC'))
        return super(hr_action_reason, self).name_search(cr, user, name, args, operator, context, limit)

    def write(self, cr, uid, ids, vals,context=None):
        reads = self.read(cr, uid, ids, ['is_domain','to_be_pay'], context=context)
        for record in reads:
            if record['is_domain'] and 'type' not in vals and 'to_be_pay' not in vals:
                raise osv.except_osv(_('Error'), _("You can not modify this attendance cause because belongs to the domain's application!"))
        return super(hr_action_reason, self).write(cr, uid, ids,vals, context=context)


    def unlink(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['is_domain', ], context=context)
        for record in reads:
            if record['is_domain']:
                raise osv.except_osv(_('Error'), _("You can not delete this attendance cause because belongs to the domain's application!"))
        return super(hr_action_reason, self).unlink(cr, uid, ids, context=context)

hr_action_reason()

class df_hr_timesheet_incidence(osv.osv):
    """Employee's absences in a work shift"""

    _name = 'df.hr.timesheet.incidence'
    _description = "Incidences"
    _rec_name = 'reason_id'

    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee", required=True, ondelete='cascade'),
        'contract_id': fields.many2one('hr.contract',"Employee contract",required=True, ondelete='cascade'),
        'reason_id': fields.many2one('hr.action.reason', "Reason", required=True,ondelete="cascade"),
        'reason_code': fields.related('reason_id','code', type="char", string = "Reason Code",store=True),
        'reason_name': fields.related('reason_id','name', type="char", string = "Reason Name",store=True),
        'date': fields.date("Date", required=True),
        'quantity_hour': fields.float("Quantity of Hours", required=True),
        'attendance_id' : fields.many2one('df.hr.timesheet.attendance', 'Attendance',ondelete="cascade")
    }

    _order = 'employee_id,date'

    def onchange_values(self, cr, uid, ids,employee_id,reason_id,date,context=None):
        worked_time = 0.0
        code = ''
        if employee_id and date:
            contract_id = self.pool.get('hr.employee').read(cr,uid,employee_id,['contract_id'],context=context)['contract_id']
            if contract_id:
                shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id[0],date)
                if shift_id:
                    for read in self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id,['worked_time']):
                        worked_time += read['worked_time']
        if reason_id:
            code = str(self.pool.get('hr.action.reason').read(cr,uid,reason_id,['code'])['code'])
            if code not in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                return {}
        return {'value':{'quantity_hour':worked_time}}

    _defaults = {
                 'quantity_hour': 8.00,
                 'date': lambda *a: time.strftime("%Y-%m-%d"),
                }

    def create(self, cr, uid, vals,context=None):
        if vals.has_key('reason_id') and self.pool.get('hr.action.reason').read(cr,uid,vals['reason_id'],['code'])['code'] in 'IMP,AA,AI,LLTJ,LLTI,SAJ,SAI':
            cr.execute("SELECT now()")
            today_date = cr.fetchone()[0]
            today_date = datetime.datetime(today_date.year,today_date.month,today_date.day)
            if vals['date']>str(today_date):
               raise osv.except_osv(_('Error'),_("You can't create an incidence of attendance at a later date to today!"))
        if not vals.has_key('attendance_id') or not vals['attendance_id']:
            contract_id = self.pool.get('hr.employee').read(cr,uid,vals['employee_id'],['contract_id'])['contract_id']
            if contract_id:
                contract_id=contract_id[0]
                vals['contract_id']=contract_id
            attendance=self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract_id),('employee_id','=',vals['employee_id']),('date','=',vals['date'])])
            if attendance:
                vals['contract_id']=contract_id
                vals['attendance_id']=attendance[0]
        return super(df_hr_timesheet_incidence, self).create(cr, uid ,vals, context=context)

    def write(self,cr,uid,ids,vals,context=None):
        if vals.has_key('reason_id') and self.pool.get('hr.action.reason').read(cr,uid,vals['reason_id'],['code'])['code'] in 'IMP,AA,AI,LLTJ,LLTI,SAJ,SAI':
            cr.execute("SELECT now()")
            today_date = cr.fetchone()[0]
            today_date = datetime.datetime(today_date.year,today_date.month,today_date.day)
            if self.read(cr,uid,ids[0],['date'])['date']>str(today_date):
               raise osv.except_osv(_('Error'),_("You can't create an incidence of attendance at a later date to today!"))
        reads = self.read(cr, uid, ids, ['attendance_id'])
        timesheet_attendance_obj = self.pool.get('df.hr.timesheet.attendance')
        for read in reads:
            if read['attendance_id']:
                get_data = timesheet_attendance_obj.read(cr,uid,read['attendance_id'][0],['get_data'])['get_data']
                timesheet_attendance_obj.write(cr,uid,[read['attendance_id'][0]],{'get_data': not get_data}, context=context)
        return super(df_hr_timesheet_incidence, self).write(cr, uid, ids,vals,context)

    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        reads = self.read(cr, uid, ids, ['reason_code','employee_id','contract_id','date','attendance_id'])
        result = super(df_hr_timesheet_incidence, self).unlink(cr, uid, ids, context=context)

        timesheet_attendance_obj = self.pool.get('df.hr.timesheet.attendance')
        resource_calendar_obj = self.pool.get('resource.calendar')
        employee_obj = self.pool.get('hr.employee')

        company_id = self.pool.get('res.users')._get_company(cr,uid)
        use_watches_control_attendance = self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance']
        for read in reads:
            if read['attendance_id'] and timesheet_attendance_obj.browse(cr,uid,read['attendance_id'][0]):
                working_calendar_id = df_hr_shift_resource_calendar_change.get_employee_calendar_date(self,cr, uid,read['contract_id'][0],read['date'])
                if working_calendar_id:
                    attendance_type=resource_calendar_obj.read(cr,uid,working_calendar_id,['type'])['type']
                    if attendance_type!='f' and use_watches_control_attendance:
                        timesheet_attendance_obj.write(cr,uid,[read['attendance_id'][0]],{'processed': False}, context=context)
                    get_data = timesheet_attendance_obj.read(cr,uid,read['attendance_id'][0],['get_data'])['get_data']
                    timesheet_attendance_obj.write(cr,uid,[read['attendance_id'][0]],{'get_data': not get_data}, context=context)

            if read['reason_code'] and read['reason_code'] in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                status_changed = employee_obj.read(cr,uid,read['employee_id'][0],['status_changed'])['status_changed']
                employee_obj.write(cr,uid,[read['employee_id'][0]],{'status_changed': not status_changed}, context=context)

        # TODO- Don't know why this. Including in only one for statement. Modified by irabaza
        #for read in reads:
            #if read['reason_code'] and read['reason_code'] in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                #status_changed = self.pool.get('hr.employee').read(cr,uid,read['employee_id'][0],['status_changed'])['status_changed']
                #self.pool.get('hr.employee').write(cr,uid,[read['employee_id'][0]],{'status_changed': not status_changed}, context=context)

        return result

    def _check_new_incidence1(self, cr, uid, ids, context=None):
        for read in self.read(cr,uid,ids,['contract_id','date','id']):
            contract_id = read['contract_id'][0]
            date = read['date']
            incidence_ids=self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('id','!=',read['id']),('contract_id','=',contract_id),('date','=',date)])
            for incidence in self.pool.get('df.hr.timesheet.incidence').read(cr,uid,incidence_ids,['reason_code']):
                if incidence['reason_code'] and incidence['reason_code'] in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,RSM,LSS,CAR':
                    return False
        return True

    def _check_new_incidence2(self, cr, uid, ids, context=None):

        read = self.read(cr,uid,ids[0],['contract_id','date','quantity_hour','attendance_id'])
        contract_id = read['contract_id'][0]
        date = read['date']
        quantity_hour = read['quantity_hour']
        shift_id = False
        if not read['attendance_id']:
            shift_id = df_hr_shift_resource_calendar_change.get_employee_shift_date(self,cr,uid,contract_id,date)
        else:
            cr.execute('select a.shift_id from df_hr_timesheet_attendance a where a.id = %d' % read['attendance_id'][0])
            value = cr.fetchall()
            if value[0] and value[0][0]:
                shift_id = value[0]
        if shift_id:
            worked_time = 0.0
            for read in self.pool.get('resource.calendar.attendance').read(cr,uid,[shift_id[0]],['worked_time']):
                worked_time += read['worked_time']
            list_ids = self.search(cr,uid,[('id','!=',ids[0]),('contract_id','=',contract_id),('date','=',date)])
            sum_hours = 0.0
            if list_ids:
                for incidence in self.browse(cr,uid,list_ids):
                    if incidence.reason_code and incidence.reason_code not in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':
                        sum_hours += incidence.quantity_hour
            if worked_time > 0 and (quantity_hour > worked_time or sum_hours + quantity_hour > worked_time):
                return False
        return True

    def _check_new_incidence3(self, cr, uid, ids, context=None):
        read = self.read(cr,uid,ids[0],['contract_id','date','reason_id'])
        contract_id = read['contract_id'][0]
        date = read['date']
        if read['reason_id']:
            reason_code = self.pool.get('hr.action.reason').read(cr,uid,read['reason_id'][0],['code'])['code']
            list_ids = self.search(cr,uid,[('contract_id','=',contract_id),('date','=',date),('reason_code','=',reason_code)])
            return False if len(list_ids) > 1 else True
        return True

    def _check_saturdays(self, cr, uid, ids, context=None):
        read = self.read(cr,uid,ids[0],['reason_id','date'])
        if read['reason_id']:
            reason_code = self.pool.get('hr.action.reason').read(cr,uid,read['reason_id'][0],['code'])['code']
            date = datetime.datetime.strptime(read['date'], "%Y-%m-%d")
            if reason_code == 'S70' and date.weekday() != 5:
               return False
        return True

    _constraints = [
                     (_check_new_incidence1, 'You can not create or modify this incidence because in the selected date the employee is one the following states:[ On Holidays,Maternity License,Medical Certificate,Call Up,Interrupted]', []),
                     (_check_new_incidence2, 'The time of incidence must not be greater than the working time.', []),
                     (_check_new_incidence3, 'The incidence must be unique per day.', []),
                     (_check_saturdays, 'You must select a Saturday as day of the week.', []),
                   ]

df_hr_timesheet_incidence()

class df_hr_timesheet_electronic_mark(osv.osv):
    """Electronic marks of the employee in the arrival and departure of the shifts"""

    _name = 'df.hr.timesheet.electronic.mark'
    _rec_name = 'time'

    def _get_time(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        times=self.read(cr,uid,ids[0],['date_time'])['date_time']
        times=datetime.datetime.strptime(times, "%Y-%m-%d %H:%M:%S")
        hour=str(times.hour) if times.hour>=10 else "0"+str(times.hour)
        minute=str(times.minute) if times.minute>=10 else "0"+str(times.minute)
        second=str(times.second) if times.second>=10 else "0"+str(times.second)
        res[ids[0]]=hour+":"+minute+":"+second
        return res

    _columns = {
        'employee_id': fields.many2one('hr.employee', "Employee", required=True, ondelete='cascade'),
        'watch_id': fields.many2one('df.hr.watch', "Watch", required=True),
        'date_time': fields.datetime("Date and Time", required=True),
        'time': fields.function(_get_time, method=True,type = "char",
                                            store = {
                                                     'df.hr.timesheet.electronic.mark': (lambda self,cr,uid,ids,c=None: ids, ['date_time','processed'], 10),
                                                    }),
        'processed':fields.boolean('Processed', required=True),
        'contract_id': fields.many2one('hr.contract',"Employee contract", ondelete='cascade')
        }

    _defaults = {
                 'processed': False,
                 }

df_hr_timesheet_electronic_mark()

df_hr_employee.STATUS.append(('call_up', 'Call Up'))
df_hr_employee.STATUS.append(('interrupted', 'Interrupted'))

if ('on_holidays', 'On Holidays') not in df_hr_employee.STATUS:
    df_hr_employee.STATUS.append(('on_holidays', 'On Holidays'))
if ('license', 'Maternity License') not in df_hr_employee.STATUS:
    df_hr_employee.STATUS.append(('license', 'Maternity License'))
if ('med_certificate', 'Medical Certificate') not in df_hr_employee.STATUS:
    df_hr_employee.STATUS.append(('med_certificate', 'Medical Certificate'))

class hr_employee(osv.osv):
    _inherit = 'hr.employee'

    def fields_view_get(self, cr, uid, view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        company_id = self.pool.get('res.users')._get_company(cr, uid)
        read = self.pool.get('res.company').read(cr, uid, company_id, ['use_watches_control_attendance', 'pay_extra_hours', 'pay_nocturnity'])
        context['use_watch'] = read['use_watches_control_attendance']
        context['pay_extra_hours'] = read['pay_extra_hours']
        context['pay_nocturnity'] = read['pay_nocturnity']
        result = super(hr_employee, self).fields_view_get(cr, uid, view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        if 'name' in result:
            if view_type == 'form':
                result['name'] = _('Employee')
            else:
                result['name'] = _('Employees')
        return result

    def _get_employees(self, cr, uid, ids, context=None):
        emp_ids = []
        for record in self.pool.get('df.hr.timesheet.incidence').read(cr, uid,ids,['employee_id']):
            emp_ids.append(record['employee_id'][0])
        return emp_ids

    def _get_contract_employees(self, cr, uid, ids, context=None):
        emp_ids = []
        for read in self.pool.get('hr.contract').read(cr, uid, ids, ['employee_id']):
            emp_ids.append(read['employee_id'][0])
        return emp_ids

    def _get_status(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Sets particular method for the selected state.
        :param field_name: Name of the field
        :param arg: User defined argument
        :return:  Dictionary of values
        """
        res=super(hr_employee, self)._get_status(cr, uid, ids, field_name, arg, context)
        for id in ids:
            if res[id] != 'not_hired' and res[id] != 'in_hiring':
                incidence_obj = self.pool.get('df.hr.timesheet.incidence')
                incidence_ids = incidence_obj.search(cr,uid,[('employee_id','=',id),('contract_id','=', self.browse(cr,uid,id).contract_id.id),('date','=',time.strftime("%Y-%m-%d"))])
                if incidence_ids:
                    incidences = {'VAC':'on_holidays','CM':'med_certificate','CAR':'med_certificate','LM': 'license','LSS': 'license','RSM': 'license',
                                  'MM1':'call_up','MM2':'call_up','MA':'call_up','IL':'interrupted','IL60':'interrupted'}
                    for incidence in incidence_obj.browse(cr,uid,incidence_ids):
                        if incidence.reason_id.code and incidence.reason_id.code in incidences:
                            res[id] = incidences[incidence.reason_id.code]
        return res

    df_hr_employee.STATUS_STORE['df.hr.timesheet.incidence'] = (_get_employees , ['employee_id','reason_id','date'], 10)

    _columns = {
              'status': fields.function(_get_status, string='Status', type='selection', selection=df_hr_employee.STATUS, store=df_hr_employee.STATUS_STORE),
              'nocturnal_pay':fields.boolean('Nocturnal Pay')
    }

hr_employee()


class hr_contract(osv.osv):
    _inherit = 'hr.contract'

    def write(self, cr, uid, ids,values, context=None):
        reads = self.read(cr,uid,ids,['employee_id','reference_contract'], context=context)
        date_start_old = date_start_new = date_end_old = date_end_new = None
        if 'date_start' in values:
            date_start_old = self.browse(cr,uid,ids[0], context=context).date_start
            date_start_new = values['date_start']
        if 'date_end' in values:
            date_end_old = self.browse(cr,uid,ids[0], context=context).date_end
            date_end_new = values['date_end']
        to_return=super(hr_contract, self).write(cr, uid, ids,values, context=context)
        if ids:
            contract = self.browse(cr,uid,ids[0], context=context)

        state=False
        if 'state' in values:
            state = values['state']
        for read in reads:
            if state == 'approved' and  read['reference_contract']:
                self.pool.get('df.hr.watch.component').process_employee_attendances(cr,uid,read['employee_id'][0],context)
        if date_start_old:
            date_start_old = datetime.datetime.strptime(date_start_old,"%Y-%m-%d").date()
            date_start_new = datetime.datetime.strptime(date_start_new,"%Y-%m-%d").date()
            if date_start_old < date_start_new:
                list = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id),('date','>=',str(date_start_old)),('date','<',str(date_start_new))], context=context)
                self.pool.get('df.hr.timesheet.attendance').unlink(cr,uid,list, context=context)
            elif date_start_old > date_start_new:
                self.pool.get('df.hr.watch.component').generate_attendances_range(cr,uid,contract.employee_id.id,str(date_start_new),str(date_start_old),context)
        if date_end_old:
            date_end_old = datetime.datetime.strptime(date_end_old,"%Y-%m-%d").date()
            date_end_new = datetime.datetime.strptime(date_end_new,"%Y-%m-%d").date()
            if date_end_old < date_end_new:
                self.pool.get('df.hr.watch.component').generate_attendances_range(cr,uid,contract.employee_id.id,str(date_end_old),str(date_end_new),context)
            elif date_end_old > date_end_new:
                list = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id),('date','>',str(date_end_new)),('date','<=',str(date_end_old))], context=context)
                self.pool.get('df.hr.timesheet.attendance').unlink(cr,uid,list, context=context)
        if date_start_old or date_end_old:
            self.pool.get('df.hr.watch.component').process_employee_attendances(cr,uid,contract.employee_id.id,context)
        return to_return

hr_contract()

class res_company(osv.osv):
    _inherit = "res.company"
    _columns = {
                   'pay_extra_hours':fields.boolean('Pay Extra Hours'),
                   'pay_nocturnity':fields.boolean('Pay Nocturnity'),
                   'extra_hour_before':fields.integer('Minutes Before'),
                   'extra_hour_after':fields.integer('Minutes After'),
                   'extra_hour_max':fields.float('Max. Hours'),
                   'use_watches_control_attendance':fields.boolean('Use watches to control attendance'),
                   'watch_files_path':fields.char('Directory path of the output watch files', size=256, help='This is the path where the files read from the watches are located.The files must be of .DAT extension.'),
                   'watch_ids':fields.one2many('df.hr.watch', 'company_id', string="Watches"),
                }

    _defaults = {
                 'extra_hour_before':30,
                 'extra_hour_after':30,
                 'extra_hour_max':120,
                 }

    def write(self, cr, uid, ids, vals, context=None):
        models_data = self.pool.get('ir.model.data')
        menus_to_show = []
        menus_to_hide = []
        if 'use_watches_control_attendance' in vals:
            menu_item_file = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_import_file_item_menu')
            if not vals['use_watches_control_attendance']:
                menus_to_hide.append(menu_item_file[1])
                marking_schedules = self.pool.get('resource.calendar').search(cr,uid,[('type','=','m')])
                self.pool.get('resource.calendar').write(cr,uid,marking_schedules,{'type':'f'}, context=context)
                reads = self.read(cr, uid, ids, ['watch_ids'], None)
                vals['watch_files_path'] = None
                for record in reads:
                    self.pool.get('df.hr.watch').unlink(cr,uid,record['watch_ids'], context=context)
                    break
            else:
                menus_to_show.append(menu_item_file[1])
        if 'pay_extra_hours' in vals:
            menu_item_extra_hours = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_extra_hour_item_menu')
            if not vals['pay_extra_hours']:
                menus_to_hide.append(menu_item_extra_hours[1])
            else:
                menus_to_show.append(menu_item_extra_hours[1])
        if 'pay_nocturnity' in vals:
            menu_item_nocturnity = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_nocturnal_report_item_menu')
            menu_item_classifier_nocturnity = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_classifier_nocturnal_rank_item_menu')
            if not vals['pay_nocturnity']:
                menus_to_hide.append(menu_item_nocturnity[1])
                menus_to_hide.append(menu_item_classifier_nocturnity[1])
            else:
                menus_to_show.append(menu_item_nocturnity[1])
                menus_to_show.append(menu_item_classifier_nocturnity[1])

        menu_hider_item = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'menu_import_file_hide')
        if menus_to_hide:
            obj_hider = self.pool.get('ir.ui.menu.hider').browse(cr,uid,menu_hider_item[1],context = context)
            hidden_menus = [menu.id for menu in obj_hider.hidden_items if menu.id not in menus_to_hide]
            menus_to_hide += hidden_menus
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(6,0,menus_to_hide)]}, context=context)
        if menus_to_show:
            for menu in menus_to_show:
                self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(3,menu)]}, context=context)
        return super(res_company,self).write(cr,uid,ids, vals,context=context)

    def _check_watch_path(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['watch_files_path', 'use_watches_control_attendance'], None)
        pattern = ''
        if os.name == 'posix':
            pattern = '^/[\w\s\.-]+[/\w\s\.-]*$'
        else:
            pattern = '^[a-zA-Z]:[\a-zA-Z0-9_\.\s-]*'
        for read in reads:
            if read['use_watches_control_attendance']:
                directory_path = read['watch_files_path']
                if directory_path and not re.search(pattern, directory_path):
                    return False
        return True

    def _check_extra_hour_before(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['extra_hour_before'], None)
        for record in reads:
          if record['extra_hour_before'] > 120 or record['extra_hour_before'] < 0:
              return False
        return True

    def _check_extra_hour_after(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['extra_hour_after'], None)
        for record in reads:
          if record['extra_hour_after'] > 120 or record['extra_hour_after'] < 0:
              return False
        return True

    def _check_extra_hour_max(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['extra_hour_max'], None)
        for record in reads:
          if record['extra_hour_max'] > 240 or record['extra_hour_max'] < 0:
              return False
        return True

    def _check_use_watches_1(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['use_watches_control_attendance','watch_files_path'], None)
        for record in reads:
          if record['use_watches_control_attendance'] and not record['watch_files_path']:
              return False
        return True

    def _check_use_watches_2(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['use_watches_control_attendance','watch_ids'], None)
        for record in reads:
          if record['use_watches_control_attendance'] and not record['watch_ids']:
              return False
        return True

    _constraints = [
                      (_check_extra_hour_before, 'Value incorrect for the field: Extra Hours Before', []),
                      (_check_extra_hour_after, 'Value incorrect for the field: Extra Hours After', []),
                      (_check_extra_hour_max, 'Value incorrect for the field: Extra Hours Max', []),
                      (_check_watch_path, 'Value incorrect for the field: Directory path of the output watch files', []),
                      (_check_use_watches_1, 'Empty field: You must select a directory where to save the output watch files', []),
                      (_check_use_watches_2, 'Empty field: You must set at least one watch', []),
                   ]

res_company()

class resource_calendar(osv.osv):
    _inherit = "resource.calendar"

    def on_change_type(self, cr, uid, ids, type, context=None):
        if type == 'f':
            return {'value':{'watch_id':None}}
        return {}

    _columns = {
        'watch_id': fields.many2one('df.hr.watch', 'Watch',domain=[('role_id.code','=','1')])
    }

    def write(self, cr, uid, ids, vals, context=None):
        super(resource_calendar,self).write(cr, uid, ids, vals, context = context)
        if 'date_start' in vals:
            contract_ids = self.pool.get('hr.contract').search(cr,uid,[('working_hours','=',ids[0])],context = context)
            for cont in self.pool.get('hr.contract').browse(cr,uid,contract_ids,context = context):
                attend_ids = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('contract_id','=',cont.id),('employee_id','=',cont.employee_id.id)])
                for id in attend_ids:
                    shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,id,['shift_change'], context=context)['shift_change']
                    self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[id],{'shift_change':not shift_change}, context=context)
        return True

    def fields_view_get(self, cr, uid,view_id=None, view_type='tree', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        company_id = self.pool.get('res.users')._get_company(cr, uid)
        read = self.pool.get('res.company').read(cr, uid, company_id, ['use_watches_control_attendance'])
        attendance_watch = self.pool.get('df.hr.watch').search(cr,uid,[('role_id.code','=','1')])
        context['use_watch'] = True if read['use_watches_control_attendance'] and attendance_watch else False
        result = super(resource_calendar, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        if not context['use_watch'] and view_type=='search':
            val = result['arch'].decode('utf-8')
            index = val.find('<!--cut from here-->')
            end = val.find('<!--to here-->')
            if index>=0 and end>=0:
                val = val[:index]+val[end:]
            result['arch'] = val.encode('utf-8')
        return result

resource_calendar()
