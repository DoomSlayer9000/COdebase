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
    This file contains the code to print the "General Journal" Report
'''
import time
from report import report_sxw
import pooler
from tools.translate import _

class df_account_general_journal(report_sxw.rml_parse):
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
        super(df_account_general_journal, self).__init__(cr, uid, name, context=context)
        self.period_ids = []
        self.journal_ids = []
        self.localcontext.update( {
            'time': time,
            'lines': self.lines,
            'periods': self.periods,
            'sum_debit_period': self._sum_debit_period,
            'sum_credit_period': self._sum_credit_period,
            'sum_debit': self._sum_debit,
            'sum_credit': self._sum_credit,
            'get_fiscalyear': self._get_fiscalyear,
            'get_account': self._get_account,
            'get_start_period': self.get_start_period,
            'get_end_period': self.get_end_period,
            'get_sortby': self._get_sortby,
            'get_filter': self._get_filter,
            'get_journal': self._get_journal,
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
            self.cr.execute('select code from account_journal where id IN %s',(tuple(data['form']['journal_ids']),))
            codes = [x for x, in self.cr.fetchall()]
        return codes
        
        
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
        
    def _sum_debit(self,data, period_id=False, journal_id=False):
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
        result = 0.0
        
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT SUM(debit) FROM account_move_line l '
                            'WHERE period_id IN %s AND journal_id IN %s ' + self.query_get_clause + ' ',
                            (tuple(period_id), tuple(journal_id)))
            result = self.cr.fetchone()[0] or 0.0
        if data['form']['display_account']=='specific_accounts':
            self.cr.execute('SELECT SUM(debit) FROM account_move_line l '
                            'WHERE period_id IN %s AND journal_id IN %s AND l.account_id IN %s' + self.query_get_clause + ' ',
                            (tuple(period_id), tuple(journal_id),tuple(data['form']['account_ids'])))
            result = self.cr.fetchone()[0] or 0.0
        return result

    def _sum_credit(self,data, period_id=False, journal_id=False):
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
        result = 0.0
        
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT SUM(credit) FROM account_move_line l '
                            'WHERE period_id IN %s AND journal_id IN %s ' + self.query_get_clause + ' ',
                            (tuple(period_id), tuple(journal_id)))
            result = self.cr.fetchone()[0] or 0.0
        if data['form']['display_account']=='specific_accounts':
            self.cr.execute('SELECT SUM(credit) FROM account_move_line l '
                            'WHERE period_id IN %s AND journal_id IN %s AND l.account_id IN %s' + self.query_get_clause + ' ',
                            (tuple(period_id), tuple(journal_id),tuple(data['form']['account_ids'])))
            result = self.cr.fetchone()[0] or 0.0
        return result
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
        return super(df_account_general_journal, self).set_context(objects, data, ids, report_type=report_type)

    # returns a list of period objs
    def periods(self, journal_period_objs):
        dic = {}
        def filter_unique(o):
            key = o.period_id.id
            res = key in dic
            if not res:
                dic[key] = True
            return not res
        filtered_objs = filter(filter_unique, journal_period_objs)
        return map(lambda x: x.period_id, filtered_objs)

    def lines(self, data, period_id):
        '''
        Function _get_lines: Returns a list with the information lines to show in PDF document.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False
        @param period_id: period id.
                    type: integer
                    default value: False     
        @return: Returns a list of journals with its information.
                type: list
        '''
        dict = []
        if not self.journal_ids:
            return dict
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']        
        
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT j.code, j.name, l.amount_currency,c.symbol AS currency_code,l.currency_id, '
                            'SUM(l.debit) AS debit, SUM(l.credit) AS credit '
                            'FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'LEFT JOIN account_journal j ON (l.journal_id=j.id) '
                            'LEFT JOIN res_currency c on (l.currency_id=c.id)'
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s ' + self.query_get_clause + ' '
                            'GROUP BY j.id, j.code, j.name, l.amount_currency, c.symbol, l.currency_id ',
                            (tuple(move_state), period_id, tuple(self.journal_ids)))
            dict = self.cr.dictfetchall()
        
        if data['form']['display_account']=='not_zero':
            self.cr.execute('SELECT j.code, j.name, l.amount_currency,c.symbol AS currency_code,l.currency_id, '
                            'SUM(l.debit) AS debit, SUM(l.credit) AS credit '
                            'FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'LEFT JOIN account_journal j ON (l.journal_id=j.id) '
                            'LEFT JOIN res_currency c on (l.currency_id=c.id)'
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s ' + self.query_get_clause + ' '
                            'GROUP BY j.id, j.code, j.name, l.amount_currency, c.symbol, l.currency_id ',
                            (tuple(move_state), period_id, tuple(self.journal_ids)))
            datas = self.cr.dictfetchall()
            for d in datas:
                if d.get('debit')-d.get('credit')!= 0.0:
                    dict.append(d)
                    
        if data['form']['display_account']=='specific_accounts':
            self.cr.execute('SELECT j.code, j.name, l.amount_currency,c.symbol AS currency_code,l.currency_id, '
                            'SUM(l.debit) AS debit, SUM(l.credit) AS credit '
                            'FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'LEFT JOIN account_journal j ON (l.journal_id=j.id) '
                            'LEFT JOIN res_currency c on (l.currency_id=c.id)'
                            'LEFT JOIN account_account a on (a.id=l.account_id)'
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s AND a.id IN %s' + self.query_get_clause + ' '
                            'GROUP BY j.id, j.code, j.name, l.amount_currency, c.symbol, l.currency_id ',
                            (tuple(move_state), period_id, tuple(self.journal_ids), tuple(data['form']['account_ids'])))
            dict = self.cr.dictfetchall()                    
        
        return dict

    def _set_get_account_currency_code(self, account_id):
        self.cr.execute("SELECT c.symbol AS code "\
                        "FROM res_currency c, account_account AS ac "\
                        "WHERE ac.id = %s AND ac.currency_id = c.id" % (account_id))
        result = self.cr.fetchone()
        if result:
            self.account_currency = result[0]
        else:
            self.account_currency = False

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
        Function _get_sortby: Obtains the value of field amount_currency from wizard.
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

    def _sum_debit_period(self, data, period_id, journal_id=False):
        '''
        Function _sum_debit_period: Obtains the debit of a period in a period.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False   
        @param period_id: id of period to get debit
                    type: integer
                    default value:False
        @param journal_id: id of journal to get debit
                    type: integer
                    default value:False
        @return: Returns sum of debits of journal in period passed by parameter.
                type: float
        '''      
        result= 0.0
        if journal_id:
            journals = [journal_id]
        else:
            journals = self.journal_ids
        if not journals:
            return 0.0
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']
            
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT SUM(l.debit) FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s ' + self.query_get_clause + ' ' \
                            'AND l.state<>\'draft\'',
                            (tuple(move_state), period_id, tuple(journals)))
            result = self.cr.fetchone()[0] or 0.0
        if data['form']['display_account']=='not_zero':
            self.cr.execute('SELECT SUM(l.debit) as debit, SUM (l.credit) as credit FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s ' + self.query_get_clause + ' ' \
                            'AND l.state<>\'draft\'',
                            (tuple(move_state), period_id, tuple(journals)))
            temp = self.cr.dictfetchall()
            for t in temp:
                if t.get('debit') - t.get('credit')!= 0.0:
                    result =  result + t.get('debit')
        if data['form']['display_account']== 'specific_accounts':
             self.cr.execute('SELECT SUM(l.debit) FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s AND l.account_id IN %s' + self.query_get_clause + ' ' \
                            'AND l.state<>\'draft\'',
                            (tuple(move_state), period_id, tuple(journals),tuple(data['form']['account_ids'])))
             result = self.cr.fetchone()[0] or 0.0
        return result

    def _sum_credit_period(self,data, period_id, journal_id=None):
        '''
        Function _sum_credit_period: Obtains the credit of a period in a period.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False   
        @param period_id: id of period to get credit
                    type: integer
                    default value:False
        @param journal_id: id of journal to get credit
                    type: integer
                    default value:False
        @return: Returns sum of credit of journal in period passed by parameter.
                type: float
        '''   
        result= 0.0
        if journal_id:
            journals = [journal_id]
        else:
            journals = self.journal_ids
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']
        if not journals:
            return 0.0
        
        if data['form']['display_account']=='movement':
            self.cr.execute('SELECT SUM(l.credit) FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s ' + self.query_get_clause + ' ' \
                            'AND l.state<>\'draft\'',
                            (tuple(move_state), period_id, tuple(journals)))
            result = self.cr.fetchone()[0] or 0.0
        if data['form']['display_account']=='not_zero':
            self.cr.execute('SELECT SUM(l.debit) as debit, SUM (l.credit) as credit FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s ' + self.query_get_clause + ' ' \
                            'AND l.state<>\'draft\'',
                            (tuple(move_state), period_id, tuple(journals)))
            temp = self.cr.dictfetchall()
            for t in temp:
                if t.get('debit') - t.get('credit')!= 0.0:
                    result =  result + t.get('credit')
        if data['form']['display_account']== 'specific_accounts':
             self.cr.execute('SELECT SUM(l.credit) FROM account_move_line l '
                            'LEFT JOIN account_move am ON (l.move_id=am.id) '
                            'WHERE am.state IN %s AND l.period_id=%s AND l.journal_id IN %s AND l.account_id IN %s' + self.query_get_clause + ' ' \
                            'AND l.state<>\'draft\'',
                            (tuple(move_state), period_id, tuple(journals),tuple(data['form']['account_ids'])))
             result = self.cr.fetchone()[0] or 0.0
        return result

report_sxw.report_sxw('report.df_account_general_journal', 'account.journal.period', 'addons/df_account/report/df_account_general_journal.rml', parser=df_account_general_journal, header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: