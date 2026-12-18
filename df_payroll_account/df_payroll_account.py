#-*- coding:utf-8 -*-
'''
Created on 14/12/2012

@author: Ilias Noel
'''

from osv import fields, osv
from tools.translate import _
import math

from datetime import datetime

MINIMO_VALOR_PARA_AJUSTAR_ASIENTO_CONTABLE = 0.0001
"""Mínimo valor para realizar el ajuste del asiento contable"""

class hr_salary_rule(osv.osv):
    _inherit = 'hr.salary.rule'
    _columns = {
        'financial_id': fields.many2one('df.indicator', 'Financial Indicator', domain="[('type', '=', 'normal')]", required=False),
        'account_debit': fields.many2one('account.account', 'Debit Account', domain=[('type','<>','view'), ('type', '<>', 'closed')]),
        'account_credit': fields.many2one('account.account', 'Credit Account', domain=[('type','<>','view'), ('type', '<>', 'closed')],),
    }
hr_salary_rule()

class hr_contract(osv.osv):
    _inherit = 'hr.contract'
    _description = 'Employee Contract'
    _columns = {
        'analytic_account_id':fields.many2one('account.analytic.account', 'Analytic Account'),
        'journal_id': fields.many2one('account.journal', 'Salary Journal'),
    }
hr_contract()

#campos en "hr_payroll_account":
#    journal_id
class df_payslip_run(osv.osv):
    
    _inherit = 'hr.payslip.run'
    _description = 'Payslip Run'
    
    _columns = {
        #'journal_id': fields.many2one('account.journal', 'Expense Journal', states={'draft': [('readonly', False)]}, readonly=True, required=True),
        'journal_id': fields.related('payroll_id', 'journal_id', type='many2one', relation='account.journal', string='Expense Journal', store=True, readonly=True),
        'move_id': fields.many2one('account.move', 'Accounting Entry', readonly=True),
        'ready_from_account': fields.boolean('Ready from account',readonly=True,invisible=True),
        'company_partner_id': fields.related('company_id', 'partner_id', type='many2one', relation='res.company', string="Comnpany's partner", store=True, readonly=True),
    }
    
    _defaults = {
        'ready_from_account': False,
    }
    
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        if 'journal_id' in context:
            vals.update({'journal_id': context.get('journal_id')})
        return super(df_payslip_run, self).create(cr, uid, vals, context=context)

#   Si se decide cancelar la contabilización
#   por ahora no se permite     
    """def cancel_account_entry(self, cr, uid, ids, context=None):

        move_pool = self.pool.get('account.move')
        move_ids = []
        move_to_cancel = []

        for run_id in self.browse(cr, uid, ids, context=context):
            if run_id.move_id:
                move_ids.append(run_id.move_id.id)
                if run_id.move_id.state == 'posted':
                    move_to_cancel.append(run_id.move_id.id)
                    
        move_pool.button_cancel(cr, uid, move_to_cancel, context=context)
        move_pool.unlink(cr, uid, move_ids, context=context)"""

