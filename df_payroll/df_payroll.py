#-*- coding:utf-8 -*-
'''
Created on 15/08/2012

@author: bedael
'''
from osv import fields, osv
from tools.translate import _

import time
from datetime import datetime
from dateutil import relativedelta
from datetime import date as conv_date

import decimal_precision as dp
import netsvc

FORMAT_DATES = '%Y-%m-%d'

def intersectarListas(lista_a, lista_b):
    """
    Utils method for intersect two lists.

    @param lista_a: first list to intersect
    @param lista_b: second list to intersect

    @return: returns a list with the intersection of the two lists.
    """

    lista_nueva = []
    if not lista_a:
        pass
    elif not lista_b:
        pass
    else:
        for i in lista_a:
            for j in lista_b:
                if i == j:
                    if i not in lista_nueva:
                        lista_nueva.append(i)
    return lista_nueva

def diferenciaListas(lista_a, lista_b):
    """
    Utils method for get the difference of two lists.

    @param lista_a: first list to difference
    @param lista_b: second list to difference

    @return: returns a list with the difference of the two lists.
    """

    lista_nueva = []
    if not lista_a:
        pass
    elif not lista_b:
        lista_nueva = lista_a
    else:
        for i in lista_a:
            if i not in lista_b:
                lista_nueva.append(i)
    return lista_nueva

def unirListas(lista_a, lista_b):
    """
    Utils method for join two lists.

    @param lista_a: first list to join
    @param lista_b: second list to join

    @return: returns a list with the joining of the two lists.
    """

    lista_nueva = lista_a
    if not lista_a:
        return lista_b
    elif not lista_b:
        return lista_a
    else:
        for j in lista_b:
            if j not in lista_nueva:
                lista_nueva.append(j)
    return lista_nueva

