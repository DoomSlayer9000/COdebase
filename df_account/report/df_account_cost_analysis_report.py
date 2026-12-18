# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
'''
    This file contains the code to print the Analysis Report
'''

import time
from tools.translate import _
from report import report_sxw
import pooler
from datetime import datetime, timedelta
from dateutil.relativedelta import *
from dateutil.easter import *
from dateutil.rrule import *
from dateutil.parser import *
from datetime import *


class df_account_cost_analysis_report(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary 
    data to show in the report document.            
    '''

    def set_context(self, objects, data, ids, report_type=None):
        '''
        Function set_context: Updates the local variables to be used from RML file and others functions of own file.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False    
        @param objects: list of account objects
                    type: list
                    default value: False
        @param ids: list of account ids
                    type: list
                    default value: False
        @param report_type: type of report to be printed
                    type: string
                    default value: None 
        @return: No return
        '''
        new_ids = ids
        obj_move = self.pool.get('account.move.line')
        self.sortby = data['form'].get('sortby', 'sort_date')
        self.query = obj_move._query_get(self.cr, self.uid, obj='l',
                                 context=data['form'].get('used_context', {}))
        ctx2 = data['form'].get('used_context', {}).copy()
        self.init_balance = data['form'].get('initial_balance', True)
        if self.init_balance:
            ctx2.update({'initial_bal': True})
        self.init_query = obj_move._query_get(self.cr, self.uid, obj='l',
                                              context=ctx2)
        self.display_account = data['form']['display_account']
        self.target_move = data['form'].get('target_move', 'all')
        ctx = self.context.copy()
        ctx['fiscalyear'] = data['form']['fiscalyear_id']
        if data['form']['filter'] == 'filter_period':
            ctx['periods'] = data['form']['periods']
        elif data['form']['filter'] == 'filter_date':
            ctx['date_from'] = data['form']['date_from']
            ctx['date_to'] = data['form']['date_to']
        ctx['state'] = data['form']['target_move']
        self.context.update(ctx)
        if (data['model'] == 'ir.ui.menu'):
            new_ids = [data['form']['chart_account_id']]
            objects = self.pool.get('account.account').browse(self.cr,
                                                          self.uid, new_ids)
        return super(df_account_cost_analysis_report, self).\
            set_context(objects, data, new_ids, report_type=report_type)

    def __init__(self, cr, uid, name, context=None):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown 
        in PDF document.
        '''
        if context is None:
            context = {}
        super(df_account_cost_analysis_report, self).__init__(cr, uid, name,
                                                              context=context)
        self.query = ""
        self.tot_currency = 0.0
        self.style_parameter = 0
        self.period_sql = ""
        self.sold_accounts = {}
        self.sortby = 'sort_date'
        self.localcontext.update({
            'time': time,
            'analytic_lines': self.analytic_lines,
            'sum_debit_account': self._sum_debit_account,
            'sum_credit_account': self._sum_credit_account,
            'sum_balance_account': self._sum_balance_account,
            'sum_currency_amount_account': self._sum_currency_amount_account,
            'get_children_accounts': self.get_children_accounts,
            'get_fiscalyear': self._get_fiscalyear,
            'get_journal': self._get_journal,
            'get_account': self._get_account,
            'get_start_period': self.get_start_period,
            'get_end_period': self.get_end_period,
            'get_filter': self._get_filter,
            'get_sortby': self._get_sortby,
            'get_start_date': self._get_start_date,
            'get_end_date': self._get_end_date,
            'get_target_move': self._get_target_move,
            'get_company_name': self._get_company_name,
            'get_company_code': self._get_company_code,
            'get_company_logo': self._get_company_logo,
            'get_currency': self._get_currency,
            'get_chart_account_name': self._get_chart_account_name,
            'get_chart_account_code': self._get_chart_account_code,
            'get_sum_debit_account_chart_account': self.\
                                            _sum_debit_account_chart_account,
            'get_sum_credit_account_chart_account': self.\
                                            _sum_credit_account_chart_account,
            'get_currency_chart_account': self._currency_chart_account,
            'get_levels_count': self._get_levels_count,
            'is_out_of_level': self._out_of_level,
            'get_selected_level': self._get_selected_level,
            'set_style_parameter': self._set_style_parameter,
            'get_children_analytic_accounts': self._get_children_analytic_accounts,
            'get_move': self.get_move_analytic_line,
            'get_credit_move_line': self._get_credit_move_line,
            'get_debit_move_line': self._get_debit_move_line,
            'get_month': self._get_month,
            'get_debit_real_month': self._get_debit_real_month,
            'get_credit_real_month': self._get_credit_real_month,
            'get_amount_month_behind': self._get_amount_month_behind,
            'get_real_amount': self._get_real_amount,
            'get_currency_analytic_account': self.\
                                                _get_currency_analytic_account,
            'get_debit_general_account': self._get_debit_general_account,
            'get_credit_general_account': self._get_credit_general_account,
            'get_balance_general_account': self._get_balance_general_account,
            'get_indicator': self.get_indicator,
            'get_account_currency': self._get_account_currency,
            'display_currency': self._display_currency,
            'get_original_currency': self._get_original_currency,
            'get_company_nae': self._get_company_nae,
            'get_company_reeup': self._get_company_reeup,
            'get_indicators': self._get_indicators,
            'get_account_types': self._get_account_types,
            'get_title': self._get_title,
            
        })
        self.context = context
        
    def _get_title(self, data):
        '''
        Function _get_title: Returns the report title.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a report title.
                type: string
        '''  
        if data['form']['account_type'] == 'all':
            return _('Analysis Report')
        if data['form']['account_type'] == 'income':
            return _('Incomes Report')
        if data['form']['account_type'] == 'expense':
            return _('Expenses Report')
        
    
    def _get_account_types(self, data):
        '''
        Function _get_account_types: Returns the account types to show in the document.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns an account type name.
                type: string
        '''
        return data['form']['account_type']
    

    def _get_credit_general_account(self, data, account):
        '''
        Function _get_credit_general_account: Calculates the credit of account\
        indicated by parameter.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False   
        @param account: account to calculate its credit
                    type: account object
        @return: Returns the general credit of account indicated.
                type: float
        '''
        credit = 0.0
        analytic_accounts = self._get_children_analytic_accounts(account)
        for ac in analytic_accounts:
            credit = credit + self._get_credit_real_month(data, ac, account)
        return credit

    def _get_debit_general_account(self, data, account):
        '''
        Function _get_debit_general_account: Calculates the debit of account\
        indicated by parameter.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False   
        @param account: account to calculate its debit
                    type: account object
        @return: Returns the general debit of account indicated.
                type: float
        '''
        debit = 0.0
        analytic_accounts = self._get_children_analytic_accounts(account)
        for ac in analytic_accounts:
            debit = debit + self._get_debit_real_month(data, ac, account)
        return debit

    def _get_balance_general_account(self, data, account):
        '''
        Function _get_balance_general_account: Calculates the balance of account\
        indicated by parameter.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False   
        @param account: account to calculate its balance
                    type: account object
        @return: Returns the general balance of account indicated.
                type: float
        '''
        return self._get_debit_general_account(data, account) - self.\
                                    _get_credit_general_account(data, account)

    def _get_currency_analytic_account(self, account):        
        '''
        Function _get_currency_analytic_account: returns the currency's name \
        of analytic account indicated by parameter         
        @param account: analytic account object
                type: analytic account object
        @return: Returns the currency's name of analytic account.
                type: string
        '''        
        return account.currency_id.name

    def _get_real_amount(self, data, analytic_account, account):
        '''
        Function _get_real_amount: calculates the real amount of analytic \
        account joined with a respective account.        
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False 
        @param analytic_account: analytic account object to search its real amount
                type: analytic account object
        @param account: account object to search its real amount
                type: account object
        @return: Returns the real amount of analytic account joined with \
        a respective account.
                type: float
        '''
        period_id = data['form']['period_from']
        debit = 0.0
        credit = 0.0
        lines_account_model = self.pool.get('account.move.line')
        lines_ids = lines_account_model.search(self.cr, self.uid,
                   [('analytic_account_id', '=', analytic_account.id),
                    ('account_id', '=', account.id),
                    ('period_id', '=', period_id)])
        lines_objs = self.pool.get('account.move.line').\
                    browse(self.cr, self.uid, lines_ids)
        for line in lines_objs:
            debit = debit + line.debit
            credit = credit + line.credit
        return debit - credit

    def _get_amount_month_behind(self, data, account):
        '''
        Function _get_real_amount: calculates the real amount of analytic \
        account joined with a respective account.        
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False 
        @param account: analytic account object to calculate its behind month amount
                type: analytic account object
        @return: Returns the month behind amount of analytic account joined \
        with a respective account.
                type: float
        '''
        period_id = data['form']['period_from']
        period = self.pool.get('account.period').browse(self.cr, self.uid,
                                            period_id, context=self.context)
        start_date = period.date_start
        debit = 0.0
        credit = 0.0
        datos = start_date.split('-')
        mes = datos[1]
        if mes == '01':
            return 0.0
        mes = int(mes)
        mes = mes - 1
        if mes < 10:
            mes = '0' + str(mes)
        datos[1] = str(mes)
        date = '-'.join(datos)
        period = self.pool.get('account.period')
        period_id = period.search(self.cr, self.uid, [('date_start', '=',
                                                                    date)])
        lines_account_model = self.pool.get('account.move.line')
        lines_ids = lines_account_model.search(self.cr, self.uid,
                   [('analytic_account_id', '=', account.id),
                    ('period_id', '=', period_id)])
        lines_objs = self.pool.get('account.move.line').\
                                browse(self.cr, self.uid, lines_ids)

        for line in lines_objs:
            debit = debit + line.debit
            credit = credit + line.credit
        return debit - credit

    def _get_debit_real_month(self, data, analytic_account, account):
        '''
        Function _get_debit_real_month: calculates the debit of analytic \
        account joined with a respective account for the real month.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False 
        @param analytic_account: analytic account object to calculate its debit on the real month
                type: analytic account object
                default value: False
        @param account: account object
                type: account object to calculate its debit on the real month
                default value: False
        @return: Returns the debit of analytic account joined with a \
        respective account for the real month.
                type: float
        '''
        period_id = data['form']['period_from']
        debit = 0.0
        lines_account_model = self.pool.get('account.move.line')
        lines_ids = lines_account_model.search(self.cr, self.uid,
               [('analytic_account_id', '=', analytic_account.id),
            ('account_id', '=', account.id), ('period_id', '=', period_id)])
        lines_objs = self.pool.get('account.move.line').\
                    browse(self.cr, self.uid, lines_ids)
        for line in lines_objs:
            debit = debit + line.debit
        return debit

    def _get_credit_real_month(self, data, analytic_account, account):
        '''
        Function _get_credit_real_month: calculates the credit of analytic \
        account joined with a respective account for the real month.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False 
        @param analytic_account: analytic account object to calculate its credit on the real month
                type: analytic account object
                default value: False
        @param account: account object
                type: account object to calculate its credit on the real month
                default value: False
        @return: Returns the credit of analytic account joined with a \
        respective account for the real month.
                type: float
        '''
        period_id = data['form']['period_from']
        credit = 0.0
        lines_account_model = self.pool.get('account.move.line')
        lines_ids = lines_account_model.search(self.cr, self.uid,
               [('analytic_account_id', '=', analytic_account.id),
            ('account_id', '=', account.id), ('period_id', '=', period_id)])
        lines_objs = self.pool.get('account.move.line').browse(self.cr,
                                                       self.uid, lines_ids)
        for line in lines_objs:
            credit = credit + line.credit
        return credit

    def _get_month(self, data):
        '''
        Function _get_month: Obtains the month which needs to print report
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False 
        @return: Returns month's name.
                type: string
        '''
        period_id = data['form']['period_from']
        period = self.pool.get('account.period').browse(self.cr, self.uid,
                                            period_id, context=self.context)
        start_date = period.date_start
        datos = start_date.split('-')
        mes = datos[1]
        if mes == '01':
            return _('January')
        if mes == '02':
            return _('February')
        if mes == '03':
            return _('March')
        if mes == '04':
            return _('April')
        if mes == '05':
            return _('May')
        if mes == '06':
            return _('June')
        if mes == '07':
            return _('July')
        if mes == '08':
            return _('August')
        if mes == '09':
            return _('September')
        if mes == '10':
            return _('October')
        if mes == '11':
            return _('November')
        if mes == '12':
            return _('December')

    def _set_style_parameter(self, data):
        '''
        Function _set_style_parameter: Function to be used from rml file for
        the document style
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: Returns 0 or 1.
        '''
        if self.style_parameter == 0:
            self.style_parameter = 1
            return self.style_parameter
        else:
            self.style_parameter = 0
            return self.style_parameter

    def _get_selected_level(self, data):
        '''
        Function _get_selected_level: Function to obtain the level of account to be shown in the document.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: Returns 0 or 1.
        '''
        level = data['form'].get('levels_count')
        return int(level)

    def _get_levels_count(self, data):
        '''
        Function _get_levels_count: Function to obtain the selected level across wizard.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: a level.
                type: integer
        '''
        if data['form'].get('levels_count') == False:
            return -1
        return data['form'].get('levels_count')

    def _out_of_level(self, data, account):
        '''
        Function _out_of_level: Function to know if and account itn't belong to a level range.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: True or False.
                type: boolean
        '''
        aux = int(self._get_levels_count(data))
        if aux != -1:
            aux2 = account.level
            if aux2 > aux:
                return True
            return False
        return False

    def _currency_chart_account(self, data):
        '''
        Function _currency_chart_account: Function to get the currency of selected chart account.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: currency name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                currency_id.name
        return ''

    def _sum_credit_account_chart_account(self, data):
        '''
        Function _sum_credit_account_chart_account: Function to calculate the total credit of selected chart account.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: sum of credits of selected chart account.
                type: float
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            account = pooler.get_pool(self.cr.dbname).get('account.account').\
                    browse(self.cr, self.uid, data['form']['chart_account_id'])
        if account.type == 'view':
            return account.credit
        move_state = ['draft', 'posted']
        if self.target_move == 'posted':
            move_state = ['posted', '']
        self.cr.execute('SELECT sum(credit) \
                FROM account_move_line l \
                JOIN account_move am ON (am.id = l.move_id) \
                WHERE (l.account_id = %s) \
                AND (am.state IN %s) \
                AND ' + self.query + ' ', (account.id, tuple(move_state)))
        sum_credit = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT sum(credit) \
                    FROM account_move_line l \
                    JOIN account_move am ON (am.id = l.move_id) \
                    WHERE (l.account_id = %s) \
                    AND (am.state IN %s) \
                    AND ' + self.init_query + ' ',
                (account.id, tuple(move_state)))
            # Add initial balance to the result
            sum_credit += self.cr.fetchone()[0] or 0.0
        return sum_credit

    def _sum_debit_account_chart_account(self, data):
        '''
        Function _sum_debit_account_chart_account: Function to calculate the total debit of selected chart account.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @return: sum of debits of selected chart account.
                type: float
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                                    False):
            account = pooler.get_pool(self.cr.dbname).get('account.account').\
                    browse(self.cr, self.uid, data['form']['chart_account_id'])
        if account.type == 'view':
            return account.debit
        move_state = ['draft', 'posted']
        if self.target_move == 'posted':
            move_state = ['posted', '']
        self.cr.execute('SELECT sum(debit) \
                FROM account_move_line l \
                JOIN account_move am ON (am.id = l.move_id) \
                WHERE (l.account_id = %s) \
                AND (am.state IN %s) \
                AND ' + self.query + ' ',
                (account.id, tuple(move_state)))
        sum_debit = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT sum(debit) \
                    FROM account_move_line l \
                    JOIN account_move am ON (am.id = l.move_id) \
                    WHERE (l.account_id = %s) \
                    AND (am.state IN %s) \
                    AND ' + self.init_query + ' ',
                    (account.id, tuple(move_state)))
            # Add initial balance to the result
            sum_debit += self.cr.fetchone()[0] or 0.0
        return sum_debit

    def _sum_currency_amount_account(self, account):
        '''
        Function _sum_currency_amount_account: Function to calculate the total sum of amounts in other currency for an specific account.
        @param data: the form arguments from Wizard like chart_account_id
                type: dictionary
                default value: False
        @param account: account object to calculate its amount in other currency
                type: account object
        @return: sum of amounts of selected of specific account in other currency.
                type: float
        '''
        self.cr.execute('SELECT sum(l.amount_currency) AS tot_currency \
                FROM account_move_line l \
                WHERE l.account_id = %s AND %s' % (account.id, self.query))
        sum_currency = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT sum(l.amount_currency) AS tot_currency \
                            FROM account_move_line l \
                            WHERE l.account_id = %s AND %s ' % (account.id,
                                                            self.init_query))
            sum_currency += self.cr.fetchone()[0] or 0.0
        return sum_currency

    def _get_currency(self, data):
        '''
        Function _get_currency: Returns the currency name of the company.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a currency name.
                type: string
        '''     
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                                    False):
            obj_currency = pooler.get_pool(self.cr.dbname).\
            get('account.account').browse(self.cr, self.uid,
                  data['form']['chart_account_id']).company_id.currency_id
            return obj_currency.name
        return ''

    def _get_chart_account_name(self, data):
        '''
        Function _get_chart_account_name: Returns the chart account name.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a chart account name.
                type: string
        ''' 
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
            browse(self.cr, self.uid, data['form']['chart_account_id']).name
        return 'Independents Accounts'

    def _get_chart_account_code(self, data):
        '''
        Function _get_chart_account_name: Returns the chart account code.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a chart account code.
                type: string
        ''' 
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
            browse(self.cr, self.uid, data['form']['chart_account_id']).code
        return ''

    def _get_company_name(self, data):
        '''
        Function _get_company_name: Returns the company name.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a company name.
                type: string
        '''  
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
             browse(self.cr, self.uid, data['form']['chart_account_id']).\
             company_id.name
        return ''

    def _get_company_logo(self, data):
        '''
        Function _get_company_logo: Returns the company logo.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a company logo.
                type: string
        '''  
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.logo
        return ''

    def _get_company_code(self, data):
        '''
        Function _get_chart_account_name: Returns the chart account code.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a chart account code.
                type: string
        '''  
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.code
        return ''

    def _get_target_move(self, data):
        '''
        Function _get_target_move: Returns the Target Move
        selected from the filter across the wizard".
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns Target Move.
                type: string
        '''
        if data.get('form', False) and data['form'].get('target_move', False):
            if data['form']['target_move'] == 'all':
                return _('All Entries')
            return _('All Posted Entries')
        return ''

    def _get_start_date(self, data):
        '''
        Function _get_start_date: Returns the Start Date if it was selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns Start Date.
                type: string
        '''          
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''

    def _get_end_date(self, data):
        '''
        Function _get_end_date: Returns the End Date if it was selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns End Date.
                type: string
        ''' 
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def _get_filter(self, data):
        '''
        Function _get_filter: Returns the  parameter of filter selected across the Wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns the filter selected.
                type: string
        '''     
        if data['form']['filter'] == 'unreconciled':
            return _('Unreconciled Entries')
        return super(third_party_ledger, self)._get_filter(data)

    def get_start_period(self, data):
        '''
        Function _get_start_period: Returns the Start Period if it was selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns Start Period.
                type: string
        '''    
        if data.get('form', False) and data['form'].get('period_from', False):
            return pooler.get_pool(self.cr.dbname).get('account.period').\
                browse(self.cr, self.uid, data['form']['period_from']).name
        return ''

    def get_end_period(self, data):
        '''
        Function get_end_period: Returns the End Period if it was selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns End Period.
                type: string
        ''' 
        if data.get('form', False) and data['form'].get('period_to', False):
            return pooler.get_pool(self.cr.dbname).get('account.period').\
                browse(self.cr, self.uid, data['form']['period_to']).name
        return ''

    def _get_journal(self, data):
        '''
        Function _get_journal: Returns a list of Journals Code.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a list of Journals Code.
                type: string
        '''  
        codes = []
        if data.get('form', False) and data['form'].get('journal_ids', False):
            self.cr.execute('select code from account_journal where id IN %s',
                            (tuple(data['form']['journal_ids']),))
            codes = [x for x, in self.cr.fetchall()]
        return codes

    def _get_fiscalyear(self, data):
        '''
        Function _get_fiscalyear: Returns the fiscal year selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns Fiscal Year name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('fiscalyear_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').\
                browse(self.cr, self.uid, data['form']['fiscalyear_id']).name
        return ''

    def _get_fiscalyear_date_start(self, data):
        '''
        Function _get_fiscalyear_date_start: Returns the start date of selected fiscal year.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns start date of fiscal year.
                type: string
        '''
        if data.get('form', False) and data['form'].get('fiscalyear_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').\
                browse(self.cr, self.uid, data['form']['fiscalyear_id']).\
                date_start
        return ''
    
    

    def get_children_accounts(self, account, data):
        '''
        Function get_children_accounts: Returns a dictionary with children \
        accounts of the account introduced by parameter".
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param account: account object to obtain its children account
                    type: account object
        @return: Returns a dictionary of accounts.
                type: dictionary
        '''
        res = []
        self.display_account = 'movement'
        currency_obj = self.pool.get('res.currency')
        ids_acc = self.pool.get('account.account').\
        _get_children_and_consol(self.cr, self.uid, account.id)
        currency = account.currency_id and account.currency_id or\
        account.company_id.currency_id
        for child_account in self.pool.get('account.account').\
        browse(self.cr, self.uid, ids_acc, context=self.context):
            sql = """
                SELECT count(id)
                FROM account_move_line AS l
                WHERE %s AND l.account_id = %%s
            """ % (self.query)
            self.cr.execute(sql, (child_account.id,))
            num_entry = self.cr.fetchone()[0] or 0
            sold_account = self._sum_balance_account(child_account)
            self.sold_accounts[child_account.id] = sold_account
            if self.display_account == 'movement':
                if child_account.type != 'view' and num_entry <> 0:
                    res.append(child_account.id)
            elif self.display_account == 'not_zero':
                if child_account.type != 'view' and num_entry <> 0:
                    if not currency_obj.is_zero(self.cr, self.uid, currency,
                                                sold_account):
                        res.append(child_account.id)
            else:
                res.append(child_account.id)

        account_analytic_lines = self.pool.get('account.analytic.line')
        account_account = self.pool.get('account.account')
        accounts = []
        if data['form']['account_type']=='all':
            for account_id in res:
                if account_analytic_lines.search(self.cr, self.uid,
                                     [('general_account_id', '=', account_id)]):
                    accounts.append(account_account.browse(self.cr, self.uid,
                                                           account_id))
            if not accounts:
                return [account]
            return accounts
        
        if data['form']['account_type']=='income':
            for account_id in res:
                acc = self.pool.get('account.account').browse(self.cr, self.uid, account_id, context=self.context)                
                if account_analytic_lines.search(self.cr, self.uid, [('general_account_id', '=', account_id)]) and acc.type=='income':
                    accounts.append(account_account.browse(self.cr, self.uid, account_id))
            if not accounts:
                return [account]
            return accounts
        
        if data['form']['account_type']=='expense':
            for account_id in res:
                acc = self.pool.get('account.account').browse(self.cr, self.uid, account_id, context=self.context)                
                if account_analytic_lines.search(self.cr, self.uid, [('general_account_id', '=', account_id)]) and acc.type=='expense':
                    accounts.append(account_account.browse(self.cr, self.uid, account_id))
            if not accounts:
                return [account]
            return accounts

    def _get_children_analytic_accounts(self, account, data):
        '''
        Function _get_children_analytic_accounts: Returns a dictionary with \
        children analytic accounts of the analytic accounts introduced by \
        parameter".
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param account: account analytic object to obtain its children \
        analytic account
                    type: account object
        @return: Returns a dictionary of analytic accounts.
                type: dictionary
        '''
    
        if account.id == data['form']['chart_account_id']:
            return []
        lines_anaytic_model = self.pool.get('account.analytic.line')
        ids_acc = self.pool.get('account.account').\
            _get_children_and_consol(self.cr, self.uid, account.id)
        lines_analytic_ids = lines_anaytic_model.search(self.cr, self.uid,
                                    [('general_account_id', 'in', ids_acc)])
        account_analytic_obj = []
        for analytic_account in lines_anaytic_model.browse(self.cr, self.uid,
                                                       lines_analytic_ids):
            if analytic_account.account_id not in account_analytic_obj:
                account_analytic_obj.append(analytic_account.account_id)
        if not account_analytic_obj:
            return [account]
        return account_analytic_obj

    def analytic_lines(self, data, analytic_account, account, indicator):
        '''
        Function analytic_lines: Returns a dictionary with analytic lines \
        that belongs to analytic account and account introduced by parameter.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param analytic_account: account analytic object
                    type: account analytic object
        @param account: account object
                    type: : account object
        @return: Returns a dictionary of analytic accounts.
                type: dictionary
        '''
        res = []
        lines_anaytic_model = self.pool.get('account.analytic.line')
        lines_analytic_ids = lines_anaytic_model.search(self.cr, self.uid,
                            [('account_id', '=', analytic_account.id),
                             ('general_account_id', '=', account.id)])
        lines_analytic_objs = self.pool.get('account.analytic.line').\
                            browse(self.cr, self.uid, lines_analytic_ids)
        period_id = data['form']['period_from']
        for line in lines_analytic_objs:
            if line.move_id.period_id.id == period_id and line.indicator_id.id == indicator.id:
                res.append(line)
        return res
    
    def _get_indicators(self, data, analytic_account, account):
        '''
        Function analytic_lines: Returns a dictionary with analytic lines \
        that belongs to analytic account and account introduced by parameter.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param analytic_account: account analytic object
                    type: account analytic object
        @param account: account object
                    type: account object
        @return: Returns a dictionary of analytic accounts.
                    type: dictionary
        '''
        res = []
        lines_anaytic_model = self.pool.get('account.analytic.line')
        lines_analytic_ids = lines_anaytic_model.search(self.cr, self.uid,
                            [('account_id', '=', analytic_account.id),
                             ('general_account_id', '=', account.id)])
        lines_analytic_objs = self.pool.get('account.analytic.line').\
                            browse(self.cr, self.uid, lines_analytic_ids)
        period_id = data['form']['period_from']
        for line in lines_analytic_objs:
            if line.move_id.period_id.id == period_id:
                res.append(line)
                
        
        res_indicator = []
        for r in res:
            if r.indicator_id not in res_indicator:
                res_indicator.append(r.indicator_id)    
            
        return res_indicator
    

    def get_move_analytic_line(self, line):
        '''
        Function get_move_analytic_line: Obtain the reference move code \
        of move line.        
        @param line: account analytic line object
                type: account analytic line object
        @return: Returns the reference move code of move line.
                type: string
        '''
        return line.move_id.ref

    def get_indicator(self, line):
        '''
        Function get_indicator: Obtain the indicator's code  of move line.      
        @param line: account move line object
                type: account move line object
        @return: Returns the indicator's code related with the account move line passed by parameter.
                type: string
        '''
        return line.indicator_id.code

    def _sum_debit_account(self, account):
        '''
        Function _sum_debit_account: Sums the debits of each move line that \
        belongs to account introduced by parameter     
        @param account: account object
                type: account object
        @return: Returns the debit of account.
                type: float
        '''       
        if account.type == 'view':
            return account.debit
        move_state = ['draft', 'posted']
        if self.target_move == 'posted':
            move_state = ['posted', '']
        self.cr.execute('SELECT sum(debit) \
                FROM account_move_line l \
                JOIN account_move am ON (am.id = l.move_id) \
                WHERE (l.account_id = %s) \
                AND (am.state IN %s) \
                AND ' + self.query + ' ',
                (account.id, tuple(move_state)))
        sum_debit = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT sum(debit) \
                    FROM account_move_line l \
                    JOIN account_move am ON (am.id = l.move_id) \
                    WHERE (l.account_id = %s) \
                    AND (am.state IN %s) \
                    AND ' + self.init_query + ' ',
                    (account.id, tuple(move_state)))
            # Add initial balance to the result
            sum_debit += self.cr.fetchone()[0] or 0.0
        return sum_debit

    def _get_credit_move_line(self, analitic_line):
        '''
        Function _get_credit_move_line: Obtains the credit of analytic line \
        introduced by parameter    
        @param analitic_line: analytic line object
                type: account analytic line object
        @return: Returns the credit of analytic line.
                type: float
        '''        
        credit = analitic_line.move_id.credit
        return credit

    def _get_debit_move_line(self, analitic_line):
        '''
        Function _get_debit_move_line: Obtains the debit of analytic line \
        introduced by parameter    
        @param analitic_line: analytic line object
                type: account analytic line object
        @return: Returns the debit of analytic line.
                type: float
        '''     
        debit = analitic_line.move_id.debit
        return debit

    def _sum_credit_account(self, account):
        '''
        Function _sum_credit_account: Sums the credits of each move line that \
        belongs to account introduced by parameter     
        @param account: account object
                type: account object
        @return: Returns the credits of account.
                type: float
        '''
        if account.type == 'view':
            return account.credit
        move_state = ['draft', 'posted']
        if self.target_move == 'posted':
            move_state = ['posted', '']
        self.cr.execute('SELECT sum(credit) \
                FROM account_move_line l \
                JOIN account_move am ON (am.id = l.move_id) \
                WHERE (l.account_id = %s) \
                AND (am.state IN %s) \
                AND ' + self.query + ' ',
                (account.id, tuple(move_state)))
        sum_credit = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT sum(credit) \
                    FROM account_move_line l \
                    JOIN account_move am ON (am.id = l.move_id) \
                    WHERE (l.account_id = %s) \
                    AND (am.state IN %s) \
                    AND ' + self.init_query + ' ',
                    (account.id, tuple(move_state)))
            # Add initial balance to the result
            sum_credit += self.cr.fetchone()[0] or 0.0
        return sum_credit

    def _sum_balance_account(self, account):
        '''
        Function _sum_balance_account: Sums the balance of each move line that \
        belongs to account introduced by parameter     
        @param account: account object
                type: account object
        @return: Returns the balance of account.
                type: float
        '''  
        if account.type == 'view':
            return account.balance
        move_state = ['draft', 'posted']
        if self.target_move == 'posted':
            move_state = ['posted', '']
        self.cr.execute('SELECT (sum(debit) - sum(credit)) as tot_balance \
                FROM account_move_line l \
                JOIN account_move am ON (am.id = l.move_id) \
                WHERE (l.account_id = %s) \
                AND (am.state IN %s) \
                AND ' + self.query + ' ',
                (account.id, tuple(move_state)))
        sum_balance = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT (sum(debit) - sum(credit)) as tot_balance \
                    FROM account_move_line l \
                    JOIN account_move am ON (am.id = l.move_id) \
                    WHERE (l.account_id = %s) \
                    AND (am.state IN %s) \
                    AND ' + self.init_query + ' ',
                    (account.id, tuple(move_state)))
            # Add initial balance to the result
            sum_balance += self.cr.fetchone()[0] or 0.0
        return sum_balance

    def _get_account(self, data):
        '''
        Function _get_account: Returns the chart account name.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a chart account name.
                type: string
        '''  
        if data['model'] == 'account.account':
            return self.pool.get('account.account').browse(self.cr, self.uid,
                                           data['form']['id']).company_id.name
        return super(df_account_cost_analysis_report, self)._get_account(data)

    def _get_sortby(self, data):
        '''
        Function _get_sortby: Obtains the parameter to sort.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns the parameter to sort: Date or Journal & Partner.
                type: string
        '''        
        if self.sortby == 'sort_date':
            return 'Date'
        elif self.sortby == 'sort_journal_partner':
            return 'Journal & Partner'
        return 'Date'

    def _get_account_currency(self, account):
        '''
        Function _get_account_currency: Obtains the currency of account passed by parameter.
        @param account: account object
                    type: account object
                    default value: False           
        @return: Returns the currency name of account.
                type: string
        '''     
        currency_obj = account.currency_id
        currency = currency_obj.name
        if not account.currency_id:
            currency = account.company_id.currency_id.name
        return currency

    def _get_original_currency(self, line):
        '''
        Function _get_original_currency: Obtains the original currency of account move line passed by parameter.
        @param line: account move line object
                    type: account move line object
                    default value: False           
        @return: Returns the currency name of account move line.
                type: string
        ''' 
        currency_obj = line.original_currency
        currency = currency_obj.name
        if not line.original_currency:
            currency = line.company_id.currency_id.name
        return currency

    def _display_currency(self, data):
        '''
        Function _display_currency: Obtains the value of field amount_currency from wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns True or False.
                type: boolean
        '''      
        if data['model'] == 'account.journal.period':
            return True
        return data['form']['amount_currency']

    def _get_company_reeup(self, data):
        '''
        Function _get_company_reeup: Returns the REEUP code of the company.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a REEUP code.
                type: string
        ''' 
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                                                        company_id.reup_code
        return ''

    def _get_company_nae(self, data):
        '''
        Function _get_company_nae: Returns the NAE code of the company.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a NAE code.
                type: string
        ''' 
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                                    False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.nae
        return ''

report_sxw.report_sxw('report.df_account_cost_analysis_report',
        'account.account',
        'addons/df_account/report/df_account_cost_analysis_report.rml',
        parser=df_account_cost_analysis_report, header="internal landscape")