#
    def create_account_entry(self, cr, uid, payslip_run_ids, context=None):
        """
        Create account move lines corresponding to a payslip run.

        @param cr: cursor to database
        @param uid: id of current user
        @param payslip_run_ids: list containing a solitary payslip run id for create account move
        @param context: context arguments, like lang, time zone
        """

        run_id = payslip_run_ids[0]

        move_lines = {}
        
        cr.execute(
            ' select'\
            ' line.slip_id,'\
            ' line.salary_rule_id,'\
            ' line.worked_days_id,'\
            ' line.quantity, line.amount, line.total,'\
            ' rule.account_debit,'\
            ' rule.account_credit,'\
            ' rule.financial_id,'\
            ' line.name,'\
            
            '  case  when wd.cost_center_id is null then emp.account_id '\
            '  else wd.cost_center_id end as cost_center_id '\
            ' /*wd.cost_center_id*/'\
            ' /*emp.cost_center_id*/'\
            
            ' from hr_payslip_run run'\
            ' inner join hr_payslip slip'\
            ' on run.id = %s'\
            ' and slip.payslip_run_id = run.id'\
            ' inner join hr_payslip_line line'\
            ' on line.slip_id = slip.id'\
            
            ' inner join hr_salary_rule rule'\
            ' on line.salary_rule_id = rule.id'\
            
            ' and (rule.account_debit is not null or rule.account_credit is not null)'\
            
            ' inner join hr_employee emp'\
            ' on emp.id = line.employee_id'\
            
            ' left join hr_payslip_worked_days wd'\
            ' on line.worked_days_id = wd.id',(tuple(payslip_run_ids),))
        
        # NOTA: Se puede hacer todo el resumen en la sentencia SQL, pero esta
        #    lógica seguramente cambiará en el futuro y así queda mas claro
        sql_res = cr.dictfetchall()
        
        if not sql_res:
            raise osv.except_osv(_('Not data'), _('There are not lines to post.'))
        
        for tup in sql_res:
                account_debit = tup['account_debit']
                account_credit = tup['account_credit']
                analytic_id = tup['cost_center_id']
                amount = tup['amount']
                name = tup['name']
                financial_id = tup['financial_id']
                
                #debit annotation
                if account_debit != None:
                    key = str(account_debit) + '-' + str(analytic_id) + '-' + 'D'
                    
                    detail = move_lines.get(key, {})
                    line_name = detail.get('name', False)
                    
                    if line_name:
                        if line_name.find(name) == -1:
                            line_name = '%s, %s'%(line_name, name)
                    else:
                        line_name = name
                    
                    if move_lines.has_key(key):
#                        detail = move_lines[key]
                        detail['amount'] += amount
                        detail['name'] = line_name
                    else:
                        move_lines[key] = {
                            'account_id': account_debit,
                            'analytic_account_id': analytic_id,
                            'type': 'D',
                            'amount': amount,
                            'name': line_name,
                            'financial_id': financial_id
                        }
                        
                #credit annotationaccount.move
                if account_credit != None:
                    key = str(account_credit) + '-' + str(analytic_id) + '-' + 'C'
                    
                    detail = move_lines.get(key, {})
                    line_name = detail.get('name', False)
                    
                    if line_name:
                        if line_name.find(name) == -1:
                            line_name = '%s, %s'%(line_name, name)
                    else:
                        line_name = name
                        
                    if move_lines.has_key(key):
#                        detail = move_lines[key]
                        detail['amount'] += amount
                        detail['name'] = line_name
                    else:
                        move_lines[key] = {
                            'account_id': account_credit,
                            'analytic_account_id': analytic_id,
                            'type': 'C',
                            'amount': amount,
                            'name': line_name,
                            'financial_id': financial_id
                        }
        self.save_entry(cr, uid, run_id, move_lines.itervalues(), context)
        
        return True
        
    def save_entry(self, cr, uid, run_id, lines, context=None):
        """
        Create the account move corresponding to a payslip run.

        @param cr: cursor to database
        @param uid: id of current user
        @param run_id: payslip run id for create account move
        @param lines: move lines for create a payslip run's account move
        @param context: context arguments, like lang, time zone
        """

        if not context:
            context = {}
        run_obj = self.browse(cr, uid, run_id, context=context)
        
        move_pool = self.pool.get('account.move')
        period_pool = self.pool.get('account.period')
        timenow = run_obj.date_end
        
        # process entries
        line_ids = []
        
        debit_sum = 0.0    #No hay que hacer ajuste
        credit_sum = 0.0
        
        #obtener el periodo contable    
        search_periods = period_pool.find(cr, uid, run_obj.date_end, context=context)
        period_id = search_periods[0]

        narration = _('Payslip Batches of %s - %s') % (run_obj.date_start, run_obj.date_end)
        
        if not run_obj.journal_id:
            raise osv.except_osv(_('Not journal'), _('The payslip run has not a journal.'))
        
        move = {
            'narration': run_obj.name,#narration,
            'date': timenow,
            'ref': run_obj.id, # TODO: que poner aqui?
            'journal_id': run_obj.journal_id.id,
            'period_id': period_id,
            'module':'df_payroll_account',
        }
        
        partner_id = run_obj.company_partner_id.id
        for line in lines:
            #amt = slip.credit_note and -line.total or line.total ???
            if line['amount'] < MINIMO_VALOR_PARA_AJUSTAR_ASIENTO_CONTABLE:
                continue

            if line['type'] == 'D':
                debit_line = (0, 0, {
                'name': line['name'],
                'date': timenow,
                'partner_id': partner_id,
                'account_id': line['account_id'],
                'journal_id': run_obj.journal_id.id,
                'period_id': period_id,
                'debit': line['amount'],
                'credit': 0.0,
                'analytic_account_id': line['analytic_account_id'],
                'indicator_id': line['financial_id'],
                'tax_code_id': False,
                'tax_amount': 0.0, })
                
                debit_sum += line['amount']
                line_ids.append(debit_line)
                
            if line['type'] == 'C':
                credit_line = (0, 0, {
                'name': line['name'],
                'date': timenow,
                'partner_id': partner_id,
                'account_id': line['account_id'],
                'journal_id': run_obj.journal_id.id,
                'period_id': period_id,
                'debit': 0.0,
                'credit': line['amount'],
                'analytic_account_id': line['analytic_account_id'],
                'indicator_id': line['financial_id'],
                'tax_code_id': False,
                'tax_amount': 0.0, })
                
                credit_sum += line['amount']
                line_ids.append(credit_line)
            
        # Crear línea de ajuste
        diferencia = debit_sum - credit_sum
        if math.fabs(diferencia) >= MINIMO_VALOR_PARA_AJUSTAR_ASIENTO_CONTABLE:
            adjust = {}
            acc_id = None
            if diferencia > 0.0: #debit_sum > credit_sum:
                    acc_id = run_obj.journal_id.default_credit_account_id.id
                    if not acc_id:
                        raise osv.except_osv(_('Configuration Error !'),_('The Expense Journal "%s" has not properly configured the Credit Account!')%(run_obj.journal_id.name))
                    adjust = {
                              'debit': 0.0,
                              'credit': diferencia,
                    }
            elif diferencia < 0.0: #debit_sum < credit_sum:
                    acc_id = run_obj.journal_id.default_debit_account_id.id
                    if not acc_id:
                        raise osv.except_osv(_('Configuration Error !'),_('The Expense Journal "%s" has not properly configured the Debit Account!')%(run_obj.journal_id.name))
                    adjust =  {
                        'debit': math.fabs(diferencia),
                        'credit': 0.0,
                    }
            adjust.update({
                        'name': _('Adjustment Entry'),
                        'date': timenow,
                        'partner_id': partner_id,
                        'account_id': acc_id,
                        'journal_id': run_obj.journal_id.id,
                        'period_id': period_id,
                    })
            line_ids.append((0, 0, adjust))
            
        #     Las lineas deben ya formar una entrada sin descuadre
        #     Creo que una buena idea seria mostrar una vista previa de las lineas
        #     antes de hacer la entrada en contabilidad
        
        # Crear el movimiento en contabilidad
        move.update({'line_id': line_ids})
        move_id = move_pool.create(cr, uid, move, context=context)
        
        # update payslip_run with: move_id
        #    move_id se usaría al cancelar el move en caso de Cancelar el payslip_run
        # Por ahora el payslip_run no se cancela
        self.write(cr, uid, [run_id], {'move_id': move_id}, context=context)
        context['write'] = 'payroll'
        # "post" the MOVE
        #if run_obj.journal_id.entry_posted:
        move_pool.post(cr, uid, [move_id], context=context)
            