class df_payslip_run(osv.osv):

    _name = 'hr.payslip.run'
    _description = 'Pay Cycle'
    _inherit = 'hr.payslip.run' 
    _columns = {
        'payroll_id': fields.many2one('hr.payroll', 'Payroll', required=True, readonly=True, states={'draft': [('readonly', False)]}), 
        'state': fields.selection([
            ('draft', 'Draft'),
            ('computed','Computed'),
            ('validated','Validated'),
            ('checked','Checked'),
            ('approved','Approved'),
            ('waiting','Waiting for close'),
            ('close', 'Closed'),
            ('paid', 'Paid'),
        ], 'State', select=True, readonly=True),
        'validation_ids':fields.one2many('df.payroll.validation.errors', 'payslip_run_id', 'Validation errors', required=False, readonly=True),
        'parent_id': fields.many2one('hr.payslip.run', 'Parent pay cycle', domain="[('parent_id', '=', None),('id', '!=', id),('state', '=', 'close')]"),
        'canceled': fields.boolean('Canceled'),
        'company_id': fields.related('payroll_id', 'company_id', type='many2one', relation='res.company', string='Company', store=True, readonly=True),
        
        'pay_period_id': fields.many2one('df.hr.pay.period','Pay period',required=True,),
        'date_start': fields.related('pay_period_id', 'start_date', type='date', relation='df.hr.pay.period', string='Date From',readonly=True,store=True,),
        'date_end': fields.related('pay_period_id', 'end_date', type='date', relation='df.hr.pay.period', string='Date To',readonly=True,store=True,),
        'prepayroll_ids': fields.many2many('df.hr.prepayroll', 'df_hr_prepayroll_rel', 'payslip_run_id', 'prepayroll_id', 'Prepayrolls used'),
        'currency_id': fields.related('payroll_id', 'currency_id', type='many2one', relation='res.currency', string='Currency'),
        
        'to_wait': fields.boolean('To wait'),
        'confeccionado_por_id': fields.many2one('hr.employee', 'Made by', help='User who make the payslip run.'),
        'revisado_por_id': fields.many2one('hr.employee', 'Checked by', help='User who check the payslip run.'),
        'aprobado_por_id': fields.many2one('hr.employee', 'Approved by', help='User who approve the payslip run.'),
    }
    
    def _set_default_pay_period(self, cr, uid, context=None):
        
        processed_pay_period_id = self.pool.get('df.hr.pay.period').search(cr, uid, [('state','in',['opened','calculated'])]
                                                                           , context=context)
        if processed_pay_period_id:
            return processed_pay_period_id[0]
        
        return False
    
    _defaults = {
        'state': 'draft',
        'canceled': False,
        'pay_period_id': _set_default_pay_period,
        'to_wait': False,
    }
    
    def create(self, cr, uid, default = None, context = None):
        if not default:
            default = {}
            
        parent_run_id = default.get('parent_id',False)
        if parent_run_id:
            parent_run = self.browse(cr, uid, parent_run_id, context=context)
            default.update({'pay_period_id': parent_run.pay_period_id.id,})
            
        return super(df_payslip_run, self).create(cr, uid, default, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):
        if not vals:
            vals = {}
        
        parent_run_id = vals.get('parent_id',False)
        if parent_run_id:
            parent_run = self.browse(cr, uid, parent_run_id, context=context)
            vals.update({'pay_period_id': parent_run.pay_period_id.id,})
        
        return super(df_payslip_run, self).write(cr, uid, ids, vals, context=context)
    
    def onchange_pay_period(self, cr, uid, ids, pay_period_id, context=None):
        result = {'value':{
                      'date_start':time.strftime('%Y-%m-01'),
                      'date_end':time.strftime(FORMAT_DATES),
                      }
                  }
        if pay_period_id:
            pay_period = self.pool.get('df.hr.pay.period').browse(cr,uid,pay_period_id,context=context)
            result['value']['date_start'] = pay_period.start_date
            result['value']['date_end'] = pay_period.end_date
            result['value']['pay_period_id'] = pay_period_id
        
        return result
    
    def on_change_parent_id(self, cr, uid, ids, parent_id, context=None):
        
        result = {'value':{'pay_period_id': None,},
                  'options':None}
        if parent_id:
            parent_run = self.pool.get('hr.payslip.run').browse(cr, uid, parent_id, context=context)
            result['value']['pay_period_id'] = parent_run.pay_period_id.id
            
        return result
    
    def unlink(self, cr, uid, ids, context=None, check=True):
        
        pay_period_ids = {}
        for payslip_run in self.browse(cr, uid, ids, context=context):
            
            payslip_ids = self.pool.get('hr.payslip').search(cr, uid, [('payslip_run_id', '=', payslip_run.id),], context=context)
            self.pool.get('hr.payslip').unlink(cr, uid, payslip_ids, context, check)
              
            if payslip_run.state in ['close','paid']:
                raise osv.except_osv(_('Error'), _("You can't delete a closed or paid pay cycle!"))
            
            pay_period = payslip_run.pay_period_id.id
            pay_period_ids[pay_period] = pay_period
            
        result = super(df_payslip_run, self).unlink(cr, uid, ids, context=context)
        
        for key, period_id in pay_period_ids.items():
            
            period_run_ids = self.search(cr, uid, [('pay_period_id','=',period_id)], context=context, count=True)
            
            if period_run_ids == 0:
                wf_service = netsvc.LocalService("workflow")
                wf_service.trg_validate(uid, 'df.hr.pay.period', period_id, 'open', cr)
                
        return result
    
    def _check_dates(self, cr, uid, ids, context=None):
        for pay_cycle in self.browse(cr, uid, ids, context=context):
            if pay_cycle.date_start > pay_cycle.date_end:
                return False
        return True
    
    def _check_unique_payroll_run_in_pay_period(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)

        count = self.search(cr, uid, [('pay_period_id', '=', asset.pay_period_id.id),
                                      ('payroll_id', '=', asset.payroll_id.id),]
                            , context=context, count=True)
        return count == 1

    _constraints = [(_check_dates, "Payslip 'Date Start' must be before 'Date End'.",
                     ['date_start', 'date_end']),
                    (_check_unique_payroll_run_in_pay_period, "The payroll already has a pay cycle for these pay period.", 
                     ['pay_period_id']),
                    ]
    
    def waiting_payslip_run(self, cr, uid, ids, context=None):
        """
        This is a workflow method.
        Now it only change state to "waiting".
        The modules that extend it must redefine the method. 
        
        For example when it is necessary to generate move lines for accounting, 
        this method must be redefined to generate theirs, and when the move 
        lines will be posted the "check_list_for_close" must return "True"
        
        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.
        """
        return self.write(cr, uid, ids, {'state': 'waiting'}, context=context)
    
    def check_list_for_close(self, cr, uid, ids, context=None):
        """
         This is a workflow method.
         It check if the payslip run is list for close. Each module that need to do some actions before to close the
         payslip run must extends this method and make the necessary to determine the moment when the payslip run could
         close.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.

        @return : True if the module is list in order to the payslip run could close
        """
        
        return True
    
    def draft_payslip_run(self, cr, uid, ids, context=None):
        """
         This is a workflow method.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.
        """
      
        slip_obj = self.pool.get('hr.payslip')
        slip_ids = slip_obj.search(cr, uid, [('payslip_run_id', 'in', ids)], context = context)

        slip_obj.write(cr, uid, slip_ids, {'state': 'draft'}, context=context)
                
        return self.write(cr, uid, ids, {'state': 'draft', 'canceled':False}, context=context)
    
    def set_to_computed(self, cr, uid, ids, context=None):
        """
         This is a workflow method.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.
        """
      
        slip_obj = self.pool.get('hr.payslip')
        slip_ids = slip_obj.search(cr, uid, [('payslip_run_id', 'in', ids)], context = context)

        slip_obj.write(cr, uid, slip_ids, {'state': 'computed'}, context=context)
                
        return self.write(cr, uid, ids, {'state': 'computed', 'canceled':False}, context=context)
    
    def check_canceled(self, cr, uid, ids, context=None):
        """
         This is a workflow method.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.
        """
        
        return self.browse(cr, uid, ids[0], context=context).canceled
    
    def approve_payslip_run(self, cr, uid, ids, context=None):
        """
         This is a workflow method.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.
        """
        
        slip_obj = self.pool.get('hr.payslip')
        slip_ids = slip_obj.search(cr, uid, [('payslip_run_id', 'in', ids)], context = context)

        slip_obj.write(cr, uid, slip_ids, {'state': 'approved'}, context=context)

        fieldsToWrite = {'state': 'approved','to_wait':False}
            
        user_employee_ids = self.pool.get('hr.employee').search(cr, uid, [('user_id','=', uid)], context=context)
        if user_employee_ids:
            fieldsToWrite['aprobado_por_id'] = user_employee_ids[0]
            fieldsToWrite['revisado_por_id'] = user_employee_ids[0] # ESTO HAY QUE PASARSELO LUEGO AL BOTON DE REVISADO
                
        return self.write(cr, uid, ids, fieldsToWrite, context=context)
    
    def check_to_wait(self,cr, uid, ids, context=None):
        """
         This is a workflow method. Determine if is necessary to wait before closing. By default it is False.
         The modules that need to do another actions before closing must set 'to_wait' field to 'True' in order to
         oblige to wait for his actions.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip run id.

        @return True if the workflow must wait for another actions (in others modules) for close the payslip run.
        """

        res = self.browse(cr, uid, ids[0], context=context).to_wait
        return res

    def update_ledgers(self, cr, uid, ids, context=None):
        """
        Updating the distinct ledgers having relation with payroll modules (holiday ledger, deduction ledger, etc.)

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ids for which name should be read
        @param context: context arguments, like lang, time zone
        """

        holiday = self.pool.get('hr.payroll.holidays.compute')
        deduction = self.pool.get('hr.payroll.deductions')
        payslip_obj = self.pool.get('hr.payslip')
        
        pay_cycle = self.browse(cr, uid, ids[0], context = context)
        
        payslip_ids = payslip_obj.search(cr, uid, [('payslip_run_id', '=', pay_cycle.id), 
                                                   ('payroll_id', '=', pay_cycle.payroll_id.id)], context = context)
        payslip_lst = payslip_obj.browse(cr, uid, payslip_ids, context = context)
        
        
        holiday.update_holidays(cr, uid, pay_cycle.date_end, payslip_ids, context=context)
        
        for payslip in payslip_lst:
            deduction.deduction_update(cr, uid, pay_cycle, payslip.employee_id)

    def update_sc408(self, cr, uid, ids, context=None):
        """
        Updating the SC 4-08 (before known as SNC 2-25)

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ids for which name should be read
        @param context: context arguments, like lang, time zone
        """

        for run in self.browse(cr,uid,ids,context=context):

            payslip_ids = self.pool.get('hr.payslip').search(cr, uid, [('payslip_run_id','=',run.id)
                                                                       ], context=context)
            self.pool.get('df.payroll.sc408').update_employee_sc408_month(cr, uid, run.id,
                                                                            run.date_end,
                                                                            payslip_ids,
                                                                            context=context)
        
    def close_payslip_run(self, cr, uid, ids, context=None):
        """
         This is a workflow method.
         Doing the necessary actions before closing the payslip run

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip runs
        @param context: context arguments, like lang, time zone
        """
        
        self.update_ledgers(cr, uid, ids, context=context)
        self.update_sc408(cr,uid,ids,context=context)
        
        slip_obj = self.pool.get('hr.payslip')
        slip_ids = slip_obj.search(cr, uid, [('payslip_run_id', 'in', ids)], context = context)

        slip_obj.write(cr, uid, slip_ids, {'state': 'close'}, context=context)
        
        return self.write(cr, uid, ids, {'state': 'close'}, context=context)
        
    def generate_payslips(self, cr, uid, ids, context=None):
        """
         Generating payslips for each employee having prepayroll in the pay period referenced.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip runs
        @param context: context arguments, like lang, time zone
        """
        
        user = self.pool.get('res.users').browse(cr,uid,uid)
        
        if not user.company_id:
            raise osv.except_osv('Error', _("The user hasn't belong to the company."))
        
        if not user.company_id.holidays_initial_charge_done:
            raise osv.except_osv('Error', _("Please, before generate payslips you must close holiday's initial charge."))

        for pay_cycle in self.browse(cr, uid, ids, context=context):
            
            if not pay_cycle.payroll_id: 
                continue
            
            self._clean_payslip_run(cr, uid, pay_cycle.id, context)
                
            # Removing the old payslips
            payslip_obj = self.pool.get('hr.payslip')
            old_payslip_ids = payslip_obj.search(cr, uid, [('payslip_run_id', '=', pay_cycle.id),], context=context)
            if old_payslip_ids:
                payslip_obj.unlink(cr, uid, old_payslip_ids, context=context)
            
            prepayroll_ids = []
            if not pay_cycle.parent_id:
                prepayroll_ids = self.pool.get('df.hr.prepayroll').search(cr,uid,[('pay_period_id','=',pay_cycle.pay_period_id.id),
                                                                              ('state','=','approved'), ])
                if prepayroll_ids:
                    str_prepayroll_ids = "%s"%("%s"%prepayroll_ids)[1:-1]
                    
                    # Check if all employees with worked days has a cost center
                    str ="select wd.cost_center_id, p.id AS prepayroll_id from hr_payslip_worked_days wd \
                        INNER JOIN df_hr_employee_payslip_worked_days pwd ON wd.employee_payslip_worked_days_id = pwd.id \
                        INNER JOIN df_hr_prepayroll p ON pwd.prepayroll_id = p.id \
                        WHERE cost_center_id IS NULL AND prepayroll_id in (%s)"%(str_prepayroll_ids)
                    cr.execute(str)
                    res = cr.dictfetchall()
                    if res:
                        raise osv.except_osv(_('Configuration Error!'),_("There are employees that hasn't a cost center. Correct it before continue."))
                    
            else:
                prepayroll_ids = [prepayroll.id for prepayroll in pay_cycle.parent_id.prepayroll_ids]
            
            if not prepayroll_ids:
                return {
                    'type': 'ir.actions.act_window',
                    'name': _('Warning message'),
                    'view_mode': 'form',
                    'res_model' : 'df.payroll.warning.message',
                    'view_type' : 'form',
                    'target' : 'new',
                    'width':'15',
                    }
            
            self.write(cr, uid, pay_cycle.id, {'prepayroll_ids':[(6, 0, prepayroll_ids)],}, context=context)
            
            payslip_obj.generate_payslips_by_prepayroll(cr, uid,pay_cycle, prepayroll_ids, context=context)
            
            wf_service = netsvc.LocalService("workflow")
            wf_service.trg_validate(uid, 'df.hr.pay.period', pay_cycle.pay_period_id.id, 'calculate', cr)
            
        return True
    
    def compute_payslips(self, cr, uid, ids, context=None):
        """
         Computing payslips for each payslip run referenced.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslip runs
        @param context: context arguments, like lang, time zone
        """
        
        if not context:
            context = {}
            
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        for pay_cycle in self.browse(cr, uid, ids, context=context):
            
            if not pay_cycle.payroll_id: 
                continue
            
            subtotal_obj = self.pool.get('hr.payroll.subtotal.data')
            subtotal_ids = subtotal_obj.search(cr, uid, [], context=context)
            subtotal_obj.unlink(cr, uid, subtotal_ids, context=context)
            
            context['payroll_id'] = pay_cycle.payroll_id.id
            
            self._clean_payslip_run(cr, uid, pay_cycle.id, context)
            
            payslip_obj = self.pool.get('hr.payslip') 
            payslip_ids = payslip_obj.search(cr, uid, [('payslip_run_id', '=', pay_cycle.id)], context=context)
            
            if not payslip_ids:
                self.write(cr, uid, [pay_cycle.id], {'state': 'draft'}, context=context)
                return False
            
            result = payslip_obj.compile_payslips(cr, uid, payslip_ids,pay_cycle.id, context)
            if not result:
                return False
                       
