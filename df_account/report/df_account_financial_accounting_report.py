##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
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
from osv import fields, osv
from tools.translate import _
from report import report_sxw
import pooler


class df_account_financial_accounting_report(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context=None):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown 
        in PDF document.
        '''
        super(df_account_financial_accounting_report, self).__init__(cr, uid,
                                                         name, context=context)
        self.localcontext.update({
            'get_lines': self.get_lines,
            'time': time,
            'get_fiscalyear': self._get_fiscalyear,
            'get_account': self._get_account,
            'get_start_period': self.get_start_period,
            'get_end_period': self.get_end_period,
            'get_filter': self._get_filter,
            'get_start_date': self._get_start_date,
            'get_end_date': self._get_end_date,
            'get_company_name': self._get_company_name,
            'get_company_code': self._get_company_code,            
            'get_target_move': self._get_target_move,
        })
        self.context = context        
        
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
            if data['form']['target_move'] == 'posted':
                return _('All Posted Entries')
            elif data['form']['target_move'] == 'all':
                return _('All Entries')
        return _('No Filter')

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
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
            browse(self.cr, self.uid, data['form']['chart_account_id']).name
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
        if data.get('form', False) and data['form'].get('fiscalyear_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').\
        browse(self.cr, self.uid, data['form']['fiscalyear_id']).name
        return ''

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
        return super(df_account_financial_accounting_report, self).\
            set_context(objects, data, new_ids, report_type=report_type)

    def get_lines(self, data):        
        '''
        Function _get_lines: to search the lines of the reports selected with its information to show in PDF document.
        @param form: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False            
        @return: Returns a dictionary with lines of the report selected.
                type: list
        '''        
        fiscal_year= self.pool.get('account.fiscalyear').browse(self.cr,self.uid,data['form']['fiscalyear_id'])
        date_start = fiscal_year.date_start
        date_stop = fiscal_year.date_stop
        
        if data['form']['filter'] == 'filter_period':
            date_start = self.pool.get('account.period').browse(self.cr,self.uid,data['form']['period_from']).date_start
            date_stop = self.pool.get('account.fiscalyear').browse(self.cr,self.uid,data['form']['fiscalyear_id']).date_stop
            
        if data['form']['filter'] == 'filter_date':
            date_start = data['form']['date_from']
            date_stop = data['form']['date_to']
            
        move_state = ['draft','posted']
        if data['form']['target_move'] == 'posted':
            move_state = ['posted']
                
        # Se buscan los saldos de las cuentas transitorias en los periodos definidos.
        self.cr.execute("SELECT a.code AS code, a.name AS name, SUM(l.debit) AS debit, SUM(l.credit) AS credit \
                    FROM account_move_line l \
                    INNER JOIN account_move am ON (l.move_id=am.id) \
                    INNER JOIN account_account a ON (l.account_id=a.id) \
                    WHERE am.state IN %s AND am.date>=%s AND am.date<=%s AND a.without_balance=TRUE \
                    GROUP BY a.code, a.name",
                    (tuple(move_state),date_start,date_stop,))
        acc_with_balace = self.cr.dictfetchall()        
        
        if acc_with_balace:
            list_account=[]
            for a in acc_with_balace:
                if a.get('debit')-a.get('credit')!=0.0:
                    list_account.append(a.get('code')+'-'+a.get('name'))
            if list_account:
                list = ', '.join(list_account)
                raise osv.except_osv(_("Error"), _("The financial report can not be printed because the follow accounts has balance: %s.") % (list))
        lines = []
        account_obj = self.pool.get('account.account')
        currency_obj = self.pool.get('res.currency')
        ids2 = self.pool.get('account.financial.report').\
        _get_children_by_order(self.cr, self.uid,
                               [data['form']['account_report_id'][0]],
                               context=data['form']['used_context'])
        for report in self.pool.get('account.financial.report').\
        browse(self.cr, self.uid, ids2, context=data['form']['used_context']):
            vals = {
                'name': report.name,
                'balance': report.balance,
                'type': 'report',
                'level': bool(report.style_overwrite) and report.\
                                            style_overwrite or report.level,
                'account_type': report.type == 'sum' and 'view' or False,
                'show': report.show_in_document
            }
            if data['form']['debit_credit']:
                vals['debit'] = report.debit
                vals['credit'] = report.credit
            if data['form']['enable_filter']:
                vals['balance_cmp'] = self.pool.\
                get('account.financial.report').browse(self.cr, self.uid,
               report.id, context=data['form']['comparison_context']).balance
            lines.append(vals)
            account_ids = []
            if report.display_detail == 'no_detail':
                continue
            if report.type == 'accounts' and report.account_ids:
                account_ids = account_obj._get_children_and_consol(self.cr,
                               self.uid, [x.id for x in report.account_ids])
            elif report.type == 'account_type' and report.account_type_ids:
                account_ids = account_obj.search(self.cr, self.uid,
                                 [('user_type', 'in',
                                   [x.id for x in report.account_type_ids])])
            if account_ids:
                for account in account_obj.browse(self.cr, self.uid,
                          account_ids, context=data['form']['used_context']):
                    if report.display_detail == 'detail_flat' and account.type\
                                                                == 'view':
                        continue
                    flag = False
                    vals = {
                        'name': account.code + ' ' + account.name,
                        'balance':  account.balance != 0 and account.balance *\
                         report.sign or account.balance,
                        'type': 'account',
                        'level': report.display_detail ==\
                        'detail_with_hierarchy' and\
                        min(account.level + 1, 6) or 6,
                        'account_type': account.type,
                    }

                    if data['form']['debit_credit']:
                        vals['debit'] = account.debit
                        vals['credit'] = account.credit
                    if not currency_obj.is_zero(self.cr, self.uid,\
                            account.company_id.currency_id, vals['balance']):
                        flag = True
                    if data['form']['enable_filter']:
                        vals['balance_cmp'] = account_obj.browse(self.cr,
                         self.uid, account.id,
                         context=data['form']['comparison_context']).balance
                        if not currency_obj.is_zero(self.cr, self.uid,
                        account.company_id.currency_id, vals['balance_cmp']):
                            flag = True
                    if flag:
                        lines.append(vals)
        return lines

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


report_sxw.report_sxw('report.df_account_financial_accounting_report',
                      'account.financial.report',
    'addons/df_account/report/df_account_financial_accounting_report.rml',
    parser=df_account_financial_accounting_report, header='internal')


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
