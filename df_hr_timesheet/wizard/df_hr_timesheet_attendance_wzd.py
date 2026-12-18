#!/usr/bin/env python 
#-*- coding: utf-8 -*-
from osv import osv, fields
from tools.translate import _
import datetime
import time
import os
from df_hr_timesheet import  *
import re
import df_hr

MONTHS = [('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'),
         ('5', 'May'), ('6', 'June'), ('7', 'July'), ('8', 'August'), ('9', 'September'), 
         ('10', 'October'), ('11', 'November'), ('12', 'December')] 

class df_hr_timesheet_attendance_card_wzd(osv.osv):
    _name = 'df.hr.timesheet.attendance.card.wzd'
    _description = 'Attendance Card'
    _rec_name = 'employee_id'
    
    def _get_years(self,cr,uid,context=None):
        res = []
        i = datetime.date.today().year-10
        while i <= datetime.date.today().year:
            res.append(tuple((str(i),str(i))))
            i = i + 1
        return res    
    
    def _use_watch(self, cr, uid, ids, field_name=None, args=None, context=None):
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        res = {}.fromkeys(ids,self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance'])['use_watches_control_attendance'])
        return res
    
    def _use_id_card(self, cr, uid, ids, field_name=None, args=None, context=None):
        company_id = self.pool.get('res.users')._get_company(cr,uid)
        res = {}.fromkeys(ids,self.pool.get('res.company').read(cr,uid,company_id,['use_id_card'])['use_id_card'])
        return res

    def _load_attendances(self, cr, uid, ids , field_name=None, args=None, context=None):
        if context and 'emp_id' in context and context['emp_id'] and 'month' in context and 'year' in context: 
            emp_obj = self.pool.get('hr.employee').browse(cr,uid,context['emp_id'])
            if emp_obj.department_id and not emp_obj.department_id.account_id:
                raise osv.except_osv(_('Error'),_('The department has not set a cost center'))
            self.pool.get('df.hr.watch.component').process_employee_attendances(cr,uid,context['emp_id'],context)
            res = {}
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance','pay_extra_hours','pay_nocturnity'])
            use_watch = read['use_watches_control_attendance']
            pay_extra_hours = read['pay_extra_hours']
            pay_nocturnity = read['pay_nocturnity']
            list_ids = self.pool.get('df.hr.timesheet.attendance.wzd').search(cr,uid,[],context = context)
            if list_ids:
                self.pool.get('df.hr.timesheet.attendance.wzd').unlink(cr,uid,list_ids, context=context)
            date1 = datetime.datetime.strptime(context['year'] + '-' + context['month'] + '-01', "%Y-%m-%d")
            if int(context['month']) < 12 :
                date2 = datetime.datetime.strptime(context['year'] + '-' + str(int(context['month'])+1) + '-01', "%Y-%m-%d") 
                date2 = date2 - datetime.timedelta(days=1) 
            else:
                date2 = datetime.datetime.strptime(context['year'] + '-12-31',"%Y-%m-%d") 
                
            list_ids = []
            today = datetime.date.today()
            if today.month == int(context['month']) and today.year == int(context['year']):
                date2 = datetime.datetime.strptime(str(today),"%Y-%m-%d") 
            if date1.date() > today:
                res[ids[0]] = []
                return res 
            while date1 <= date2:
                vals = {'employee_id': context['emp_id'],'attendance_card_wzd_id': ids[0], 
                        'date': str(date1.date()),'extra_hour':0.0,
                        'worked_time':0.0,'nocturnal_report': None,
                        'extra_hour_id':None,'incidences': None,
                        'account_id': None,'shift_id': None,'contract_id':None}
                if date1.date() > today:
                    vals['worked_time'] = None
                att_id = self.pool.get('df.hr.timesheet.attendance').search(cr,uid,[('employee_id','=',context['emp_id']),('date','=', str(date1.date())),('processed','=',True),'|',('incidence_ids','=',False),('incidence_ids.reason_code','!=','NC')])
                if att_id:
                    att_id = att_id[0]
                    att = self.pool.get('df.hr.timesheet.attendance').browse(cr,uid,att_id)
                    vals['in_mark_id'] = att.in_mark_id.id if att.in_mark_id else None 
                    vals['out_mark_id'] = att.out_mark_id.id if att.out_mark_id else None
                    vals['attendance_id'] = att_id
                    vals['extra_hour_id'] = att.extra_hour_id.id if att.extra_hour_id else None
                    vals['incidences'] = att.incidences
                    vals['has_incidences'] = True if att.incidences else False
                    vals['worked_time'] = att.worked_time                    
                    vals['nocturnal_report'] = att.nocturnal_report
                    vals['account_id'] = att.account_id.id if att.account_id else None
                    vals['shift_id'] = att.shift_id.id if att.shift_id else None
                    vals['contract_id'] = att.contract_id.id if att.contract_id else None

                id = self.pool.get('df.hr.timesheet.attendance.wzd').create(cr,uid,vals, context=context)
                list_ids.append(id)
                date1 = date1 +  datetime.timedelta(days=1)         
            res[ids[0]] = list_ids
            return res
        return False
    
    _columns = {
        'name': fields.char('Name', size = 32,),        
        'employee_code': fields.char('Code', size = 16,),
        'employee_otherid': fields.char('Otherid',size=16),
        'employee_id': fields.many2one('hr.employee', "Employee", ondelete="cascade"),
        'edit' : fields.boolean('Edit'),
        'department_id': fields.related('employee_id','department_id', type="many2one",relation="hr.department", string = "Department"),
        'month': fields.selection(MONTHS,'Month',),
        'year': fields.selection(_get_years,'Year',),
        'use_watch': fields.function(_use_watch,method=True,type="boolean"),
        'use_id_card': fields.function(_use_id_card,method=True,type="boolean"),
        'attendance_ids': fields.one2many('df.hr.timesheet.attendance.wzd','attendance_card_wzd_id',"Attendances")
    }
    
    def _edit(self, cr, uid, context=None):    
        if self.pool.get('res.users').current_user_belong_to_group(cr, uid, ['base.group_hr_user','base.group_hr_manager'], context):
            return True
        return False
    
    def onchange_employee(self, cr, uid, ids, employee_id,month,year, context=None):
        if not context:
            context = {}
            
        res = {'value':{'department_id': None,'attendance_ids':None}}
        
        if employee_id:
            emp = self.pool.get('hr.employee').browse(cr,uid,employee_id)
            res['value']['department_id'] = emp.department_id.id
            res['value']['employee_otherid'] = emp.otherid
            res['value']['employee_code'] = emp.code
            res['value']['employee_id'] = employee_id
        
        if employee_id and month and year:
            month = ('0'+ month) if len(month) == 1 else month
            date = year+'-'+month+'-01'
            context['emp_id'] = employee_id
            context['month'] = month
            context['year'] = year
            
            if len(ids) > 0 :
                result = self._load_attendances(cr, uid, ids, context=context) 
                res ['value']['attendance_ids']= result[ids[0]]
        return res
    
    def onchange_code(self, cr, uid, ids, code, employee, context=None):
        res = {'value':{}}
        if code:
            employee_ids = self.pool.get('hr.employee').search(cr,uid,[('code','=',code)],context=context)
            res['value']['employee_id'] = employee_ids[0] if employee_ids else None
        return res
        
    
    def onchange_otherid(self, cr, uid, ids, otherid, context=None):        
        res = {'value':{}}
        if otherid:
            emps = self.pool.get('hr.employee').search(cr,uid,[('otherid','=',otherid)],context=context)
            res['value']['employee_id'] = emps[0] if emps else None
        return res
   
    def onchange_month_year(self, cr, uid, ids, employee_id,month,year,context=None):
        if not context:
            context = {}
        
        res = {'value':{}}
            
        if employee_id and month and year:
            context['emp_id'] = employee_id
            context['month'] = month
            context['year'] = year

            if len(ids) > 0 :
                res = self._load_attendances(cr, uid, ids, context=context)                
                res = {'value':{'attendance_ids': res[ids[0]]}}

        return res  
     
    _defaults = {
                 'edit' : lambda self, cr, uid, context: self._edit(cr, uid, context),
                 'employee_id' : lambda self, cr, uid, context : self.pool.get('hr.employee').search(cr,uid,[('user_id', '=', uid)],context=context)[0] if self.pool.get('hr.employee').search(cr,uid,[('user_id', '=', uid)],context=context) else None,
                 'department_id' :   lambda self, cr, uid, context : self.pool.get('hr.employee').read(cr,uid,self.pool.get('hr.employee').search(cr,uid,[('user_id', '=', uid)],context=context)[0], ['department_id'])['department_id'] if self.pool.get('hr.employee').search(cr,uid,[('user_id', '=', uid)],context=context) else None,
                 'employee_code' : lambda self, cr, uid, context : self.pool.get('hr.employee').read(cr,uid,self.pool.get('hr.employee').search(cr,uid,[('user_id', '=', uid)],context=context)[0], ['code'])['code'] if self.pool.get('hr.employee').search(cr,uid,[('user_id', '=', uid)],context=context) else None,
                 'month': lambda self, cr, uid, c: str(datetime.date.today().month), 
                 'year': lambda self, cr, uid, c: str(datetime.date.today().year),
                 'use_watch': lambda self, cr, uid, context: self.pool.get('res.company').read(cr,uid,self.pool.get('res.users')._get_company(cr,uid),['use_watches_control_attendance'])['use_watches_control_attendance'],
                 'use_id_card': lambda self, cr, uid, context: self.pool.get('res.company').read(cr,uid,self.pool.get('res.users')._get_company(cr,uid),['use_id_card'])['use_id_card'],
                }
    
    def default_get(self, cr, uid, fields_list, context=None):
        res = super(df_hr_timesheet_attendance_card_wzd, self).default_get(cr, uid, fields_list, context=context)
        ids = self.pool.get('df.hr.timesheet.attendance.card.wzd').search(cr,uid,[('name','=','Attendance Card')])
        res['id'] = ids[0] if ids else None
        
        context['emp_id'] = res['employee_id'] if res else None
        context['month'] = res['month'] if res else None 
        context['year'] = res['year'] if res else None

        if len(ids) > 0 :
            result = self._load_attendances(cr, uid, ids, context=context)  
            res['attendance_ids'] = result[ids[0]] if result else None

        return res
    
    def fields_view_get(self, cr, uid,view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type=='form':
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance','pay_extra_hours','pay_nocturnity'])
            context['use_watch'] = read['use_watches_control_attendance']
            context['pay_extra_hours'] = read['pay_extra_hours']
            context['pay_nocturnity'] = read['pay_nocturnity']
        result = super(df_hr_timesheet_attendance_card_wzd, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        return result
    
df_hr_timesheet_attendance_card_wzd()


class df_hr_timesheet_attendance_wzd(osv.osv):
    _name = 'df.hr.timesheet.attendance.wzd'
    _description = 'Attendance'
    _rec_name = 'employee_id'
    
    def get_weekday_name(self, cr, uid, weekday, context=None):
        _weekdays = {0:_('Mon'), 1:_('Tue'),2:_('Wed'), 3:_('Thu'), 4:_('Fri'), 5:_('Sat'), 6:_('Sun')}
        return _weekdays[weekday]
    
    def _get_date_info(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}.fromkeys(ids,{})
        for read in self.read(cr,uid,ids,['date']):
            res[read['id']] = {'date_info':None,'date_month':None,'date_year':None}
            if read['date']:
                date = datetime.datetime.strptime(read['date'], "%Y-%m-%d")
                res[read['id']]['date_info'] = self.get_weekday_name(cr, uid, date.weekday(), context=context)
                res[read['id']]['date_month'] = str(date.month)
                res[read['id']]['date_year'] = str(date.year)
        return res
    
    def _is_franc(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for id in ids:
            res[id] = False
            attendance_id = self.read(cr,uid,id,['attendance_id'])['attendance_id']
            if attendance_id:
                shift_id = self.pool.get('df.hr.timesheet.attendance').browse(cr,uid,attendance_id[0]).shift_id if attendance_id else False
                worked_time = 0.0
                if shift_id:
                    worked_time=self.pool.get('resource.calendar.attendance')._function_worked_time_shift(cr,uid,[shift_id.id])[shift_id.id]
                if worked_time==0:
                    res[id]=True
        return res    
         
    def _get_time_in(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for obj in self.browse(cr,uid,ids):
            res[obj.id] = None
            if obj.in_mark_id and not obj.franc:
                result = obj.in_mark_id._get_time(cr, uid,[obj.in_mark_id.id])
                res[obj.id] = result[obj.in_mark_id.id]
        return res
        
    def _get_time_out(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        for obj in self.browse(cr,uid,ids):
            res[obj.id] = None
            if obj.out_mark_id and not obj.franc:
                result = obj.out_mark_id._get_time(cr, uid,[obj.out_mark_id.id])
                res[obj.id] = result[obj.out_mark_id.id]     
        return res
    
    def onchange_value(self, cr, uid, ids, attendance_id, account_id, context=None):
        if attendance_id and account_id:
                if not context:
                    context = {}
                self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[attendance_id],{'account_id':account_id},context=context)
        return {'value':{}}
    
    _columns = {
        'attendance_card_wzd_id': fields.many2one('df.hr.timesheet.attendance.card.wzd',"Attendance Card", domain ="[('employee_id','=',employee_id)]"),
        'attendance_id': fields.many2one('df.hr.timesheet.attendance',"Attendance"),         
        'employee_id': fields.many2one('hr.employee',"Employee", required=True, ondelete='cascade'),
        'contract_id': fields.many2one('hr.contract',"Employee contract", ondelete='cascade'),
        'state': fields.related('contract_id','state',string="Employee contract state", type='char',size=64),
        'nocturnal_pay': fields.related('employee_id','nocturnal_pay', type="boolean", string = "Nocturnal pay",store=True),
        'account_id':fields.many2one('account.analytic.account',"Cost Center"),        
        'date': fields.date('Date', required=True),
        'date_info':fields.function(_get_date_info, type="char", string="Day",multi="_date_info"),
        'date_month':fields.function(_get_date_info,type="char", store = {
                                                                       'df.hr.timesheet.attendance.wzd': (lambda self,cr,uid,ids,c=None: ids, ['date',], 10), 
                                                                      },multi="_date_info"),
        'date_year':fields.function(_get_date_info,type="char",  store={
                                                                     'df.hr.timesheet.attendance.wzd': (lambda self,cr,uid,ids,c=None: ids, ['date',], 10),  
                                                                   },multi="_date_info"),
        'in_mark_id': fields.many2one('df.hr.timesheet.electronic.mark',"In mark"),
        'in_mark': fields.function(_get_time_in,type="char",string="In mark",method=True,),      
        'out_mark_id': fields.many2one('df.hr.timesheet.electronic.mark',"Out Mark"),
        'out_mark': fields.function(_get_time_out,type="char",string="Out mark",method=True,),  
        'incidences': fields.char(size=64,string="Incidences"),
        'shift_id':fields.many2one('resource.calendar.attendance',string = 'Shift'),
        'shift_change':fields.boolean('Shift Change'),
        'shift_name': fields.related('shift_id','name', type="char", string = "Shift"),        
        'in_time': fields.related('shift_id','hour_from', type="float",string = "In time"),
        'out_time': fields.related('shift_id','hour_to', type="float",string = "Out time"),
        'shift_work_time': fields.related('shift_id','worked_time',type="float",string = "Work time"),
        'worked_time': fields.float("Worked time"),
        'extra_hour_id': fields.many2one("df.hr.extra.hour",'Extra hours'), 
        'extra_hour': fields.related('extra_hour_id','quantity_hour', type="float", string = "Extra hours",store=True),
        'nocturnal_report': fields.float("Nocturnality",),
        'franc':fields.function(_is_franc,method=True,type="boolean",
                                                                 store = {
                                                                       'df.hr.timesheet.attendance.wzd': (lambda self,cr,uid,ids,c=None: ids, ['date','shift_id','shift_change'], 10), 
                                                                 }),
        'processed':fields.boolean('Processed', required=True),
        'has_incidences':fields.boolean('Has incidences',),        
    } 
    
    _defaults = {
                 'processed': False,
                 'shift_change' : False,
                 'worked_time':None
    }
        
    def fields_view_get(self, cr, uid,view_id=None, view_type='tree', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        if view_type=='tree':
            company_id=self.pool.get('res.users')._get_company(cr,uid)
            read = self.pool.get('res.company').read(cr,uid,company_id,['use_watches_control_attendance','pay_extra_hours','pay_nocturnity'])
            context['use_watch'] = read['use_watches_control_attendance']
            context['pay_extra_hours'] = read['pay_extra_hours']
            context['pay_nocturnity'] = read['pay_nocturnity']
        result = super(df_hr_timesheet_attendance_wzd, self).fields_view_get(cr, uid,view_id,view_type,context=context,toolbar=toolbar,submenu=submenu)
        return result
    
    def show_shift_change(self, cr, uid, ids, context=None):
        
        if not context:
            context = {}
        context.update({'default_employee_id': context['emp_id']})    
        context.update({'default_date': context['date']})
        context.update({'default_attendance_id': context['attendance_id']})
        
        models_data = self.pool.get('ir.model.data')
        
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_shift_change_wzd_view_form')
        return  {
              'name': _('Shift Change'),
              'context':context,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.shift.change.wzd',
              'view_id': False,
              'views': [(form_view and form_view[1] or False, 'form')],
              'type': 'ir.actions.act_window',
              'target': 'new',
            } 
     
    def add_incidences(self, cr, uid, ids, context=None):
                
        obj = self.browse(cr,uid,ids[0])
        cont = {}        
        cont.update({'attendance_card_wzd_id': obj.attendance_card_wzd_id.id})
        cont.update({'default_employee_id': context['emp_id']})    
        cont.update({'default_date': context['date']})
        cont.update({'default_quantity_hour': context['shift_work_time']})        
        cont.update({'default_attendance_id': context['attendance_id']})
        
        self.pool.get('df.hr.timesheet.incidence.wzd').unlink(cr,uid,self.pool.get('df.hr.timesheet.incidence.wzd').search(cr,uid,[]), context=context)
        
        models_data = self.pool.get('ir.model.data')
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_incidence_wzd_view_form')
        
        return  {
              'name': _('Incidence'),
              'context': cont,
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.hr.timesheet.incidence.wzd',
              'views': [(form_view and form_view[1] or False, 'form'),
                       ],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }
    
    def show_incidences(self, cr, uid, ids, context=None):        
        if not context:
            context = {}
        self.pool.get('df.hr.timesheet.incidence.wzd').unlink(cr,uid,self.pool.get('df.hr.timesheet.incidence.wzd').search(cr,uid,[]), context=context)
        self.pool.get('df.hr.timesheet.incidence.tree.wzd').unlink(cr,uid,self.pool.get('df.hr.timesheet.incidence.tree.wzd').search(cr,uid,[]), context=context)
        obj = self.browse(cr,uid,ids[0])
        inc_ids = [i.id for i in obj.attendance_id.incidence_ids] if obj.attendance_id else self.pool.get('df.hr.timesheet.incidence').search(cr,uid,[('employee_id','=',context['emp_id']),('date','=',context['date'])])
        new_ids=[] 
        for inc in inc_ids:
             reads=self.pool.get('df.hr.timesheet.incidence').read(cr,uid,inc,['employee_id','date','quantity_hour','reason_id','attendance_id'])
             attendance_id=False
             if reads['attendance_id']:
                 attendance_id=reads['attendance_id'][0]
             show_quantity_hour=True
             code = str(self.pool.get('hr.action.reason').read(cr,uid,reads['reason_id'][0],['code'])['code'])
             if code in 'VAC,LM,CM,MM1,MM2,MA,IL,IL60,CAR,LSS,RSM,S70':  
                 show_quantity_hour=False
             new_ids.append(self.pool.get('df.hr.timesheet.incidence.wzd').create(cr,uid,{'employee_id':reads['employee_id'][0],
                                                                        'date':reads['date'],
                                                                        'quantity_hour':reads['quantity_hour'],
                                                                        'show_quantity_hour': show_quantity_hour,
                                                                        'reason_id':reads['reason_id'][0],
                                                                        'attendance_id':attendance_id,
                                                                        'incidence_id':inc}, context=context))
        context.update({'default_incidence_ids': new_ids})
        context.update({'attendance_card_wzd_id': obj.attendance_card_wzd_id.id})
        models_data = self.pool.get('ir.model.data') 
               
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_incidence_tree_wzd_view_form')

        return  {
              'name': _('Incidences'),
              'view_type': 'form',
              'view_mode': 'form',
              'context': context,
              'res_model': 'df.hr.timesheet.incidence.tree.wzd',
              'views': [(form_view and form_view[1] or False, 'form'),
                       ],
              'type': 'ir.actions.act_window',
              'target': 'new',
            } 
    
    def delete_extra_hours(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        obj = self.browse(cr,uid,ids[0])
        self.pool.get('df.hr.extra.hour').unlink(cr,uid,obj.extra_hour_id.id,context)
        shift_change = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,context['attendance_id'],['shift_change'])['shift_change']
        self.pool.get('df.hr.timesheet.attendance').write(cr,uid,[context['attendance_id']],{'shift_change': not shift_change},context)
        return True
    
    def add_extra_hours(self, cr, uid, ids, context=None):        
        if not context:
            context = {}
        obj = self.browse(cr,uid,ids[0])
        context.update({'default_employee_id': context['emp_id']})
        context.update({'default_date': context['date']})        
        context.update({'default_contract_id': obj.contract_id.id})
        context.update({'attendance_card_wzd_id': obj.attendance_card_wzd_id.id})
        context.update({'attendance_id': context['attendance_id']})
            
        self.pool.get('df.hr.extra.hour.wzd').unlink(cr,uid,self.pool.get('df.hr.extra.hour.wzd').search(cr,uid,[]), context=context)
        
        models_data = self.pool.get('ir.model.data')        
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_extra_hour_wzd_view_form')

        return  {
              'name': _('Extra Hours'),
              'view_type': 'form',
              'view_mode': 'form',
              'context': context,
              'res_model': 'df.hr.extra.hour.wzd',
              'views': [(form_view and form_view[1] or False, 'form'),
                       ],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }       
        
    def edit_extra_hours(self, cr, uid, ids, context=None):        
        if not context:
            context = {}
        obj = self.browse(cr,uid,ids[0])
        context.update({'default_employee_id': context['emp_id']})
        context.update({'default_date': context['date']})
        context.update({'default_extra_hour_id': context['extra_hour_id']})
        reads=self.pool.get('df.hr.extra.hour').read(cr,uid,context['extra_hour_id'],['quantity_hour','hours_to_be_pay'])
        context.update({'default_quantity_hour': reads['quantity_hour']})
        context.update({'default_hours_to_be_pay': reads['hours_to_be_pay']})
        context.update({'attendance_card_wzd_id': obj.attendance_card_wzd_id.id})
        context.update({'attendance_id': context['attendance_id']})
            
            
        self.pool.get('df.hr.extra.hour.wzd').unlink(cr,uid,self.pool.get('df.hr.extra.hour.wzd').search(cr,uid,[]), context=context)
        
        models_data = self.pool.get('ir.model.data')        
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_extra_hour_wzd_view_form')

        return  {
              'name': _('Extra Hours'),
              'view_type': 'form',
              'view_mode': 'form',
              'context': context,
              'res_model': 'df.hr.extra.hour.wzd',
              'views': [(form_view and form_view[1] or False, 'form'),
                       ],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }          
        
    def show_nocturnal_reports(self, cr, uid, ids, context=None):        
        if not context:
            context = {}
        self.pool.get('df.hr.nocturnal.report.wzd').unlink(cr,uid,self.pool.get('df.hr.nocturnal.report.wzd').search(cr,uid,[]), context=context)
        self.pool.get('df.hr.nocturnal.report.tree.wzd').unlink(cr,uid,self.pool.get('df.hr.nocturnal.report.tree.wzd').search(cr,uid,[]), context=context)
        obj = self.browse(cr,uid,ids[0])
        noct_ids = [i.id for i in obj.attendance_id.nocturnal_report_ids]
        new_ids=[] 
        for noc in noct_ids:
             reads=self.pool.get('df.hr.nocturnal.report').read(cr,uid,noc,['employee_id','date','quantity_hour','nocturnal_rank_id','attendance_id'])
             new_ids.append(self.pool.get('df.hr.nocturnal.report.wzd').create(cr,uid,{'employee_id':reads['employee_id'][0],
                                                                        'date':reads['date'],
                                                                        'quantity_hour':reads['quantity_hour'],
                                                                        'nocturnal_rank_id':reads['nocturnal_rank_id'][0],
                                                                        'attendance_id':reads['attendance_id'][0],
                                                                        'nocturnal_report_id': noc}, context=context))
       
        context.update({'default_nocturnal_report_ids': new_ids})
        context.update({'attendance_card_wzd_id': obj.attendance_card_wzd_id.id})
        models_data = self.pool.get('ir.model.data') 
               
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_nocturnal_report_tree_wzd_view_form')

        return  {
              'name': _('Nocturnal Report'),
              'view_type': 'form',
              'view_mode': 'form',
              'context': context,
              'res_model': 'df.hr.nocturnal.report.tree.wzd',
              'views': [(form_view and form_view[1] or False, 'form'),
                       ],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }      
        
    def add_nocturnal_reports(self, cr, uid, ids, context=None):
        read = self.pool.get('df.hr.timesheet.attendance').read(cr,uid,context['attendance_id'],['employee_id'])
        if read['employee_id'] and not self.pool.get('hr.employee').read(cr,uid,read['employee_id'][0],['nocturnal_pay'])['nocturnal_pay']:            
            raise osv.except_osv(_('Error'), _("At the selected employee does not get paid nocturnality on the contract of this attendance."))
        if not context:
            context = {}
        obj = self.browse(cr,uid,ids[0])  
        context.update({'default_employee_id': context['emp_id']})
        context.update({'default_date': context['date']})        
        context.update({'default_attendance_id': context['attendance_id']})
        context.update({'attendance_card_wzd_id': obj.attendance_card_wzd_id.id})
            
            
        self.pool.get('df.hr.nocturnal.report.wzd').unlink(cr,uid,self.pool.get('df.hr.nocturnal.report.wzd').search(cr,uid,[]), context=context)
        
        models_data = self.pool.get('ir.model.data')        
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_nocturnal_report_wzd_view_form')

        return  {
              'name': _('Nocturnal Report'),
              'view_type': 'form',
              'view_mode': 'form',
              'context': context,
              'res_model': 'df.hr.nocturnal.report.wzd',
              'views': [(form_view and form_view[1] or False, 'form'),
                       ],
              'type': 'ir.actions.act_window',
              'target': 'new',
            }
        

df_hr_timesheet_attendance_wzd()