#            slip_ids = payslip_obj.search(cr, uid, [('payslip_run_id', 'in', ids)], context = context)

            payslip_obj.write(cr, uid, payslip_ids, {'state': 'computed'}, context=context)
            
            fieldsToWrite = {'state': 'computed'}
            
            user_employee_ids = self.pool.get('hr.employee').search(cr, uid, [('user_id','=', uid)], context=context)
            if user_employee_ids:
                fieldsToWrite['confeccionado_por_id'] = user_employee_ids[0] 
            
            self.write(cr, uid, ids, fieldsToWrite, context=context)
            
            return result
    
    def _clean_payslip_run(self, cr, uid, pay_cycle_id, context):
        
        valid_error_ids = self.pool.get('df.payroll.validation.errors').search(cr, uid,[('payslip_run_id','=', pay_cycle_id),])
        if valid_error_ids:
            self.pool.get('df.payroll.validation.errors').unlink(cr, uid, valid_error_ids, context=context)
    
df_payslip_run()

class hr_payslip_worked_days(osv.osv):
    '''
    Payslip Worked Days
    '''
    _inherit = 'hr.payslip.worked_days'

    _columns = {
        'scale_salary':fields.related('payroll_mov_id','salary_scale',type='float',relation='df.hr.payroll.movement',string='Scale salary',store=False),
        'basic_salary':fields.related('payroll_mov_id','basic_salary',type='float',relation='df.hr.payroll.movement',string='Basic salary',store=False),
        'total_salary':fields.related('payroll_mov_id','total_salary',type='float',relation='df.hr.payroll.movement',string='Total salary',store=False),
        'accumulate_holidays': fields.related('contract_id','accumulate_holidays',type='boolean',relation='hr.contract',string='Accumulate holidays',store=False),
    }
    
    def updating_worked_days(self, cr, uid, payslip, context=None):
        """
        Updating payslip_id field for employee's worked days belonging to a pay period referenced.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip: payslip id for which worked days should be writen
        @param context: context arguments, like lang, time zone
        """
        
        if not payslip:
            return False
        
        if not context:
            context = {}
        
        clause = [('payslip_id','=', payslip.id),]
        worked_days_ids = self.search(cr,uid, clause, context=context)
        if worked_days_ids:
            self.write(cr, uid, worked_days_ids, {'payslip_id':None}, context=context)
        
        contract_ids = self.pool.get('hr.contract').search(cr,uid,[('employee_id','=', payslip.employee_id.id)])
        
        clause = [('date_start','>=', payslip.date_from),
                  ('date_end','<=', payslip.date_to),
                  ('contract_id','in', contract_ids),
                  ('state','=','validate')
                  ]
            
        company_id = context.get('company_id',False)
        
        if company_id:
            clause += [('company_id','=',company_id)]
        
        worked_days_ids = self.search(cr,uid, clause, context=context)
        
        if worked_days_ids:
            self.write(cr, uid, worked_days_ids, {'payslip_id':payslip.id}, context=context)
        
        return True
    
    def get_employee_ids_in_cycle(self, cr, uid, date_start, date_end, company_id, context=None):
        """
        Getting company's employees having worked days in a pay period.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param date_start: Date start of the pay period
        @param date_end: Date end of the pay period
        @param company_id: Company
        @param context: context arguments, like lang, time zone

        @return List of company's employee_id having worked days in the pay period
        """
        
        if not (date_start and date_end and company_id):
            return []
        
        cr.execute('''SELECT distinct(c.employee_id) FROM hr_payslip_worked_days AS wd \
                        INNER JOIN hr_contract c ON wd.contract_id = c.id
                        WHERE wd.date_start >= %s AND wd.date_end <= %s \
                        AND wd.state='validate'\
                        AND wd.company_id = %s ORDER BY employee_id''',
                        (date_start, date_end, company_id))
        
        res = cr.fetchall()
        res_employee_ids = []
        for r in res:
            res_employee_ids = res_employee_ids + [r[0]]
        
        return res_employee_ids
    
hr_payslip_worked_days()

class hr_payslip_input(osv.osv):
    _inherit = 'hr.payslip.input'
    
    def updating_payslip_input(self, cr, uid, payslip, context=None):
        """
        Updating payslip_id field for employee's payslip inputs belonging to a pay period referenced.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip: payslip id for which worked days should be writen
        @param context: context arguments, like lang, time zone
        """

        clause = [('date_from','=', payslip.date_from),
                  ('date_to','=', payslip.date_to),
                  ('employee_id','=', payslip.employee_id.id),
                  ]
            
#        company_id = context.get('company_id',False)
#        
#        if company_id:
#            clause += [('company_id','=',company_id)]
        
        input_line_pool = self.pool.get('hr.payslip.input')
        input_line_ids = input_line_pool.search(cr,uid, clause, context=context)
        
        if input_line_ids:
            self.write(cr, uid, input_line_ids, {'payslip_id':payslip.id}, context=context)
        
        return True
hr_payslip_input()

class df_hr_holidays_subsidiary_ledger(osv.osv):
    _name = "df.hr.holidays.subsidiary.ledger"
    _inherit = "df.hr.holidays.subsidiary.ledger"
    _columns = {
                'employee_id': fields.related('subsidiary_ledger_employee_id', 'employee_id', type='many2one', relation='hr.employee', string='Employee id', readonly=True),
    }

class hr_payslip(osv.osv):
    '''
    Pay Slip
    '''
        
    _name = 'hr.payslip'
    _inherit = 'hr.payslip'
    _description = 'Pay Slip'
    
    def _get_amount_to_pay_rule_id(self, cr, uid, payslip_id, context=None):
        """
        Return salary rule's id that identify the employee's amount to pay.

        @param cr: cursor to database
        @param uid: id of current user
        @param payroll_id: payroll for determine the employee's amount to pay salary rule
        @param context: context arguments, like lang, time zone

        @return: returns an integer identifying the employee's amount to pay salary rule
        """

        if not payslip_id: 
            return False
        
        payslip = self.browse(cr, uid, id, context = context)
        
        cr.execute('''SELECT sr.sequence , pl.code, sr.id as rule_id FROM hr_payslip_line AS pl \
                    INNER JOIN hr_salary_rule sr on (pl.salary_rule_id = sr.id) \
                    WHERE pl.slip_id = %s\
                    ORDER BY pl.sequence desc limit 1''', (payslip_id,))
        
        resFetch = cr.dictfetchone()
        if resFetch:
            return resFetch['rule_id']
        return False
    
    def _get_amount_to_pay(self, cr, uid, ids, field_names, arg=None, context=None):
        """
        Return salary rule's id that identify the employee's amount to pay.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param field_names: list of function fields.
        @param arg: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns the amount to pay for the employee
        """

        result = {}
        if not ids: 
            return result
        
        for payslip_id in ids:
            
            salary_rule_id = self._get_amount_to_pay_rule_id(cr, uid, payslip_id, context=context)
            
            if not salary_rule_id:
                return result
            
            amount = 0.00
            line_obj = self.pool.get('hr.payslip.line')
            line_ids = line_obj.search(cr, uid, [('slip_id','=',payslip_id),
                                                 ('salary_rule_id','=',salary_rule_id)]
                                       ,context=context)
            for line in line_obj.browse(cr, uid, line_ids, context=context):
                amount += line.amount
                
            result[payslip_id] = amount
        
        return result
        
