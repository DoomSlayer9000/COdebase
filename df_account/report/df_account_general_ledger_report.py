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
    This file contains the code to print the "General Ledger" Report
'''
import time
from tools.translate import _
from report import report_sxw
import pooler


class df_account_general_ledger_report(report_sxw.rml_parse):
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
        return super(df_account_general_ledger_report, self).\
                set_context(objects, data, new_ids, report_type=report_type)

    def __init__(self, cr, uid, name, context=None):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown 
        in PDF document.
        '''
        if context is None:
            context = {}
        super(df_account_general_ledger_report, self).__init__(cr, uid, name,
                                                               context=context)
        self.query = ""
        self.tot_currency = 0.0
        self.style_parameter = 0
        self.period_sql = ""
        self.sold_accounts = {}
        self.sortby = 'sort_date'
        self.localcontext.update({
            'time': time,
            'lines': self.lines,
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
            'get_style_parameter': self._get_style_parameter,
            'display_currency': self._display_currency,
            'get_account_currency': self._get_account_currency,
            'get_original_currency': self._get_original_currency,
            'get_company_nae': self._get_company_nae,
            'get_company_reeup': self._get_company_reeup,
        })
        self.context = context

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
            return 0
        else:
            self.style_parameter = 0
            return 1

    def _get_style_parameter(self, data):
        '''
        Function _set_style_parameter: Function to be used from rml file for
        the document style
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id
        @return: Returns 0 or 1.
        '''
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
#            aux = data['form']['levels_count']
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
        sum_currency = self.cr.fetchone()[0] or 0.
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
                   browse(self.cr, self.uid,
                   data['form']['chart_account_id']).name
        return 'Independents Accounts'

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
        return super(df_account_general_ledger_report, self)._get_filter(data)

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

    def get_children_accounts(self, account):
        '''
        Function get_children_accounts: Returns a dictionary with children
        accounts of the account introduced by parameter".
        @param data: the form arguments from Wizard like chart_account_id,
        filter and others.
                type: dictionary
        @param account: account object to obtain its children account.
                type: account object
        @return: Returns a dictionary of accounts.
                type: dictionary
        '''
        res = []
        currency_obj = self.pool.get('res.currency')
        
        display_account= self.datas['form']['display_account']
        
        if display_account== 'specific_accounts':
            ids=self.datas['form']['account_ids']
            ids_acc = self.pool.get('account.account')._get_children_and_consol(self.cr, self.uid, ids)
        else:
            ids_acc = self.pool.get('account.account')._get_children_and_consol(self.cr, self.uid, account.id)
        
        currency = account.currency_id and account.currency_id or account.company_id.currency_id
        for child_account in self.pool.get('account.account').browse(self.cr, self.uid, ids_acc, context=self.context): #aquiiiiiiiiiiiiiiiiiiiii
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
                if self.has_childrens_with_moves(child_account):  #  -----------aqui  pregunto si esta cuenta tienes movimientos o es padre de cuentas con movimientos.
                    res.append(child_account)
            elif self.display_account == 'not_zero':
                if self.has_childrens_with_moves(child_account):
                    if not currency_obj.is_zero(self.cr, self.uid, currency,
                                                sold_account):
                        res.append(child_account)
            else:
                res.append(child_account)
        if not res:
            return [account]
        return res

    def has_childrens_with_moves(self, account):
        '''
        Function has_childrens_with_moves: Function to know if the account
        passed by parameter has children accounts with moves.
        @param account: account object to know if has children with moves.
                type: account object
        @return: Returns True if has children with moves, else return False.
                type: boolean
        '''
        move_lines_ids = self.pool.get('account.move.line').search(self.cr,
                                   self.uid, [('account_id', '=', account.id)])
        if move_lines_ids:
            return True
        children_accounts = self.get_children_accounts_for_moves(account)
        for child in children_accounts:
            ml_ids = self.pool.get('account.move.line').search(self.cr,
                                   self.uid, [('account_id', '=', child.id)])
            if ml_ids:
                return True
        return False

    def get_children_accounts_for_moves(self, account):
        '''
        Function get_children_accounts_for_moves: Function that return the
        children accounts that has moves of account passed by parameter.
        @param account: account object.
                type: account object
        @return: Returns a dictionary with the children accounts
                type: dictionary
        that has moves.
        '''
        res = []
        if account.type != 'view':
            return res
        children_ids = ids_acc = self.pool.get('account.account').\
                    _get_children_and_consol(self.cr, self.uid, account.id)
        children_objs = self.pool.get('account.account').browse(self.cr,
                                self.uid,children_ids,context=self.context)
        for child in children_objs:
            res.append(child)
        return res

    def lines(self, account):
        '''
        Function lines: Return all the account_move_line of account
        with their account code counterparts.
        @param self: the self object of class Python.
        @param account: account object.
        @return: Returns a dictionary of account_move_line.
        '''
        move_state = ['draft', 'posted']
        if self.target_move == 'posted':
            move_state = ['posted', '']
        # First compute all counterpart strings for every move_id where this account appear.
        # Currently, the counterpart info is used only in landscape mode
        sql = """
            SELECT m1.move_id,
                array_to_string(ARRAY(SELECT DISTINCT a.code
                          FROM account_move_line m2
                          LEFT JOIN account_account a ON (m2.account_id=a.id)
                          WHERE m2.move_id = m1.move_id
                          AND m2.account_id<>%%s), ', ') AS counterpart
                FROM (SELECT move_id
                        FROM account_move_line l
                        LEFT JOIN account_move am ON (am.id = l.move_id)
                        WHERE am.state IN %s and %s AND l.account_id = %%s
                        GROUP BY move_id) m1
        """ % (tuple(move_state), self.query)
        self.cr.execute(sql, (account.id, account.id))
        counterpart_res = self.cr.dictfetchall()
        counterpart_accounts = {}
        for i in counterpart_res:
            counterpart_accounts[i['move_id']] = i['counterpart']
        del counterpart_res

        # Then select all account_move_line of this account
        if self.sortby == 'sort_journal_partner':
            sql_sort='j.code, p.name, l.move_id'
        else:
            sql_sort='l.date, l.move_id'
        sql = """
            SELECT l.id AS lid, l.date AS ldate, j.code AS lcode,
            l.currency_id,l.original_currency,l.amount_currency,l.ref AS lref,
            l.name AS lname, COALESCE(l.debit,0) AS debit,
            COALESCE(l.credit,0) AS credit, l.period_id AS lperiod_id,
            l.partner_id AS lpartner_id,
            m.name AS move_name, m.id AS mmove_id,per.code as period_code,
            c.symbol AS currency_code,
            i.id AS invoice_id, i.type AS invoice_type, i.number AS
            invoice_number,
            p.name AS partner_name
            FROM account_move_line l
            JOIN account_move m on (l.move_id=m.id)
            LEFT JOIN res_currency c on (l.currency_id=c.id)
            LEFT JOIN res_partner p on (l.partner_id=p.id)
            LEFT JOIN account_invoice i on (m.id =i.move_id)
            LEFT JOIN account_period per on (per.id=l.period_id)
            JOIN account_journal j on (l.journal_id=j.id)
            WHERE %s AND m.state IN %s AND l.account_id = %%s ORDER by %s
        """ % (self.query, tuple(move_state), sql_sort)
        self.cr.execute(sql, (account.id,))
        res_lines = self.cr.dictfetchall()
        res_init = []
        if res_lines and self.init_balance:
            #FIXME: replace the label of lname with a string translatable
            sql = """
                SELECT 0 AS lid, '' AS ldate, '' AS lcode,
                COALESCE(SUM(l.amount_currency),0.0) AS amount_currency, '' AS
                lref, 'Initial Balance' AS lname, COALESCE(SUM(l.debit),0.0)
                AS debit, COALESCE(SUM(l.credit),0.0) AS credit, '' AS
                lperiod_id, '' AS lpartner_id,
                '' AS move_name, '' AS mmove_id, '' AS period_code,
                '' AS currency_code,
                NULL AS currency_id,
                '' AS invoice_id, '' AS invoice_type, '' AS invoice_number,
                '' AS partner_name
                FROM account_move_line l
                LEFT JOIN account_move m on (l.move_id=m.id)
                LEFT JOIN res_currency c on (l.currency_id=c.id)
                LEFT JOIN res_partner p on (l.partner_id=p.id)
                LEFT JOIN account_invoice i on (m.id =i.move_id)
                JOIN account_journal j on (l.journal_id=j.id)
                WHERE %s AND m.state IN %s AND l.account_id = %%s
            """ % (self.init_query, tuple(move_state))
            self.cr.execute(sql, (account.id,))
            res_init = self.cr.dictfetchall()
        res = res_init + res_lines
        account_sum = 0.0
        for l in res:
            l['move'] = l['move_name'] != '/' and l['move_name'] or\
            ('*' + str(l['mmove_id']))
            l['partner'] = l['partner_name'] or ''
            account_sum += l['debit'] - l['credit']
            l['progress'] = account_sum
            l['line_corresp'] = l['mmove_id'] == '' and ' ' or\
            counterpart_accounts[l['mmove_id']].replace(', ', ',')
            # Modification of amount Currency
            if l['credit'] > 0:
                if l['amount_currency'] != None:
                    l['amount_currency'] = abs(l['amount_currency']) * -1
            if l['amount_currency'] != None:
                self.tot_currency = self.tot_currency + l['amount_currency']
        return res

    def _sum_debit_account(self, account):
        '''
        Function _sum_debit_account: Sums the debits of each move line that
        belongs to account introduced by parameter.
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

    def _sum_credit_account(self, account):
        '''
        Function _sum_credit_account: Sums the credits of each move line that
        belongs to account introduced by parameter.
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
                AND ' + self.query + ' '
                , (account.id, tuple(move_state)))
        sum_credit = self.cr.fetchone()[0] or 0.0
        if self.init_balance:
            self.cr.execute('SELECT sum(credit) \
                    FROM account_move_line l \
                    JOIN account_move am ON (am.id = l.move_id) \
                    WHERE (l.account_id = %s) \
                    AND (am.state IN %s) \
                    AND ' + self.init_query + ' '
                    , (account.id, tuple(move_state)))
            # Add initial balance to the result
            sum_credit += self.cr.fetchone()[0] or 0.0
        return sum_credit

    def _sum_balance_account(self, account):
        '''
        Function _sum_balance_account: Sums the balance of each move line that
        belongs to account introduced by parameter.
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
        return super(df_account_general_ledger_report, self)._get_account(data)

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
        currency_obj = self.pool.get('res.currency').browse(self.cr, self.uid,
                                                    line['original_currency'])
        if not currency_obj:
            return self.pool.get('res.company').browse(self.cr, self.uid,
                                       line.line.company_id).currency_id.name
        else:
            return currency_obj.name

report_sxw.report_sxw('report.df_account_general_ledger_report',
          'account.account',
          'addons/df_account/report/df_account_general_ledger_report.rml',
          parser=df_account_general_ledger_report, header="internal landscape")