#    # Redefining "close_payslip_run" without calling "super" method
#    def close_payslip_run(self, cr, uid, ids, context=None):
#            
#        #super(df_payslip_run, self).close_payslip_run(cr, uid, ids, context=context)
#        
#        res = self.pool.get('hr.salary.rule').search(cr, uid, ['|',('account_debit', '!=', False),
#                                                          ('account_credit', '!=', False)],
#                                                context=context, count=True)
#        if res == 0:
#            raise osv.except_osv(_('Configuration Error !'),_('You must configure at least one salary rule with account information, in order to generate a right journal entry.'))
#            
#        self.create_account_entry(cr, uid, ids, context=context)
#        
#        return self.write(cr, uid, ids, {'state': 'close'}, context=context)
    
    # Redefining "waiting_payslip_run", without calling "super" method
    def waiting_payslip_run(self, cr, uid, ids, context=None):
        """
        This is a workflow method. It is responsible for generate move lines for accounting.
        
        In another method is necessary to update "list_for_close" column to "True" when the move lines could be posted.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param context: context arguments, like lang, time zone

        @return : True if the move lines have been generated, otherwise False
        """
        
        if not ids:
            return False
            
        res = self.pool.get('hr.salary.rule').search(cr, uid, ['|',('account_debit', '!=', False),
                                                          ('account_credit', '!=', False)],
                                                context=context, count=True)
        if res == 0:
            raise osv.except_osv(_('Configuration Error !'),_('You must configure at least one salary rule with account information, in order to generate a right journal entry.'))
            
        res = self.create_account_entry(cr, uid, ids, context=context)
        if res:
            res = self.write(cr, uid, ids, {'to_wait':True}, context=context)
            
        return res
    
    def check_list_for_close(self, cr, uid, ids, context=None):
        """
        This is a workflow method. It is responsible for check if the payslip run is list
        for close, from df_payroll_account module. It check 'ready_from_account' flag.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param context: context arguments, like lang, time zone

        @return : True if the payslip run could be closed, otherwise False
        """

        if not ids: 
            return False
        
        payslip_run = self.browse(cr, uid, ids[0], context=context)
        
        if not payslip_run.ready_from_account:
            return False
        
        return super(df_payslip_run, self).check_list_for_close(cr, uid, ids, context=context)
    
    def set_ready_from_account(self, cr, uid, ids, ready=True,context=None):
        """
        Method for set 'ready_from_account' flag value.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be writen
        @param context: context arguments, like lang, time zone
        """

        if not ids: 
            return False
        
        self.write(cr, uid, ids, {'ready_from_account':ready}, context=context)
        
        return True
    
    def onchange_payroll(self, cr, uid, ids, payroll_id=False,context=None):
        
        result = {}
        
        if payroll_id:
            payroll = self.pool.get('hr.payroll').browse(cr,uid,payroll_id,context=context)
            if payroll.journal_id:
                result = {'value': { 'journal_id':payroll.journal_id.id}}
            
        return result
    
    def unlink(self, cr, uid, ids, context=None):
        
        if not context:
            context = {}
        
        run_move_ids = []
        for run in self.browse(cr, uid, ids, context=context):
            if run.move_id:
                run_move_ids.append(run.move_id.id)
        
        context['delete'] = 'payroll'
        self.pool.get('account.move').unlink(cr, uid, run_move_ids, context=context)
        
        return super(df_payslip_run, self).unlink(cr, uid, ids, context=context)
    
df_payslip_run()