#        payslip = self.browse(cr, uid, ids[0], context = context)
#        
#        cr.execute('''SELECT sr.sequence , pl.code, pl.amount FROM hr_payslip_line AS pl \
#                    INNER JOIN hr_salary_rule sr on (pl.salary_rule_id = sr.id) \
#                    WHERE pl.slip_id = %s \
#                    ORDER BY pl.sequence desc limit 1''', (payslip.id,))
#        
#        res = cr.fetchall()
#        
#        amount = 0.00
#        for ps_line in res:
#            amount += ps_line[2]
#        
#        result[ids[0]] = amount
#        
#        return result     

    def _get_lines_salary_rule(self, cr, uid, ids, field_names, arg=None, context=None):
        """
        Return details for payslip lines values.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param field_names: list of function fields.
        @param arg: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns details for payslip lines values
        """

        result = {}
        if not ids: return result
        for id in ids:
            result.setdefault(id, [])
        cr.execute('''SELECT pl.slip_id, pl.id , pl.code FROM hr_payslip_line AS pl \
                    LEFT JOIN hr_salary_rule_category AS sh on (pl.category_id = sh.id) \
                    WHERE pl.slip_id in %s \
                    GROUP BY pl.slip_id, pl.sequence, pl.id, pl.code ORDER BY pl.sequence''',(tuple(ids),))
        res = cr.fetchall()
        ya_esta = []
        for r in res:
            if r[2] not in ya_esta:
                ya_esta.append(r[2])
                result[r[0]].append(r[1])
                
        return result

    _columns = {
        'payslip_run_id': fields.many2one('hr.payslip.run', 'Payslip Batches', readonly=True, states={'draft': [('readonly', False)]},
                                          ondelete='cascade'),
        'state': fields.selection([
            ('draft', 'Draft'),
            ('computed','Computed'),
            ('validated','Validated'),
            ('approved','Approved'),
            ('close', 'Closed'),
            ('paid', 'Paid'),
        ], 'State', select=True, readonly=True),
        'payroll_id': fields.many2one('hr.payroll', 'Payroll', required=True, readonly=True, states={'draft': [('readonly', False)]}),
        'details_by_salary_rule': fields.function(_get_lines_salary_rule, method=True, type='one2many', relation='hr.payslip.line', string='Details by Salary Rule'),
        'amount_to_pay': fields.function(_get_amount_to_pay, method=True, type='float', string='Amount to pay',digits_compute=dp.get_precision('Payroll'),store=True ),
        
        # A PARTIR DE LOS NUEVOS CAMBIOS DE PRENOMINA
        'payslip_worked_days_id': fields.many2one('df.hr.employee.payslip.worked.days','Payslip worked day',required=True),
        'worked_days_line_ids': fields.related('payslip_worked_days_id','payslip_worked_days_ids', relation='hr.payslip.worked_days', type='one2many', string='Payslip Worked Days', readonly=True),
    }
    _defaults = {
        'state': 'draft',
        'company_id': lambda self, cr, uid, context: \
                self.pool.get('res.users').browse(cr, uid, uid,
                    context=context).company_id.id,
    }
    
    def unlink(self, cr, uid, ids, context=None, check=True):
        
        for payslip in self.browse(cr, uid, ids, context=context):
            if payslip.payslip_run_id.state in ['draft', 'computed','validated','approved']:
                worked_days_ids = []
                for worked_day in payslip.worked_days_line_ids:
                    worked_days_ids += [worked_day.id]
                self.pool.get('hr.payslip.worked_days').write(cr, uid, worked_days_ids, {'payslip_id':False}, context=context)
        
        return super(hr_payslip, self).unlink(cr, uid, ids, context=context)
    
    def create(self, cr, uid, default = None, context = None):
        if not default:
            default = {}
            
        if ((not default.has_key('payroll_id')) or (context is None)):
            return None
            
        context = self.update_payroll_in_context(cr, uid, default['payroll_id'], context = context)
            
        return super(hr_payslip, self).create(cr, uid, default, context=context)
    
    def generate_payslips_by_prepayroll(self, cr, uid,pay_cycle, prepayroll_id, context=None):
        """
        Generate payslip for each prepayroll in the list passed as param.

        @param cr: cursor to database
        @param uid: id of current user
        @param pay_cycle: payslip run from this method is executing
        @param prepayroll_id: list of prepayroll for generate payslips
        @param context: context arguments, like lang, time zone
        """

        result = []
        
        if not prepayroll_id:
            return []
        
        for prepayroll in self.pool.get('df.hr.prepayroll').browse(cr, uid, prepayroll_id, context=context):        
        
#        prepayroll = self.pool.get('df.hr.prepayroll').browse(cr, uid, prepayroll_id, context=context)
#        
            for pworked_day in prepayroll.employee_payslip_worked_days_ids:
                if not pworked_day.employee_id.code:
                    raise osv.except_osv(_('Error'), _('"%s" has not a code in the employee details. Check it before continue generating payslips.')%(pworked_day.employee_id.full_name))
                new_id = self.create(cr, uid, { 'number': _('Payslip of %s') % (pworked_day.employee_id.name),
                                                                  'employee_id': pworked_day.employee_id.id,
                                                                  'payslip_run_id': pay_cycle.id,
                                                                  'payroll_id': pay_cycle.payroll_id.id,
                                                                  'date_from': pay_cycle.date_start,
                                                                  'date_to': pay_cycle.date_end,
                                                                  'payslip_worked_days_id':pworked_day.id,
                                                                 }, context=context)
                if new_id:
                    result += [new_id]
        return result
    
    def updating_worked_days(self, cr, uid, payslip_id, context=None):
        """
        Updating payslip_id field for employee's worked_days belonging to a pay period referenced.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ids for which name should be read
        @param context: context arguments, like lang, time zone
        """
        
        if not payslip_id:
            return False
        
        payslip = self.browse(cr, uid, payslip_id, context=context)
        
        if not context:
            context = {}
            
        company_id = context.get('company_id',False)
        
        if not company_id:
            context['company_id'] = payslip.payslip_run_id.company_id.id
        
        self.updating_payslip_input(cr, uid, payslip, context=context)
        
        return self.pool.get('hr.payslip.worked_days').updating_worked_days(cr, uid, payslip, context=context)
    
    def updating_payslip_input(self, cr, uid, payslip, context=None):
        """
        Updating payslip_id field for employee's payslip inputs belonging to a pay period referenced.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip: payslip id for which worked days should be writen
        @param context: context arguments, like lang, time zone
        """

        return self.pool.get('hr.payslip.input').updating_payslip_input(cr, uid, payslip, context=context)
    
    def compute_sheet(self, cr, uid, ids, context=None):
        """
        Computing payslip for each payslip referenced.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of ids for compute sheet
        @param context: context arguments, like lang, time zone
        """

        slip_line_pool = self.pool.get('hr.payslip.line')
        sequence_obj = self.pool.get('ir.sequence')
        self.validation_error = False
        for payslip in self.browse(cr, uid, ids, context=context):
            number = payslip.number or sequence_obj.get(cr, uid, 'salary.slip')
            #delete old payslip lines
            old_slipline_ids = slip_line_pool.search(cr, uid, [('slip_id', '=', payslip.id)], context=context)
            if old_slipline_ids:
                slip_line_pool.unlink(cr, uid, old_slipline_ids, context=context)
                
            context = self.update_payroll_in_context(cr, uid, payslip.payroll_id.id, context = context)
            
            contract_ids = None
            if payslip.contract_id:
                #set the list of contract for which the rules have to be applied
                contract_ids = [payslip.contract_id.id]
            else:
                #if we don't give the contract, then the rules to apply should be for all current contracts of the employee
                contract_ids = self.get_contract(cr, uid, payslip.employee_id, payslip.date_from, payslip.date_to, context=context)
            
#            if not payslip.payslip_run_id.parent_id:
#                self.updating_worked_days(cr, uid, payslip.id, context=context)
                
            self.write(cr, uid, [payslip.id], {'amount_to_pay': 0.0,}, context=context)
            
            dicc_payslip_lines = contract_ids and self.pool.get('hr.payslip').get_payslip_lines(cr, uid, contract_ids, payslip.id, context=context) or None
            if dicc_payslip_lines:
                lines = [(0,0,line) for line in dicc_payslip_lines]
                if lines:
                    self.write(cr, uid, [payslip.id], {'line_ids': lines, 'number': number,}, context=context)
                
        if self.validation_error:
            return False
        return True
    
    def get_employee_holidays(self, cr, uid, employee_id, context=None):
        """
        Getting employee's holiday ledger object.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param employee_id: Employee for get holiday ledger
        @param context: context arguments, like lang, time zone

        @return return holiday ledger's object for the employee
        """

        employee_holidays = None
        
        if employee_id:
            holydays_obj = self.pool.get('df.hr.holidays.subsidiary.ledger')
            holydays_ids = holydays_obj.search(cr, uid, [('employee_id', '=', employee_id),
                                                      ], context=context)
            if holydays_ids:
                employee_holidays = holydays_obj.browse(cr, uid, holydays_ids[0], context=context)
            else:
                employee_holidays_id = holydays_obj.create(cr,uid,{'employee_id': employee_id,
                                                                'operation':'initial',
                                                                'annotation_date': datetime.now(),
                                                                'days_months': 0.0,
                                                                'amounts_months':0.0
                                                      })
                employee_holidays = holydays_obj.browse(cr, uid, employee_holidays_id, context=context)
                
        return employee_holidays
    
    def get_employee_deductions(self, cr, uid, employee_id, dicc_deduction_types, context=None):
        """
        Getting employee's deductions values.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param employee_id: Employee for get holiday ledger
        @param context: context arguments, like lang, time zone

        @return Return a dictionary with all deduction type and its values (if the employee hasn't any deduction type
         it corresponding value will be None)
        """

        employee_deductions = {}
        if employee_id:
            deductions_obj = self.pool.get('hr.payroll.deductions')
            deductions_ids = deductions_obj.search(cr, uid, [('employee_id', '=', employee_id),
                                                      ], context=context)
            if deductions_ids:                
                for deduction in deductions_obj.browse(cr, uid, deductions_ids, context=context):
                    code = deduction.deduction_type_id.code
                    employee_deductions[code] = deduction
            
            # Si el empleado actual no posee una retención se insertando un objeto None para cada
            # dicho código del tipo de retención
            for key, ded_type in dicc_deduction_types.items():
                if not employee_deductions.has_key(ded_type.code):
                    employee_deductions[ded_type.code] = None
                    
        return employee_deductions

    def get_payroll_subtotals(self, cr, uid, employee_id, subtotal_type, context=None):
        """
        Getting subtotals value for the subtotal type references, in order to use for compute payslip.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param employee_id: employee for get holiday ledger
        @param subtotal_type: subtotal type for get the value
        @param context: context arguments, like lang, time zone

        @return Subtotal value for the suptotal type
        """
       
        payroll_subtotal = {}

        if subtotal_type:
            subtotal_obj = self.pool.get('hr.payroll.subtotal.data')
            if subtotal_type.is_last_payment or subtotal_type.field_name == 'id': 
                descriptor_id = employee_id
            else:
                descr = 'employee_id.' + subtotal_type.field_name 
                descriptor_id = eval(descr)
            
            dicc = subtotal_obj.get_subtotal(cr, uid, subtotal_type, descriptor_id, context = context)
            payroll_subtotal.update(dicc)
                    
        return payroll_subtotal

    def get_prepayroll_other_reasons(self,cr,uid, prepayroll_id, context=None):
        """
        Getting other reasons to pay reported on a prepayroll.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param prepayroll_id: prepayroll for get other reasons to pay
        @param context: context arguments, like lang, time zone

        @return Return a dictionary with the values of each reason reported for paying (the key of each dictionary's
         item will be the other reason's code)
        """

        #hr.action.reason
        reason_obj = self.pool.get('hr.action.reason')
        reason_ids = reason_obj.search(cr,uid,[],context=context)
        reasons = {}
        total_hours_reasons = 0
        # Initializing reason's values
        for reason in reason_obj.browse(cr,uid,reason_ids,context=context):
            reasons[reason.code] = 0
            
        if prepayroll_id:
            reason_value_obs = self.pool.get('df.hr.prepayroll.other.incidence.to.be.pay')
            reasons_value_ids = reason_value_obs.search(cr,uid,[('prepayroll_id','=',prepayroll_id),],context=context)
            for reason_value in reason_value_obs.browse(cr,uid, reasons_value_ids,context=context):
                codigo = reason_value.reason_id.code
                reasons[codigo] = reasons.get(codigo, 0) + reason_value.hours
                total_hours_reasons += reason_value.hours
                
        return reasons, total_hours_reasons
    
    def update_employee_evaluation(self, cr,uid, payslip,localdict, context=None):
        """
        Getting employee evaluation fields (evaluation, plan && real) for use on computing a payslip.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip: Payslip computing
        @param localdict: Dictionary where the fields will be set it
        @param context: context arguments, like lang, time zone

        @return Return localdict param updated
        """
        
        pay_cycle_obj = self.pool.get('hr.payslip.run')
        pay_cycle = pay_cycle_obj.browse(cr,uid,payslip.payslip_run_id.id, context=context)
        
        localdict.update({'evaluation':0.0, 'plan':1.0, 'real':0.0})
        
        ## Falta asignar los valores el plan y real del trabajador ***************************
        
        if (pay_cycle):
             
            pay_cycle_id = pay_cycle.parent_id.id if pay_cycle.parent_id else pay_cycle.id
             
            pay_cycle = pay_cycle_obj.browse(cr,uid, pay_cycle_id, context=context)
            params = [('employee_id','=', payslip.employee_id.id),
                      #('start_date','=', pay_cycle.date_start),
                      ('date','=', pay_cycle.date_end)]
            
            evaluation_obj = self.pool.get('hr_evaluation.evaluation')
            evaluation_ids = evaluation_obj.search(cr, uid, params, context = context)
            
            if evaluation_ids:
                evaluation = evaluation_obj.browse(cr, uid, evaluation_ids[0], context = context)
                localdict.update({'evaluation':evaluation.total_evaluation})
        
        return localdict
     
    def get_interval(self, cr, uid, payroll_code, cicle_count, context = None):
        """
        Util method for get payslip run (in state 'closed' or 'paid') pay period dates.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payroll_code: Payroll code
        @param cicle_count: payslip run
        @param context: context arguments, like lang, time zone

        @return Return localdict param updated
        """

        if not (payroll_code and cicle_count):
            return {}
        
        payroll_id = self.pool.get('hr.payroll').search(cr,uid,[('code','=',payroll_code)], context=context)
        
        if payroll_id:
            dia = time.strftime('%Y-%m-01')
            ds = conv_date(int(dia[:4]),int(dia[5:7]), int(dia[8:]))
            
            dia = str(datetime.now() + relativedelta.relativedelta(months=+1, day=1, days=-1))[:10]
            de = conv_date(int(dia[:4]),int(dia[5:7]), int(dia[8:]))
                              
            interval = {'date_start': ds, 
                        'date_end': de }
    
            cr.execute('''select date_end, date_start \
                        from hr_payslip_run \
                        where payroll_id = %s and state in ['closed','paid'] \
                        order by date_end desc limit %s''',
                        (payroll_id[0], cicle_count))
            
            resFetc = cr.dictfetchone()
            if resFetc:
                res = dict(resFetc)
                
                interval['date_end'] = res['date_end']
                interval['date_start'] = res['date_start']
                
                res2 = cr.dictfetchall()
                
                for inter in res2:
                    interval['date_start'] = inter['date_start']
                    
            return interval
    
    def _get_payslip_worked_days(self, cr, uid, payslip, context = None):
        """
        Util method for get worked_days for use on payslip computing. If the payslip run has parent, then this method
         return the payslip run's parent worked days, otherwise the payslip worked days.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip: payslip computing
        @param context: context arguments, like lang, time zone

        @return Return the payslip run's parent worked days, otherwise the payslip worked days.
        """

        result = {}
        
        #if payslip.worked_days_line_ids:
        if not payslip.payslip_run_id.parent_id:
            result[0] = payslip.worked_days_line_ids
            result[1] = payslip.input_line_ids
        else:
            payslip_obj = self.pool.get('hr.payslip')
            
            ps_parent_ids = payslip_obj.search(cr, uid, [('payslip_run_id', '=', payslip.payslip_run_id.parent_id.id),
                                                         ('employee_id', '=', payslip.employee_id.id),], context = context)
            if not ps_parent_ids:
                return False
            
            ps_parent = payslip_obj.browse(cr, uid, ps_parent_ids[0], context = context)
            
            result[0] = ps_parent.worked_days_line_ids
            result[1] = ps_parent.input_line_ids

        return result
           
    """
    ### In this OpenERP Desoft version it is deprecated, but in future versions it will be necessary
    ###
    def _get_globaldata(self,cr, uid,payslip,localdict, context = None):
        
        localdict.update({'globaldata':None})
        globaldata_obj = self.pool.get('hr.payroll.globaldata')
        globaldata_ids = globaldata_obj.search(cr, uid,[('date_from','=',payslip.date_from),
                                                        ('date_to','=',payslip.date_to),] 
                                               ,context=context)
        if globaldata_ids:
            localdict.update({'globaldata':globaldata_obj.browse(cr, uid, globaldata_ids[0], context=context)})
            
        return localdict"""

    def _add_vars_to_rule_compute_context(self,cr, uid, payslip, localdict, worked_day, context = None):
        """
        This method is not used now, bu tt is created in order to have de possibility to add variables to the rule
        computing's context. It will be possible extending this method in another module, and adding custom variables
        to localdict param.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip: Payslip object where the computing is doing
        @param localdict: Rule computing's context dictionary
        @param worked_day: Worked_day object which the computing is doing
        @param context: context arguments, like lang, time zone

        @return Return the rule computing's context dictionary updated.
        """
        return localdict

    def get_payslip_lines(self, cr, uid, contract_ids, payslip_id, context):
        """
        Computing payslip for each payslip referenced.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param contract_ids:
        @param payslip_id: payslip computing
        @param context: context arguments, like lang, time zone

        @return Return a dictionary with each payslip line computed.
        """

        payslip_obj = self.pool.get('hr.payslip')
        payslip = payslip_obj.browse(cr, uid, payslip_id, context=context)
        employee = payslip.employee_id
        
        def _calculate_rule(localdict, rule, blacklist, worked_day=None, localdict_tot = None, with_previuos = True):
            #key = rule.code + '-' + str(worked_day.id)
            
            is_neto = rule.category_id.code == 'NET' 
            is_deduction = rule.category_id.code == 'DED'
            is_fix_value = rule.amount_select == 'fix'
            
            key = rule.code
            if (worked_day and not (is_neto or is_deduction)):
                key = key + '_payroll_' + str(worked_day.id)
            
            localdict['result'] = None
            localdict['result_qty'] = 1.0
            #check if the rule can be applied
            if obj_rule.satisfy_condition(cr, uid, rule.id, localdict, context=context) and rule.id not in blacklist:
                
                #check if there is already a rule computed with that code
                previous_amount = rule.code in localdict and localdict[rule.code] or 0.0
                
                #compute the amount of the rule
                try:
                    if is_neto:
                        amount, qty, rate = obj_rule.compute_rule(cr, uid, rule.id, localdict_tot, context=context)
                    else:
                        amount, qty, rate = obj_rule.compute_rule(cr, uid, rule.id, localdict, context=context)
                except:
                    raise osv.except_osv(_('Error'), _('There was an error computing the salary rule "%s" (%s). Check it definition.')% (rule.name, rule.code))
                
                tot_rule = amount * qty * rate / 100.0
                localdict[rule.code] = tot_rule

                rules[rule.code] = rule
                
                # localdict_tot is used for compute the rules with category 'NET' and 'DED' at the end
                # It contain the total of this rules in all the actual payslip's lines
                if localdict_tot:
                    if (is_deduction or is_neto or is_fix_value):
                        localdict_tot[rule.code] = tot_rule
                    else:
                        localdict_tot[rule.code] = rule.code in localdict_tot and localdict_tot[rule.code] + tot_rule or tot_rule
                    
                #sum the amount for its salary category
                localdict = _sum_salary_rule_category(localdict, rule.category_id, tot_rule - previous_amount)
                
                #create/overwrite the rule in the temporary results
                result_dict[key] = {
                        'salary_rule_id': rule.id,
                        'contract_id': contract.id,
                        'name': rule.name,
                        'code': rule.code,
                        'category_id': rule.category_id.id,
                        'sequence': rule.sequence,
                        'appears_on_payslip': rule.appears_on_payslip,
                        'condition_select': rule.condition_select,
                        'condition_python': rule.condition_python,
                        'condition_range': rule.condition_range,
                        'condition_range_min': rule.condition_range_min,
                        'condition_range_max': rule.condition_range_max,
                        'amount_select': rule.amount_select,
                        'amount_fix': rule.amount_fix,
                        'amount_python_compute': rule.amount_python_compute,
                        'amount_percentage': rule.amount_percentage,
                        'amount_percentage_base': rule.amount_percentage_base,
                        'register_id': rule.register_id.id,
                        'amount': amount,
                        'employee_id': contract.employee_id.id,
                        'quantity': qty,
                        'rate': rate,
                }
                if worked_day:
                    result_dict[key].update({'worked_days_id': worked_day.id,})
            else:
                #blacklist this rule and its children
                blacklist += [id for id, seq in self.pool.get('hr.salary.rule')._recursive_search_of_rules(cr, uid, [rule], context=context)]
            return localdict

        def get_average_salary_last_months(nMonths):
            '''
                Según la Ley No.105 de 27 de diciembre de 2008 “De Seguridad Social” y su 
                Reglamento el Decreto No.283 de 6 de abril del 2009.
            
                Si el salario que recibe el trabajador es con arreglo a la calidad y 
                cantidad de la labor que realiza, se considera como tal el resultado 
                del promedio salarial que recibió en los doce meses inmediatos anteriores 
                (artículos 76 y 194 del Reglamento)
            '''
            employee_id = employee.id
            
            end_date = payslip.payslip_run_id.date_end
            
            ds = datetime.strptime(end_date, FORMAT_DATES)
            ds = ds - relativedelta.relativedelta(months= 1, day=1)# Se toma como base el mes inmediato anterior.
            
            start_date = (ds - relativedelta.relativedelta(months= (nMonths-1), day=1)).strftime(FORMAT_DATES)
            end_date = ds.strftime(FORMAT_DATES)
            
            total, nMonths = self.pool.get('df.payroll.sc408').get_salary_between_dates(cr, uid, start_date, end_date, employee_id, context=context)

            return total / nMonths if nMonths > 0 else 0.0

        def _sum_salary_rule_category(localdict, category, amount):
            if category.parent_id:
                localdict = _sum_salary_rule_category(localdict, category.parent_id, amount)
            localdict['categories'].dict[category.code] = category.code in localdict['categories'].dict and localdict['categories'].dict[category.code] + amount or amount
            return localdict

        class BrowsableObject(object):
            def __init__(self, pool, cr, uid, employee_id, dict):
                self.pool = pool
                self.cr = cr
                self.uid = uid
                self.employee_id = employee_id
                self.dict = dict

            def __getattr__(self, attr):
                return attr in self.dict and self.dict.__getitem__(attr) or 0.0

        class InputLine(BrowsableObject):
            """a class that will be used into the python code, mainly for usability purposes"""
            def sum(self, code, from_date, to_date=None):
                if to_date is None:
                    to_date = datetime.now().strftime(FORMAT_DATES)
                result = 0.0
                self.cr.execute("SELECT sum(amount) as sum\
                            FROM hr_payslip as hp, hr_payslip_input as pi \
                            WHERE hp.employee_id = %s \
                            AND hp.date_from >= %s AND hp.date_to <= %s AND hp.id = pi.payslip_id AND pi.code = %s",
                           (self.employee_id, from_date, to_date, code))
                res = self.cr.fetchone()[0]
                return res or 0.0
            
            def sum(self, from_date, to_date=None):
                if to_date is None:
                    to_date = datetime.now().strftime(FORMAT_DATES)
                result = 0.0
                self.cr.execute("SELECT sum(amount) as sum\
                            FROM hr_payslip as hp, hr_payslip_input as pi \
                            WHERE hp.employee_id = %s \
                            AND hp.date_from >= %s AND hp.date_to <= %s AND hp.id = pi.payslip_id",
                           (self.employee_id, from_date, to_date))
                res = self.cr.fetchone()[0]
                return res or 0.0

        class WorkedDays(BrowsableObject):
            """a class that will be used into the python code, mainly for usability purposes"""
            def _sum(self, code, from_date, to_date=None):
                if to_date is None:
                    to_date = datetime.now().strftime(FORMAT_DATES)
                result = 0.0
                self.cr.execute("SELECT sum(number_of_days) as number_of_days, sum(number_of_hours) as number_of_hours\
                            FROM hr_payslip as hp, hr_payslip_worked_days as pi \
                            WHERE hp.employee_id = %s AND hp.state = 'done'\
                            AND hp.date_from >= %s AND hp.date_to <= %s AND hp.id = pi.payslip_id AND pi.code = %s",
                           (self.employee_id, from_date, to_date, code))
                return self.cr.fetchone()

            def sum(self, code, from_date, to_date=None):
                res = self._sum(code, from_date, to_date)
                return res and res[0] or 0.0

            def sum_hours(self, code, from_date, to_date=None):
                res = self._sum(code, from_date, to_date)
                return res and res[1] or 0.0

        class Payslips(BrowsableObject):
            """a class that will be used into the python code, mainly for usability purposes"""

            def sum(self, code, from_date, to_date=None):
                if to_date is None:
                    to_date = datetime.now().strftime(FORMAT_DATES)
                self.cr.execute("SELECT sum(case when hp.credit_note = False then (pl.total) else (-pl.total) end)\
                            FROM hr_payslip as hp, hr_payslip_line as pl \
                            WHERE hp.employee_id = %s AND hp.state = 'done' \
                            AND hp.date_from >= %s AND hp.date_to <= %s AND hp.id = pl.slip_id AND pl.code = %s",
                            (self.employee_id, from_date, to_date, code))
                res = self.cr.fetchone()
                return res and res[0] or 0.0

        #we keep a dict with the result because a value can be overwritten by another rule with the same code
        result_dict = {}
        rules = {}
        categories_dict = {}
        blacklist = []
        obj_rule = self.pool.get('hr.salary.rule')
        
        context['current_user_company_id'] = payslip.company_id.id
        
        worked_lines = self._get_payslip_worked_days(cr, uid, payslip, context)
        
        if not worked_lines:
            return False
        
        worked_days_ids =  worked_lines[0]
        input_ids = worked_lines[1]
        
        worked_days = {}
