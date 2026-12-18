'''
    This file contains the code to print the "Trial Balance" Report
'''

import time
from report import report_sxw
from tools.translate import _
import pooler
from datetime import datetime


class df_account_balance_report(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary 
    data to show in the report document.            
    '''

    def __init__(self, cr, uid, name, context=None):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown 
        in PDF document.
        '''
        super(df_account_balance_report, self).__init__(cr, uid, name,
                                                        context=context)
        self.sum_debit = 0.00
        self.sum_credit = 0.00
        self.date_lst = []
        self.date_lst_string = ''
        self.result_acc = []
        self.localcontext.update({
            'time': time,
            'lines': self.lines,
            'sum_debit': self._sum_debit,
            'sum_credit': self._sum_credit,
            'get_fiscalyear': self._get_fiscalyear,
            'get_filter': self._get_filter,
            'get_start_period': self.get_start_period,
            'get_end_period': self.get_end_period,
            'get_account': self._get_account,
            'get_journal': self._get_journal,
            'get_start_date': self._get_start_date,
            'get_end_date': self._get_end_date,
            'get_target_move': self._get_target_move,
            'get_chart_account_name': self._get_chart_account_name,
            'get_chart_account_code': self._get_chart_account_code,
            'get_company_name': self._get_company_name,
            'get_company_code': self._get_company_code,
            'get_display_account': self._display_account,
            'get_currency': self._get_currency,
            'get_company_nae': self._get_company_nae,
            'get_company_reeup': self._get_company_reeup,
            'get_lines': self._get_lines,
            'get_elements_periods':self._get_elements_periods,
        })
        self.context = context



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
                type: image
        '''  
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                                    False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                                                            company_id.logo
        return ''

    def _get_company_code(self, data):
        '''
        Function _get_company_code: Returns the company code.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a company code.
                type: string
        '''  
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                                                                company_id.code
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
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                                                                        name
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
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                                                                        code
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
        if data.get('form', False) and data['form'].\
                                                get('fiscalyear_id', False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').\
                browse(self.cr, self.uid, data['form']['fiscalyear_id']).name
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
        if data.get('form', False) and data['form'].get('filter', False):
            if data['form']['filter'] == 'filter_date':
                return _('Date')
            elif data['form']['filter'] == 'filter_period':
                return _('Periods')
        return _('No Filter')

    def _display_account(self, data):
        '''
        Function _display_account: eturns the kind of account to show
                in the pdf report, that it was selected across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns Display Account.
                type: string
        '''
        if data.get('form', False) and data['form'].get('display_account',
                                                                        False):
            if data['form']['display_account'] == 'all':
                return _('All')
            elif data['form']['display_account'] == 'movement':
                return _('With movements')
            elif data['form']['display_account'] == 'not_zero':
                return _('With balance is not equal to 0')
        return _('No Filter')

    def _sum_credit(self, period_id=False, journal_id=False):
        '''
        Function _sum_credit: Sums the credits of each account move line
                    associated to Journal introduced by parameter in the
                    field "journal_id".
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param period_id: Period id to filter.
                    type: integer
        @param journal_id: Journal id to filter.
                    type: integer
        @return: Returns sum of credits.
                type: float
        '''
        if journal_id and isinstance(journal_id, int):
            journal_id = [journal_id]
        if period_id and isinstance(period_id, int):
            period_id = [period_id]
        if not journal_id:
            journal_id = self.journal_ids
        if not period_id:
            period_id = self.period_ids
        if not (period_id and journal_id):
            return 0.0
        self.cr.execute('SELECT SUM(credit) FROM account_move_line l '
                        'WHERE period_id IN %s AND journal_id IN %s ' + self.\
                        query_get_clause + '', (tuple(period_id),
                      tuple(journal_id)))
        return self.cr.fetchone()[0] or 0.0

    def _sum_debit(self, period_id=False, journal_id=False):
        '''
        Function _sum_debit: Sums the debits of each account move line
                    associated to Journal introduced by parameter in the
                    field "journal_id".
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param period_id: Period id to filter.
                    type: integer
        @param journal_id: Journal id to filter.
                    type: integer
        @return: Returns sum of debits.
                type: float
        '''
        if journal_id and isinstance(journal_id, int):
            journal_id = [journal_id]
        if period_id and isinstance(period_id, int):
            period_id = [period_id]
        if not journal_id:
            journal_id = self.journal_ids
        if not period_id:
            period_id = self.period_ids
        if not (period_id and journal_id):
            return 0.0
        self.cr.execute('SELECT SUM(debit) FROM account_move_line l '
                        'WHERE period_id IN %s AND journal_id IN %s ' + self.\
                        query_get_clause + ' ',
                        (tuple(period_id), tuple(journal_id)))
        return self.cr.fetchone()[0] or 0.0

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
        if (data['model'] == 'ir.ui.menu'):
            new_ids = 'chart_account_id' in data['form'] and\
                            [data['form']['chart_account_id']] or []
            objects = self.pool.get('account.account').browse(self.cr,
                                                          self.uid, new_ids)
        return super(df_account_balance_report, self).set_context(objects,
                                      data, new_ids, report_type=report_type)

    def _get_account(self, data):
        '''
        Function _get_account: Returns the chart account selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns Chart Account name.
                type: string
        '''
        if data['model'] == 'account.account':
            return self.pool.get('account.account').browse(self.cr, self.uid,
                                           data['form']['id']).company_id.name
        return super(df_account_balance_report, self)._get_account(data)
       
    def _get_elements_periods(self, data, account):
        '''
        Function _get_elements_periods: Function to return a dictionary with account data.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param account: a dictionary with information of an account.
                    type: dictionary
                    default value: False  
        @return: Dictionary with information of account passed by parameter in the selected periods.
                type: dictionary with the follows keys: code, name, level, credit, debit, balance, type and view.
        '''
        obj_account = self.pool.get('account.account')
        account_id=account['id']        
        a = 1        
        ctx = self.context.copy()
        ctx['fiscalyear'] = data['form']['fiscalyear_id']
        if data['form']['filter'] == 'filter_period':
            ctx['period_from'] = data['form']['period_from']
            ctx['period_to'] = data['form']['period_to']
        elif data['form']['filter'] == 'filter_date':
            ctx['date_from'] = data['form']['date_from']
            ctx['date_to'] = data['form']['date_to']
        else:            
            period_model = self.pool.get('account.period')
            period_id = period_model.search(self.cr, self.uid, [('date_start', '<=', datetime.now().strftime('%Y-%m-%d')), ('date_stop', '>=', datetime.now().strftime('%Y-%m-%d'))])            
            ctx['date_from'] = period_model.browse(self.cr, self.uid, period_id)[0].date_start
            ctx['date_to'] = period_model.browse(self.cr, self.uid, period_id)[0].date_stop
        ctx['state'] = data['form']['target_move']
        
        acc = obj_account.read(self.cr, self.uid, account_id, ['type', 'code', 'name', 'debit', 'credit', 'balance', 'level'], ctx)
        
        return acc
    
    def _get_lines(self, form, ids=[], done=None):
        '''
        Function lines: Returns a dictionary with the data of each move line
        that belongs to accounts indicated by field ids
        @param self: the self object of class Python,
        @param form: the form arguments from Wizard like chart_account_id,
        filter and others
        @param done:
        @return: Returns a dictionary with move lines.
        '''
        def _process_child(accounts, disp_acc, parent):
                account_rec = [acct for acct in accounts if acct['id'] == parent][0]
                currency_obj = self.pool.get('res.currency')
                acc_id = self.pool.get('account.account').browse(self.cr, self.uid, account_rec['id'])
                currency = acc_id.currency_id and acc_id.currency_id or acc_id.company_id.currency_id
                res = {
                    'id': account_rec['id'],
                    'type': account_rec['type'],
                    'code': account_rec['code'],
                    'name': account_rec['name'],
                    'level': account_rec['level'],
                    'debit': account_rec['debit'],
                    'credit': account_rec['credit'],
                    'balance': account_rec['balance'],
                    'parent_id': account_rec['parent_id'],
                    'bal_type': '',
                }
                self.sum_debit += account_rec['debit']
                self.sum_credit += account_rec['credit']
                if disp_acc == 'movement':
                    if not currency_obj.is_zero(self.cr, self.uid, currency,res['credit']) or not currency_obj.is_zero(self.cr, self.uid, currency, res['debit']) or not currency_obj.is_zero(self.cr, self.uid, currency, res['balance']):
                        self.result_acc.append(res)
                elif disp_acc == 'not_zero':
                    if not currency_obj.is_zero(self.cr, self.uid, currency, res['balance']):
                        self.result_acc.append(res)
                else:
                    self.result_acc.append(res)
                if account_rec['child_id']:
                    for child in account_rec['child_id']:
                        _process_child(accounts, disp_acc, child)

        obj_account = self.pool.get('account.account')
        if not ids:
            ids = self.ids
        if not ids:
            return []
        if not done:
            done = {}

        ctx = self.context.copy()

        ctx['fiscalyear'] = form['fiscalyear_id']
        if form['filter'] == 'filter_period':
            fiscal_year_id = form['fiscalyear_id']
            fiscal_year_obj =  self.pool.get('account.fiscalyear').browse(self.cr, self.uid, fiscal_year_id)
            period_id = self.pool.get('account.period').browse(self.cr, self.uid, form['period_to'])                       
            ctx['date_from'] = fiscal_year_obj.date_start 
            ctx['date_to'] = period_id.date_stop
        elif form['filter'] == 'filter_date':
            fiscal_year_id = form['fiscalyear_id']
            fiscal_year_obj =  self.pool.get('account.fiscalyear').browse(self.cr, self.uid, fiscal_year_id)
            ctx['date_from'] = fiscal_year_obj.date_start
            ctx['date_to'] = form['date_to']
        ctx['state'] = form['target_move']
        parents = ids
        child_ids = obj_account._get_children_and_consol(self.cr, self.uid, ids, ctx)
        if child_ids:
            ids = child_ids
        accounts = obj_account.read(self.cr, self.uid, ids, ['type', 'code', 'name', 'debit', 'credit', 'balance', 'parent_id', 'level', 'child_id'], ctx)

        for parent in parents:
                if parent in done:
                    continue
                done[parent] = 1
                _process_child(accounts, form['display_account'], parent)
        return self.result_acc
    
    


    def lines(self, form, ids=[], done=None):
        '''
        Function lines: Returns a dictionary with the data of each move line
        that belongs to accounts indicated by field ids
        @param self: the self object of class Python,
        @param form: the form arguments from Wizard like chart_account_id,
        filter and others
        @param done:
        @return: Returns a dictionary with move lines.
        '''
        def _process_child(accounts, disp_acc, parent):
                account_rec = [acct for acct in accounts if acct['id'] == parent][0]
                currency_obj = self.pool.get('res.currency')
                acc_id = self.pool.get('account.account').browse(self.cr, self.uid, account_rec['id'])
                currency = acc_id.currency_id and acc_id.currency_id or acc_id.company_id.currency_id
                res = {
                    'id': account_rec['id'],
                    'type': account_rec['type'],
                    'code': account_rec['code'],
                    'name': account_rec['name'],
                    'level': account_rec['level'],
                    'debit': account_rec['debit'],
                    'credit': account_rec['credit'],
                    'balance': account_rec['balance'],
                    'parent_id': account_rec['parent_id'],
                    'bal_type': '',
                }
                self.sum_debit += account_rec['debit']
                self.sum_credit += account_rec['credit']
                if disp_acc == 'movement':
                    if not currency_obj.is_zero(self.cr, self.uid, currency,res['credit']) or not currency_obj.is_zero(self.cr, self.uid, currency, res['debit']) or not currency_obj.is_zero(self.cr, self.uid, currency, res['balance']):
                        self.result_acc.append(res)
                elif disp_acc == 'not_zero':
                    if not currency_obj.is_zero(self.cr, self.uid, currency, res['balance']):
                        self.result_acc.append(res)
                else:
                    self.result_acc.append(res)
                if account_rec['child_id']:
                    for child in account_rec['child_id']:
                        _process_child(accounts, disp_acc, child)

        obj_account = self.pool.get('account.account')
        if not ids:
            ids = self.ids
        if not ids:
            return []
        if not done:
            done = {}

        ctx = self.context.copy()

        ctx['fiscalyear'] = form['fiscalyear_id']
        if form['filter'] == 'filter_period':
            ctx['period_from'] = form['period_from']
            ctx['period_to'] = form['period_to']
        elif form['filter'] == 'filter_date':
            ctx['date_from'] = form['date_from']
            ctx['date_to'] = form['date_to']
        ctx['state'] = form['target_move']
        parents = ids
        child_ids = obj_account._get_children_and_consol(self.cr, self.uid, ids, ctx)
        if child_ids:
            ids = child_ids
        accounts = obj_account.read(self.cr, self.uid, ids, ['type', 'code', 'name', 'debit', 'credit', 'balance', 'parent_id', 'level', 'child_id'], ctx)

        for parent in parents:
                if parent in done:
                    continue
                done[parent] = 1
                _process_child(accounts, form['display_account'], parent)
        return self.result_acc

    def _get_currency(self, line):
        '''
        Function _get_currency: Returns the currency name of the company.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a currency name.
                type: string
        '''     
    
        account_obj = self.pool.get('account.account').\
                        browse(self.cr, self.uid, line['id'])
        currency = account_obj.currency_id.name
        if not currency:
            currency = account_obj.company_id.currency_id.name
        return currency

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

report_sxw.report_sxw('report.df_account_balance_report', 'account.account',
                  'addons/df_account/report/df_account_balance_report.rml',
                  parser=df_account_balance_report, header="internal")