class hr_payroll(osv.osv):
    _name = 'hr.payroll'
    _inherit = 'hr.payroll'
    _columns = {
        'journal_id': fields.many2one('account.journal', 'Expense Journal', required=True),
        'indicator_id': fields.many2one('df.indicator', 'Indicator', domain="[('type', '=', 'normal')]", required=True),
    }
    
    def get_default_payroll_journal(self, cr, uid, context=None):
        
        pool_account_journal = self.pool.get('account.journal')
        payroll_jornal_ids = pool_account_journal.search(cr,uid,[('type', '=', 'payroll'),],context=context)
                
        return payroll_jornal_ids[0] if payroll_jornal_ids else None
    
    def get_default_payroll_indicator(self, cr, uid, context=None):
        
        pool_account_indicator = self.pool.get('df.indicator')
        payroll_indicator_ids = pool_account_indicator.search(cr,uid,[('name', 'ilike', '%salario%'),],context=context)
                
        return payroll_indicator_ids[0] if payroll_indicator_ids else None
     
    _defaults = {  
        'journal_id':get_default_payroll_journal,
        'indicator_id': get_default_payroll_indicator,
    }
hr_payroll()

class account_move(osv.osv):
    _name = "account.move"
    _description = "Account Entry"
    _inherit = 'account.move'
    
    def post(self, cr, uid, ids, context=None):
        
        result = super(account_move, self).post(cr, uid, ids, context=context)
        if result:
            payslip_run_obj = self.pool.get('hr.payslip.run')
            payslip_run_ids = payslip_run_obj.search(cr, uid,[('move_id','in',ids)],context=context)
            payslip_run_obj.set_ready_from_account(cr, uid, payslip_run_ids, context=context)
             
        return result
    
    def button_validate(self, cursor, user, ids, context=None):
        
        result = super(account_move, self).button_validate(cursor, user, ids, context=context)

        if result:
            payslip_run_obj = self.pool.get('hr.payslip.run')
            payslip_run_ids = payslip_run_obj.search(cursor,user,[('move_id','in',ids)],context=context)
            payslip_run_obj.set_ready_from_account(cursor, user, payslip_run_ids, context=context)
            
#            for payslip_run_id in payslip_run_obj.search(cursor,user,[('move_id','in',ids)],context=context):
#                payslip_run_obj.update_ledgers(cursor, user, [payslip_run_id], context=context)
#            
        return result
    
    def unlink(self, cr, uid, ids, context=None):
         
        payslip_run_obj = self.pool.get('hr.payslip.run')
            
        for payslip_run_id in payslip_run_obj.search(cr,uid,[('move_id','in',ids)],context=context):
            
            payslip_run_obj.write(cr, uid, payslip_run_id, {'canceled':True}, context=context)
        
        return super(account_move, self).unlink(cr, uid, ids, context=context)
        
account_move()

class df_payroll_account_installer(osv.osv_memory):
    """
    Model installer for update all required fields for models extended in this module.
    """
    _name = 'df.payroll.account.installer'
    _columns = {
        'name': fields.char('Name', size = 128),
    }
               
    def _update_payroll_journall(self, cr, uid, *args):
        payroll_obj = self.pool.get('hr.payroll')
        default_journal_id = payroll_obj.get_default_payroll_journal(cr, uid)
        if default_journal_id:
            payroll_ids = payroll_obj.search(cr, uid, [('journal_id','=',False)])
            payroll_obj.write(cr, uid, payroll_ids, {'journal_id':default_journal_id})
        