#        for worked_days_line in payslip.worked_days_line_ids:
        for worked_days_line in worked_days_ids:
            worked_days[worked_days_line.code] = worked_days_line
        inputs = {}
#        for input_line in payslip.input_line_ids:
        for input_line in input_ids:
            inputs[input_line.code] = input_line
            
        categories_obj = BrowsableObject(self.pool, cr, uid, payslip.employee_id.id, categories_dict)
        input_obj = InputLine(self.pool, cr, uid, payslip.employee_id.id, inputs)
        worked_days_obj = WorkedDays(self.pool, cr, uid, payslip.employee_id.id, worked_days)
        payslip_obj = Payslips(self.pool, cr, uid, payslip.employee_id.id, payslip)
        rules_obj = BrowsableObject(self.pool, cr, uid, payslip.employee_id.id, rules)

        localdict = {'categories': categories_obj, 'rules': rules_obj, 'payslip': payslip_obj, 
                     'worked_days': worked_days_obj, 'inputs': input_obj, 'employee': employee,
                     'payslip_id':payslip.id,'get_average_salary_last_months':get_average_salary_last_months}
        
        #localdict = self._get_globaldata(cr, uid, payslip, localdict, context = context)
        localdict = self.update_employee_evaluation(cr,uid, payslip,localdict, context=context)
        
        #get rules oflines payroll in computation
        payroll_rules = self.pool.get('hr.payroll').get_all_rules(cr, uid, [payslip.payroll_id.id], context=context)
        payroll_rules = sorted(payroll_rules, key=lambda x:x[1])
        payroll_rules_ids = [id for id, sequence in payroll_rules]
        
        # Obteniendo el submayor de vacaciones
        holidays = self.get_employee_holidays(cr, uid, employee.id, context)
        if holidays:
            localdict.update({'holidays': holidays})
        
        # Incorporando en el contexto de cálculo las retenciones y los tipos de retenciones
        deduction_types_obj = self.pool.get('hr.payroll.deduction.type')
        deduction_types_ids = deduction_types_obj.search(cr, uid, [], context=context)

        deduction_types = {deduction_type.code:deduction_type 
                          for deduction_type in deduction_types_obj.browse(cr, uid, deduction_types_ids, context=context)}
        if deduction_types:
            localdict.update({'deduction_types': deduction_types})
            
        deductions = self.get_employee_deductions(cr, uid, employee.id, deduction_types, context)
        if deductions:
            localdict.update({'deductions': deductions})

