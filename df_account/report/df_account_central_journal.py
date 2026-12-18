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
    This file contains the code to print the "Central Journal" Report
'''
import time
from report import report_sxw
import pooler
from tools.translate import _
#
# Use period and Journal for selection or resources
#
class df_account_central_journal(report_sxw.rml_parse):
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
        if context is None:
            context = {}
        super(df_account_central_journal, self).__init__(cr, uid, name, context=context)
        self.period_ids = []
        self.journal_ids = []
        self.localcontext.update({
            'time': time,
            'lines': self.lines,
            'sum_debit': self._sum_debit,
            'sum_credit': self._sum_credit,
            'get_filter': self._get_filter,
            'get_fiscalyear': self._get_fiscalyear,
            'get_account': self._get_account,
            'get_start_period': self.get_start_period,
            'get_end_period': self.get_end_period,
            'get_sortby': self._get_sortby,
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'display_currency':self._display_currency,
            'get_target_move': self._get_target_move,
            'get_company_name': self._get_company_name,
            'get_company_nae': self._get_company_nae,
            'get_company_reeup': self._get_company_reeup,
        })
        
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
        Function _get_start_date: Returns the Start Date if it was selected from the filter across the wizard.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns Start Date.
                type: string
        '''     
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''
        

    def _get_sortby(self, data):
        raise (_('Error'), _('Not implemented'))

        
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
            return pooler.get_pool(self.cr.dbname).get('account.period').browse(self.cr,self.uid,data['form']['period_from']).name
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
            return pooler.get_pool(self.cr.dbname).get('account.period').browse(self.cr, self.uid, data['form']['period_to']).name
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

        
    def _sum_debit(self, data, period_id=False, journal_id=False):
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
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']
        
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT SUM(debit) FROM account_move_line l, account_move am '
                            'WHERE l.move_id=am.id AND am.state IN %s AND l.period_id IN %s AND l.journal_id IN %s ' + self.query_get_clause + ' ',
                            (tuple(move_state), tuple(period_id), tuple(journal_id)))
        if data['form']['display_account']=='specific_accounts':
            self.cr.execute('SELECT SUM(debit) FROM account_move_line l, account_move am '
                            'WHERE l.account_id IN %s AND l.move_id=am.id AND am.state IN %s AND l.period_id IN %s AND l.journal_id IN %s ' + self.query_get_clause + ' ',
                            (tuple(data['form']['account_ids']),tuple(move_state), tuple(period_id), tuple(journal_id)))
        return self.cr.fetchone()[0] or 0.0

    def _sum_credit(self, data, period_id=False, journal_id=False):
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
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']

        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT SUM(credit) FROM account_move_line l, account_move am '
                            'WHERE l.move_id=am.id AND am.state IN %s AND l.period_id IN %s AND l.journal_id IN %s ' + self.query_get_clause + ' ',
                            (tuple(move_state), tuple(period_id), tuple(journal_id)))
        if data['form']['display_account']=='specific_accounts':
            self.cr.execute('SELECT SUM(credit) FROM account_move_line l, account_move am '
                            'WHERE l.account_id IN %s AND l.move_id=am.id AND am.state IN %s AND l.period_id IN %s AND l.journal_id IN %s ' + self.query_get_clause + ' ',
                            (tuple(data['form']['account_ids']),tuple(move_state), tuple(period_id), tuple(journal_id)))
        return self.cr.fetchone()[0] or 0.0


    def set_context(self, objects, data, ids, report_type=None):
        '''
        Function set_context: Updates the local variables to be used from RML file and others functions of own file.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False    
        @param objects: list of account journal objects
                    type: list
                    default value: False
        @param ids: list of account journal ids 
                    type: list
                    default value: False
        @param report_type: type of report to be printed
                    type: string
                    default value: None 
        @return: No return
        '''
        obj_move = self.pool.get('account.move.line')
        new_ids = ids
        self.query_get_clause = ''
        self.target_move = data['form'].get('target_move', 'all')
        if (data['model'] == 'ir.ui.menu'):
            new_ids = 'active_ids' in data['form'] and data['form']['active_ids'] or []
            self.query_get_clause = 'AND '
            self.query_get_clause += obj_move._query_get(self.cr, self.uid, obj='l', context=data['form'].get('used_context', {}))
            objects = self.pool.get('account.journal.period').browse(self.cr, self.uid, new_ids)
        if new_ids:
            self.cr.execute('SELECT period_id, journal_id FROM account_journal_period WHERE id IN %s', (tuple(new_ids),))
            res = self.cr.fetchall()
            self.period_ids, self.journal_ids = zip(*res)
        return super(df_account_central_journal, self).set_context(objects, data, ids, report_type=report_type)

    def lines(self, data, period_id, journal_id):
        '''
        Function lines: Returns a dictionary with the data of each move line
        that belongs to accounts indicated by field ids
        @param period_id: Period id to filter.
                    type: integer
        @param journal_id: Journal id to filter.
                    type: integer
        @return: Returns a dictionary with move lines.
        '''
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']
        
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT a.currency_id, a.code, a.name, c.symbol AS currency_code, l.currency_id, l.amount_currency, SUM(debit) AS debit, SUM(credit) AS credit  \
                            from account_move_line l  \
                            LEFT JOIN account_move am ON (l.move_id=am.id) \
                            LEFT JOIN account_account a ON (l.account_id=a.id) \
                            LEFT JOIN res_currency c on (l.currency_id=c.id) WHERE am.state IN %s AND l.period_id=%s AND l.journal_id=%s '+self.query_get_clause+' GROUP BY a.id, a.code, a.name,l.amount_currency,c.symbol, a.currency_id,l.currency_id', (tuple(move_state), period_id, journal_id))
        if data['form']['display_account']=='specific_accounts':
            self.cr.execute('SELECT a.currency_id, a.code, a.name, c.symbol AS currency_code, l.currency_id, l.amount_currency, SUM(debit) AS debit, SUM(credit) AS credit  \
                            from account_move_line l  \
                            LEFT JOIN account_move am ON (l.move_id=am.id) \
                            LEFT JOIN account_account a ON (l.account_id=a.id) \
                            LEFT JOIN res_currency c on (l.currency_id=c.id) WHERE a.id IN %s AND am.state IN %s AND l.period_id=%s AND l.journal_id=%s '+self.query_get_clause+' GROUP BY a.id, a.code, a.name,l.amount_currency,c.symbol, a.currency_id,l.currency_id', (tuple(data['form']['account_ids']),tuple(move_state), period_id, journal_id))
        
        return self.cr.dictfetchall()

#     def _set_get_account_currency_code(self, account_id):
#         self.cr.execute("SELECT c.symbol as code "\
#                 "FROM res_currency c,account_account as ac "\
#                 "WHERE ac.id = %s AND ac.currency_id = c.id"%(account_id))
#         result = self.cr.fetchone()
#         if result:
#             self.account_currency = result[0]
#         else:
#             self.account_currency = False
    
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
        if data.get('form', False) and data['form'].get('chart_account_id', False):
            return pooler.get_pool(self.cr.dbname).get('account.account').browse(self.cr, self.uid, data['form']['chart_account_id']).name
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
        if data.get('form', False) and data['form'].get('fiscalyear_id', False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').browse(self.cr, self.uid, data['form']['fiscalyear_id']).name
        return ''

    def _display_currency(self, data):
        '''
        Function _display_currency: Returns if the report will be printed with the currency data.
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

report_sxw.report_sxw('report.df_account_central_journal', 'account.journal.period', 'addons/df_account/report/df_account_central_journal.rml', parser=df_account_central_journal, header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: