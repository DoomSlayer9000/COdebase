# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import time
import datetime
from tools.translate import _
import pooler
from df_hr import df_hr_contract

class df_hr_init_config(osv.osv_memory):
    """ Wizard that is launched when this module is installed in order to configure company parameters """
    _inherit = 'df.hr.init.config'

    _columns = {
        'work_day_amount':fields.integer('Worked Days Amount(Average)'),
        'work_time_daily':fields.float('Worked Hours Daily'),
        'work_time_month':fields.float('Worked Hours Monthly(Average)'),
        'schedule_pay': fields.selection(df_hr_contract.SCHEDULE_PAY, 'Scheduled Pay', select=True),
    }

    def _get_default_schedule_pay(self, cr, uid, context=None):
         """ Default schedule pay"""
         return self.pool.get('res.users').browse(cr,uid,uid).company_id.schedule_pay

    _defaults = {
        'work_time_daily':lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_time_daily'])['work_time_daily'],
        'work_time_month':lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_time_month'])['work_time_month'],
        'work_day_amount': lambda self, cr, uid, context: self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['work_day_amount'])['work_day_amount'],
        'schedule_pay':_get_default_schedule_pay,
    }

    def _update_installer(self, cr, uid, *args):
        action_id = self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'todo_df_wizard_init_config')[1],
        if isinstance(action_id, tuple):
            action_id = action_id[0]
        action = self.pool.get('ir.actions.todo').browse(cr,uid,action_id)
        if action.state == 'done':
            self.pool.get('ir.actions.todo').write(cr,uid,[action_id],{'state':'open'})

    def _update_employee_job(self, cr, uid, *args):
        cr.execute("UPDATE hr_employee SET department_id = null,position_id=null,job_id = null,status = 'not_hired'")
        cr.execute("UPDATE resource_resource SET active = False WHERE id in (select e.resource_id from hr_employee e)")
        cr.execute("UPDATE hr_job SET state ='vacancy',no_occupied_job = 0, no_vacancy_job = no_approved_job")
        job_ids = self.pool.get('hr.job').search(cr,uid,[])
        for id in job_ids:
           state_changed = self.pool.get('hr.job').read(cr,uid,id,['state_changed'])['state_changed']
           self.pool.get('hr.job').write(cr,uid,[id],{'state_changed':not state_changed})


    def onchange_company(self, cr, uid, ids, company_id, context=None):
        """ Updates fields values related to the company """
        result = super(df_hr_init_config,self).onchange_company(cr,uid,ids,company_id,context=context)
        if company_id and result and 'value' in result and result['value']:
            company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            result['value']['work_day_amount'] = company.work_day_amount
            result['value']['work_time_daily'] = company.work_time_daily
            result['value']['work_time_month'] = company.work_time_month
            result['value']['schedule_pay'] = company.schedule_pay
        return result

    def onchange_schedule_pay(self, cr, uid, ids,schedule_pay,work_time_month,work_day_amount,work_time_daily, context=None):
        """ Updates values related to the shedule pay """
        work_time = 0.0
        work_day = 0
        if schedule_pay == 'monthly':
            work_time = 190.6
            if work_time_month > 190.6:
                work_time = work_time_month
            work_day = 24
            if work_day_amount > 24:
                work_day = work_day_amount
        elif schedule_pay == 'biweekly':
            work_time = float(work_time_month)/2
            work_day = work_day_amount/2
        elif schedule_pay == 'weekly':
            work_time = float(work_time_month)/4
            work_day = work_day_amount/4
        else:
            work_time = work_time_daily
            work_day = 1
        return {'value':{'work_time_month':work_time,'work_day_amount':work_day}}

    def update_company(self, cr, uid, ids, context=None):
        """ Sets values to the company """
        result = super(df_hr_init_config,self).update_company(cr,uid,ids,context=context)
        obj= self.browse(cr,uid,ids[0])
        #New fields inherits
        vals = {}
        vals['work_day_amount'] = obj.work_day_amount
        vals['work_time_daily'] = obj.work_time_daily
        vals['work_time_month'] = obj.work_time_month
        vals['schedule_pay'] = obj.schedule_pay
        self.pool.get('res.company').write(cr,uid,[obj.company_id.id],vals, context=context)

    def execute(self, cr, uid, ids, context=None):
        """ Launch wizard next step """
        self.update_company(cr,uid,ids,context = context)
        return self.pool.get('ir.actions.act_window').for_xml_id(cr, uid, "df_hr", "action_df_wizard_init_config1")

df_hr_init_config()

class df_hr_init_config1(osv.osv_memory):
    _name = 'df.hr.init.config1'
    _inherit = 'res.config'

    def _get_years(self,cr,uid,context=None):
        res = []
        i = datetime.date.today().year-10
        while i <= datetime.date.today().year:
            res.append(tuple((str(i),str(i))))
            i = i + 1
        return res

    _columns = {
                 'company_id': fields.many2one('res.company', 'Company', required=True),
                 'year': fields.selection(_get_years,'Year',required=True),
                 'date_from': fields.date('Date From'),
                 'saturday_type': fields.selection([('first_sat_not_workable','First Saturday Not Workable'),('first_sat_workable','First Saturday Workable')],'Type',required=True),
                 'public_holiday_day_ids': fields.many2many('df.hr.classifier.day.off','df_hr_company_working_calendar_day_relation','company_id','day_id','Public Holiday Days'),
               }

    def on_change_year(self, cr, uid, ids, year, date, context=None):
        t = time.strptime(date,'%Y-%m-%d')
        date = datetime.date(int(year),t[1],t[2])
        date = str(date)
        return {'value':{'date_from':date}}

    def _default_days(self, cr, uid, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        company_id = user.company_id.id if user.company_id.id else None
        ids = []
        if company_id:
            for day in self.pool.get('res.company').browse(cr,uid,company_id).public_holiday_day_ids:
                ids.append(day.id)
        return ids

    def _default_years(self, cr, uid, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        return  user.company_id.year if user.company_id and user.company_id.year else str(datetime.date.today().year)

    def _default_saturday_type(self, cr, uid, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        return  user.company_id.saturday_type if user.company_id and user.company_id.saturday_type else 'first_sat_workable'

    def _default_date_from(self, cr, uid, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        return  user.company_id.date_from if user.company_id and user.company_id.date_from else str(datetime.date(datetime.date.today().year,1,1))

    _defaults = {
        'company_id':lambda self, cr, uid, context : context['company_id'] if context and 'company_id' in context else None,
        'year': _default_years,
        'saturday_type':_default_saturday_type,
        'date_from': _default_date_from,
        'public_holiday_day_ids': _default_days,
    }

    def update_company(self, cr, uid, ids, context=None):
        obj= self.browse(cr,uid,ids[0])
        vals = {}
        vals['year'] = obj.year
        vals['saturday_type'] = obj.saturday_type
        vals['date_from'] = obj.date_from
        vals['public_holiday_day_ids'] = [(6,0,[ w.id for w in obj.public_holiday_day_ids])]
        self.pool.get('res.company').write(cr,uid,[obj.company_id.id],vals, context=context)

    def execute(self, cr, uid, ids, context=None):
        self.update_company(cr,uid,ids,context = context)
        action = {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'board.board',
            'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'board_hr_form')[1],
            'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'menu_hr_root')[1]
        }
        return action


df_hr_init_config1()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