#        # Incorparando los cáculos de subtotales al contexto
        subtotal_types_obj = self.pool.get('hr.payroll.subtotal.type')
        subtotal_types_ids = subtotal_types_obj.search(cr, uid, [
                                                                 ('payroll_compute_id', '=', int(context['payroll_compute_id'])),
                                                                 ], context=context)
#        
        subtotals = {}
        for subtotal_type in subtotal_types_obj.browse(cr, uid, subtotal_types_ids, context=context):           
            subtotals.update(self.get_payroll_subtotals(cr, uid, employee, subtotal_type, context=context))
#        
        localdict.update({'subtotal': subtotals})
        
        for rule in obj_rule.browse(cr, uid, payroll_rules_ids, context=context):
            localdict.update({rule.code: 0})
            
        #for worked_day in payslip.worked_days_line_ids:
        localdict_tot = localdict.copy()
        
        # Now we calculate all rules for each worked_days
#        for worked_day in payslip.worked_days_line_ids:        
        for worked_day in worked_days_ids:
            localdict = self._add_vars_to_rule_compute_context(cr, uid, payslip, localdict, worked_day, context)
            contract = worked_day.contract_id
            if not contract.struct_id: 
                continue
            
            reasons_to_pay, total_hours_reasons = self.get_prepayroll_other_reasons(cr,uid, worked_day.id, context)
            localdict.update({'contract': contract, 'worked_day': worked_day, 
                              'reasons_to_pay':reasons_to_pay,'total_hours_reasons':total_hours_reasons})
            #localdict.update({'contract': contract, 'worked_day': worked_day,})
            
            rule_ids = self.pool.get('hr.payroll.structure').get_all_rules(cr, uid, [contract.struct_id.id], context=context)            
            rule_ids = intersectarListas(rule_ids, payroll_rules)
            sorted_rule_ids = [id for id, sequence in sorted(rule_ids, key=lambda x:x[1])]
            
            for rule in obj_rule.browse(cr, uid, sorted_rule_ids, context=context):
                    localdict = _calculate_rule(localdict, rule, blacklist, worked_day, localdict_tot = localdict_tot)
        
        self._check_calcs_validations(cr, uid,localdict,context = context)

        result = [value for code, value in result_dict.items()]
        return result
    
    def _new_validation_error(self,cr, uid, payslip_id, validation_id, msg_log, context=False):
        """
        Util method for create validations errors objects.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param payslip_id: Payslip computing
        @param validation_id: Validation id
        @param msg_log: Description for the error
        @param context: context arguments, like lang, time zone
        """

        if not (payslip_id and validation_id):
            return False
        
        payslip = self.pool.get('hr.payslip').browse(cr, uid, payslip_id, context=context)
        
        #validation_error =
        if not self.pool.get('df.payroll.validation.errors').create(cr, uid, {'payslip_run_id': payslip.payslip_run_id.id,
                                                                                   'employee_id': payslip.employee_id.id,
                                                                                   'validation_id': validation_id,
                                                                                   'log': msg_log,
                                                                                   }, context=context):
            return False
        
        return True
    
    def _check_calcs_validations(self,cr, uid, localdict, context=False):
        """
        Util method for check if exists any validation error defined on payroll configuration process.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param localdict: Dictionary with all payslip lines values
        @param context: context arguments, like lang, time zone
        """

        if not localdict:
            return False
        
        MSG_RULE_NOT_VALUE = _('The salary rule "%s" hasn\'t value in the payslip.')
        
        validations_obj = self.pool.get('hr.payroll.validation')
        
        validations_ids = validations_obj.search(cr, uid, [('payroll_id','=', context['payroll_compute_id']),]
                                                                        , context=context)
        
        payslip_id = localdict['payslip_id']
        
        for validation in validations_obj.browse(cr, uid, validations_ids, context=context):
            
            if not localdict.has_key(validation.rule_one.code):
                self._new_validation_error(cr, uid, payslip_id, validation.id
                                           ,MSG_RULE_NOT_VALUE%(validation.rule_one.name)
                                           ,context)
                self.validation_error = True
                continue
            
            if not localdict.has_key(validation.rule_two.code):
                self._new_validation_error(cr, uid, payslip_id, validation.id
                                           ,MSG_RULE_NOT_VALUE%(validation.rule_two.name)
                                           ,context)
                self.validation_error = True
                continue
            
            expr = "%s %s %s"%(validation.rule_one.code, validation.operator, validation.rule_two.code)
            value = eval(expr,localdict)
            
            if not value:
                self._new_validation_error(cr, uid, payslip_id, validation.id
                                           ,validations_obj.msg_log_4_validation_error(cr, uid, validation.id ,context=context)
                                           ,context)
                self.validation_error = True
    
    def compile_payslips(self, cr, uid, ids, pay_cycle_id, context=None):
        """
         Computing payslips for each one referenced.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: ids of the payslips
        @param pay_cycle_id: payslip run
        @param context: context arguments, like lang, time zone
        """

        if not ids:
            return False
        
        if context is None:
            context = {}
            
        if not self.compute_sheet(cr, uid, ids, context=context):
            
            data_obj = self.pool.get('ir.model.data')
            data_id = data_obj._get_id(cr, uid, 'df_payroll', 'view_payroll_validation_message')
            
            # retrieve the associated view
            view_id = False
            if data_id:
                view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
            
            return {                    
                    'type': 'ir.actions.act_window',
                    'name': _("Computing finished with calc's validation errors!!!"),
                    'view_mode': 'form',
                    'res_model' : 'df.payroll.validation.message',
                    'view_type' : 'form',
                    'views': [(view_id, 'form')],
                    'target' : 'new',
                    'width':'30'
                    }
        
        return True
    
    def update_payroll_in_context(self, cr, uid, payroll_id=False, context=None):
        """
         Util for update payroll in context param.

        @param cr: cursor to database
        @param uid: id of current user
        @param payroll_id: payroll for update
        @param context: context arguments, like lang, time zone

        @return Return context param updated
        """
        payroll =  self.pool.get('hr.payroll').browse(cr, uid, payroll_id, context=context)
        if payroll:
            context.update({'payroll_code': payroll.code, 'payroll_compute_id':payroll_id})
            
        return context
    
    def onchange_payroll_id(self, cr, uid, ids, date_from, date_to, employee_id=False, payroll_id=False,contract_id=False, context=None):
                
        return self.onchange_employee_id(cr, uid, ids, date_from, date_to, employee_id, payroll_id,contract_id, context=context)
    
    def onchange_employee_id(self, cr, uid, ids, date_from, date_to, employee_id=False, payroll_id=False,contract_id=False, context=None):
        #defaults
        if not (employee_id and payroll_id and context):
            return {'value':{
                      'line_ids':[],
                      'name':'',
                      'prepayroll_ids':[],
                      }
            }
        
        context = self.update_payroll_in_context(cr, uid, payroll_id, context)
        
        return super(hr_payslip, self).onchange_employee_id(cr, uid, ids, date_from, date_to, employee_id, contract_id, context)
    