class df_hr_holidays_subsidiary_ledger(osv.osv):
    _inherit = "df.hr.holidays.subsidiary.ledger"
                
    def close_initial_charge(self, cr, uid,*args):
        """
        This method close initial charge for holiday ledger.
        Making all pertinent actions once holiday ledger is filled.
            1. Generate the account move with the total account in the holiday account (May be 492)
            2. Activate corresponding menu items (check holiday ledger, requesting holidays, etc.)

        @param cr: cursor to database
        @param uid: id of current user
        @param args: other arguments
        """

        context = {}
        user = self.pool.get('res.users').browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        
        user = self.pool.get('res.users').browse(cr,uid,uid)
        company = user.company_id
        
        obj_sub_employee = self.pool.get('df.hr.holidays.subsidiary.ledger.employee')
        total_amount_sub = 0.00
        sub_employee_ids = obj_sub_employee.search(cr,uid,[])
        for record in obj_sub_employee.browse(cr,uid,sub_employee_ids):
            total_amount_sub += record.total_amounts_months
            
        if total_amount_sub != 0.00:
            payroll_obj = self.pool.get('hr.payroll')
            
            journal_id = payroll_obj.get_default_payroll_journal(cr, uid, context=context)
            indicator_id = payroll_obj.get_default_payroll_indicator(cr, uid, context=context)
            
            if journal_id and indicator_id:
                
                journal = self.pool.get('account.journal').browse(cr, uid, journal_id, context=context)
                acc_id = journal.default_debit_account_id.id if journal.default_debit_account_id else None 
                if not acc_id:
                    raise osv.except_osv(_('Configuration Error !'),_('The Expense Journal "%s" has not properly configured the Debit Account!')%(journal.name))
                
                narration = 'Carga inicial del submayor de vacaciones'
                
                partner_id = company.partner_id.id
                
                employee_id = self.pool.get('hr.employee').search(cr, uid, [('user_id','=',uid)], context=context)
                
                if not employee_id:
                    raise osv.except_osv(_('Configuration Error !'),_('You must be an employee to perform this operation.'))
                
                employee_fields = self.pool.get('hr.employee').read(cr, uid, employee_id[0], ['account_id'], context=context)
                if not (employee_fields and employee_fields['account_id']):
                    raise osv.except_osv(_('Configuration Error !'),_('You can not perform this operation because you has not belong to a cost center.'))
                
                analytic_account_id = employee_fields['account_id'][0]
                
                line_ids = [
                            # Línea correspondiente al débito a la cuenta de gasto
                            (0, 0,{
                                    'name': 'Gasto por carga inicial del submayor de vacaciones',
                                    'account_id': acc_id,
                                    'type': 'D',
                                    'debit': total_amount_sub,
                                    'credit': 0.0,
                                    'partner_id': partner_id,
                                    'indicator_id': indicator_id,
                                    'analytic_account_id': analytic_account_id,
                                    }),
                            # Línea correspondiente al crédito a la cuenta de vacaciones
                            (0, 0,{
                                    'name': 'Submayor de vacaciones',
                                    'account_id': company.holidays_account_id.id,
                                    'type': 'C',
                                    'debit': 0.0,
                                    'credit': total_amount_sub,
                                    'partner_id': partner_id,
                                    'analytic_account_id': analytic_account_id,
                                    })
                ]
                
                initial_period_ids = self.pool.get('account.period').search(cr, uid,
                           [
                               ('state', '=', 'draft'),
                               ('special', '=', False),
                               ('initial', '=', True),
                               ('company_id', '=', company.id)
                           ], order='date_start ASC')
                
                move_date = datetime.now().strftime('%Y-%m-%d')
                
                if initial_period_ids:
                    period_id = initial_period_ids[0]
                    move_date = self.pool.get('account.period').browse(cr,uid,initial_period_ids[0],context=context).date_start
                else:
                    search_periods = self.pool.get('account.period').find(cr, uid, move_date, context=context)
                    period_id = search_periods[0] if search_periods else None
                
                if not period_id:
                    raise osv.except_osv(_('Error !'),_('There is not a valid active period for make the account move (the initial period neither period for actual date).'))
                    
                move = {
                    'narration': narration,
                    'date': move_date,
                    'journal_id': journal_id,
                    'period_id': period_id,
                    'module':'df_payroll_account',
                    'line_id': line_ids,
                }
                
                move_pool = self.pool.get('account.move')
                move_id = move_pool.create(cr, uid, move, context=context)
                
                context['write'] = 'payroll'
                move_pool.post(cr, uid, [move_id], context=context)
                
                if company and not company.holidays_initial_charge_done:
                    self.pool.get('res.company').write(cr,uid,[company.id],{'holidays_initial_charge_done':True}, context=context)
                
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

df_hr_holidays_subsidiary_ledger()