hr_payslip()

class hr_payslip_line(osv.osv):
    '''
    Payslip Line
    '''

    _name = 'hr.payslip.line'
    _inherit = 'hr.payslip.line'
    _description = 'Payslip Line'
    _order = 'contract_id,sequence'

    def _calculate_total_on_payslip(self, cr, uid, ids, name, args, context):
        """
         Calculate total for a salary rule on the payslip.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param name: list of function fields.
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return return total for a salary rule on the payslip.
        """

        if not ids: return {}
        res = {}
        
        for each_line in self.browse(cr, uid, ids, context=context):
            rule_id = each_line.salary_rule_id.id
            employee_id = each_line.employee_id.id          
            slipline_ids = self.search(cr, uid, [('slip_id', '=', each_line.slip_id.id),
                                                 ('salary_rule_id', '=', rule_id),
                                                 ('employee_id', '=', employee_id)
                                                 ], context=context)
            if slipline_ids:     
                if each_line.amount_select == 'fix':
                    res[each_line.id] = each_line.amount
                else:
                    for line in self.browse(cr, uid, slipline_ids, context=context):
                        
                        res[each_line.id] = res.get(each_line.id, 0.00) + line.amount
                        
        return res

    _columns = {
                'worked_days_id': fields.many2one('hr.payslip.worked_days', 'Worked days', select=True),
                'total_on_payslip': fields.function(_calculate_total_on_payslip, method=True, type='float', string='Total Computed', digits_compute=dp.get_precision('Payroll'),store=True ),
                'employee_ci': fields.related('employee_id', 'identification_id', type='char', relation='hr.employee', string='Identification No',store=True),
                'employee_code': fields.related('employee_id', 'code', type='char', relation='hr.employee', string='Code',store=True),
                'employee_name': fields.related('employee_id', 'full_name', type='char', relation='hr.employee', string='Full name',store=True),
                'department_id': fields.related('worked_days_id','department_id', type='many2one', relation='hr.department', string='Department', readonly=True,store=True),
                'department_name': fields.related('department_id','name', type='char', string='Department name', readonly=True,store=True),
        #'code_related': fields.related('prepayroll_id', 'code', type='char', relation='df.payroll.prepayroll', string='Prepayroll reference'),
        #'structure_related': fields.related('prepayroll_id', 'struct_related', type='char', relation='df.payroll.prepayroll', string='Salary structure'),
#        'total': fields.function(_calculate_total, method=True, type='float', string='Total', digits_compute=dp.get_precision('Payroll'),store=True ),
    }

hr_payslip_line()

class hr_payroll_validation(osv.osv):
    """
    Calc's validations.
    The basic function is compare two salary rules.
    """

    _name = 'hr.payroll.validation'
    _description = 'Compute Validation Definition'
    _inherit = 'hr.payroll.validation'
    
    def msg_log_4_validation_error(self, cr, uid, validation_id, context=False):
        
        if not validation_id:
            return ""
        
        validation = self.pool.get('hr.payroll.validation').browse(cr, uid, validation_id, context=context)
        reverse_op_msg = {
                      '<' : _('is greater than or equal'), 
                      '<=': _('is greater than'),
                      '>' : _('is less than or equal'), 
                      '>=': _('is less than'),
                      '==' : _('is not equal'), 
                      '<>': _('is equal'), 
        }
        return '"%s" %s "%s"'%(validation.rule_one.name, reverse_op_msg[validation.operator], validation.rule_two.name)  
    
hr_payroll_validation()

class df_payroll_validation_errors(osv.osv):
    '''
    Payroll validation results
    '''

    _name = 'df.payroll.validation.errors'
    _description = 'Payroll validation results'
    _columns = {
        'name': fields.related('validation_id', 'name', type='char', relation='hr.payroll.validation', string='Compute Validation'),
        'payslip_run_id':fields.many2one('hr.payslip.run', 'Pay cycle'),
        'employee_id': fields.many2one('hr.employee', 'Employee'),
        'validation_id':fields.many2one('hr.payroll.validation', 'Validation'),
        'log': fields.char('Message log', size=255),
    }
df_payroll_validation_errors()
