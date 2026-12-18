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

import time
from tools.translate import _
from report import report_sxw
import pooler


class df_account_financial_accounting_bp_report(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context=None):
        super(df_account_financial_accounting_bp_report, self).__init__(cr, uid,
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
        })
        self.context = context

    def _get_company_name(self, data):
        '''
        Function _get_company_name: Returns the company's name.
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns the company's name.
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                                    False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.name
        return ''

    def _get_company_code(self, data):
        '''
        Function _get_company_code: Returns the company's code.
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns the company's code.
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.code
        return ''

    def _get_filter(self, data):
        '''
        Function _get_filter: Returns the  parameter of
        filter selected across the Wizard.
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns the filter selected.
        '''
        if data.get('form', False) and data['form'].get('filter', False):
            if data['form']['filter'] == 'filter_date':
                return _('Date')
            elif data['form']['filter'] == 'filter_period':
                return _('Periods')
        return _('No Filter')

    def _get_end_date(self, data):
        '''
        Function _get_end_date: Returns the End Date if it was \
        selected from the filter across the wizard".
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id,
        filter and others
        @return: Returns End Date.
        '''
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def _get_start_date(self, data):
        '''
        Function _get_start_date: Returns the Start Date if it was \
        selected from the filter across the wizard".
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns Start Date.
        '''
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''

    def get_start_period(self, data):
        '''
        Function get_start_period: Returns the Start Period if it was
        selected from the filter across the wizard".
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns Start Period.
        '''
        if data.get('form', False) and data['form'].get('period_from', False):
            return pooler.get_pool(self.cr.dbname).get('account.period').\
                browse(self.cr, self.uid, data['form']['period_from']).name
        return ''

    def get_end_period(self, data):
        '''
        Function get_end_period: Returns the End Period if it was
        selected from the filter across the wizard".
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns End Period.
        '''
        if data.get('form', False) and data['form'].get('period_to', False):
            return pooler.get_pool(self.cr.dbname).get('account.period').\
                browse(self.cr, self.uid, data['form']['period_to']).name
        return ''

    def _get_account(self, data):
        '''
        Function _get_account: Returns an account object,
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id,
        filter and others
        @return: Returns the balance of account.
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
            browse(self.cr, self.uid, data['form']['chart_account_id']).name
        return ''

    def _get_fiscalyear(self, data):
        '''
        Function _get_fiscalyear: Returns the Fiscal Year
        selected in the wizard".
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns Fiscal Year.
        '''
        if data.get('form', False) and data['form'].get('fiscalyear_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').\
        browse(self.cr, self.uid, data['form']['fiscalyear_id']).name
        return ''

    def set_context(self, objects, data, ids, report_type=None):
        '''
        Function set_context: Updates the context with data introduced \
        via wizard
        @param self: the self object of class Python,
        @param objects: Objects to obtain the data to be printed \
        in the pdf report
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @param ids: The ids of accounts that belongs to chart account selected
        @report_type: The type of report to be printed
        '''
        new_ids = ids
        if (data['model'] == 'ir.ui.menu'):
            new_ids = 'chart_account_id' in data['form'] and\
            [data['form']['chart_account_id']] or []
            objects = self.pool.get('account.account').browse(self.cr,
                                                          self.uid, new_ids)
        return super(df_account_financial_accounting_bp_report, self).\
            set_context(objects, data, new_ids, report_type=report_type)            


    def get_plan_for_account(self,data,account, years): 
        init_period=''
        end_period=''
        init_year_period = ''
        end_year_period =''
        init_period_date=''
        end_period_date=''
        if data['form']['filter'] == 'filter_date':
            years = []
            init_period_date = data['form']['date_from']          
            end_period_date = data['form']['date_to']
            init_year_period = int(init_period_date.split('-')[0])
            end_year_period =int(end_period_date.split('-')[0])
            init_year_period_flag=init_year_period
            while (init_year_period_flag<=end_year_period):
                years.append(str(init_year_period_flag))
                init_year_period_flag+=1
        if data['form']['filter'] == 'filter_period':
            years = []
            init_period=data['form']['period_from']
            end_period=data['form']['period_to']
            init_period_date = self.pool.get('account.period').browse(self.cr, self.uid, init_period).date_start          
            end_period_date = self.pool.get('account.period').browse(self.cr, self.uid, end_period).date_stop
            init_year_period = int(init_period_date.split('-')[0])
            end_year_period =int(end_period_date.split('-')[0])
            init_year_period_flag=init_year_period
            while (init_year_period_flag<=end_year_period):
                years.append(str(init_year_period_flag))
                init_year_period_flag+=1
                           
            
        self.cr.execute("SELECT bp.year AS year, bpi.id AS bpi_id, bpi.total_annual AS total_annual, \
                    bp.period AS period_bp, i.id as id_indicator \
                    FROM account_move_line as aml \
                    INNER JOIN df_indicator as i ON (aml.indicator_id = i.id) \
                    INNER JOIN df_budget_plan_indicator AS bpi ON (i.id = bpi.indicator_id) \
                    INNER JOIN df_budget_plan AS bp ON (bp.id = bpi.plan_id) \
                    WHERE (bp.state = 'approved') \
                    AND (aml.account_id = %s) \
                    AND (bp.year IN %s) \
                    AND (bp.level = 'general_budget_plan') \
                    GROUP BY bp.year, bpi.id, bpi.total_annual, bp.period, i.id",
                    (account.id, tuple(years)))
        indicators = self.cr.dictfetchall()
        
        plan = 0.0   
        months_year = {1:'january',
                       2:'february',
                       3:'march',
                       4:'april',
                       5:'may',
                       6:'june',
                       7:'july',
                       8:'august',
                       9:'september',
                       10:'october',
                       11:'november',
                       12:'december'
                     }
        months=[]
        
        for i in indicators: 
                                   
            if i.get('period_bp')=='annual':
                plan+= i.get('total_annual')
            else:
                if data.get('form', False) and data['form'].get('filter', False):
                    # CUANDO SE FILTRA POR FECHA
                    if data['form']['filter'] == 'filter_date' or  data['form']['filter'] == 'filter_period':   
                        init_month=int(init_period_date.split('-')[1])
                        end_month=int(end_period_date.split('-')[1])
                        year_per_period = []
                        init_year_period_flag=init_year_period
                        while (end_year_period>=init_year_period_flag):
                            year_per_period.append(str(init_year_period_flag))
                            init_year_period_flag+=1
                        if len(year_per_period)==1:                            
                            first_month = init_month
                            while first_month <=end_month:
                                months.append(months_year.get(first_month))
                                first_month+=1
                            self.cr.execute("select * from df_budget_plan_indicator where id = %s",(i.get('bpi_id'),))
                            bpi=self.cr.dictfetchall()[0]
                            for month in months:
                                plan+=bpi.get(month)
                        else:
                            first_year=year_per_period[0]
                            last_year=year_per_period[len(year_per_period)-1]
                            for year in year_per_period:
                                self.cr.execute(
                                        "SELECT bpi.january AS january, \
                                                bpi.february AS february, \
                                                bpi.march AS march, \
                                                bpi.april AS april, \
                                                bpi.may AS may, \
                                                bpi.june AS june, \
                                                bpi.july AS july, \
                                                bpi.august AS august, \
                                                bpi.september AS september, \
                                                bpi.october AS october, \
                                                bpi.november AS november, \
                                                bpi.december AS december \
                                    FROM df_budget_plan_indicator AS bpi \
                                    INNER JOIN df_budget_plan AS bp ON (bpi.plan_id = bp.id) \
                                    where bp.year = %s " ,(year,))
                                bpi=self.cr.dictfetchall()[0]
                                if year == first_year:
                                    first_month = init_month
                                    while first_month<=12:
                                        plan+=bpi.get(months_year.get(first_month))
                                        first_month+=1
                                if year == last_year:
                                    first_month = 1
                                    while first_month<=end_month:
                                        plan+=bpi.get(months_year.get(first_month))
                                        first_month+=1
                                if year != first_year and year != last_year:
                                    first_month = 1
                                    while first_month<=12:
                                        plan+=bpi.get(months_year.get(first_month))
                                        first_month+=1                     
                    #CUANDO NO SE FILTRA
                    else:
                        plan+= i.get('total_annual')
        return plan






#     def get_indicators_for_account(self,data,account, init_year, end_year):
#         
#         self.cr.execute("SELECT i.id \
#                     FROM (((account_account AS a \
#                     INNER JOIN account_move_line AS aml ON (a.id = aml.account_id)) \
#                     INNER JOIN account_move AS am ON (am.id = aml.period_id)\
#                     INNER JOIN df_indicator AS i ON (aml.indicator_id = i.id)) \
#                     INNER JOIN df_budget_plan_indicator AS bpi ON (i.id = bpi.indicator_id)) \
#                     INNER JOIN df_budget_plan AS bp ON (bp.id = bpi.plan_id) \
#                     WHERE (bp.state = 'approved') \
#                     AND (a.id = %s) \
#                     AND (bp.year = %s) \
#                     GROUP BY i.id",
#                     (account.id, init_year))
#         plan = self.cr.fetchone()[0] or 0.0        
#         return plan


    def get_lines(self, data):
        '''
        Function get_lines: search the lines of the reports selected.
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns a dictionary with lines of the report selected.
        '''
        fiscalyear= self.pool.get('account.fiscalyear').browse(self.cr,self.uid, data['form']['fiscalyear_id'])
        init_year = fiscalyear.date_start.split('-')[0]
        end_year = fiscalyear.date_stop.split('-')[0]
        # 1- crear una tupla con los annos que con contiene un ejercicio fiscal
        years = []
        init_year_int=int(init_year)
        end_year_int=int(end_year)
        while (end_year_int>=init_year_int):
            years.append(str(init_year_int))
            init_year_int+=1
        lines = []
        level = []
        account_obj = self.pool.get('account.account')
        currency_obj = self.pool.get('res.currency')
#        if data['form']['enable_plan']:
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
                'account_type': report.type == 'sum' and 'view' or
                                (report.type == 'account_report'
                                 and 'account_report' or False),
                'show': report.show_in_document
            }
            if data['form']['enable_plan']:
                vals['id'] = report.id
                vals['parent_id'] = report.parent_id.id
                vals['type_parent'] = 'report'
                vals['plan'] = 0.0
                if vals['account_type'] is 'account_report':
                    vals['account_report_id'] = report.account_report_id.id
                if  vals['level'] not in level:
                    level.append(vals['level'])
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
                                'detail_with_hierarchy' and \
                                min(account.level + 1, 6) or 6,
                        'account_type': account.type,
                    }

                    if data['form']['debit_credit']:
                        vals['debit'] = account.debit
                        vals['credit'] = account.credit
                    if data['form']['enable_plan']:
                        vals['id'] = account.id
                        if report.type == 'accounts' and report.account_ids:
                            if account in report.account_ids or\
                               account.parent_id in report.account_ids:
                                vals['parent_id'] = report.id
                                vals['type_parent'] = 'report'
                            else:
                                vals['parent_id'] = account.parent_id.id
                                vals['type_parent'] = 'account'
                        elif report.type == 'account_type' and\
                             report.account_type_ids:
                            if account.user_type in report.account_type_ids\
                               and not account.parent_id.parent_id.id:
                                vals['parent_id'] = report.id
                                vals['type_parent'] = 'report'
                            else:
                                vals['parent_id'] = account.parent_id.id
                                vals['type_parent'] = 'account'                        
                        
                        vals['plan'] = self.get_plan_for_account(data, account, years)
                        #Level Update
                        level_parent = self.search_level_parent_account(lines,
                                        vals['parent_id'], vals['type_parent'])
                        vals['level'] = report.display_detail == \
                                        'detail_with_hierarchy' and \
                                        min(level_parent + 1, 6) or 6
                        if vals['level'] not in level:
                            level.append(vals['level'])
                        flag = True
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
        if data['form']['enable_plan']:
            levels = sorted(level)
            self.update_plan_reprot(lines, levels)
            self.update_plant_for_account_report(lines)
            return lines
        return lines

    def update_plan_reprot(self, lines, levels):
        levels.reverse()
        for level in levels:
            for line in lines:
                if line['level'] == level and line['parent_id']:
                    self.update_plan_parent_view_nodes(lines,
                                                       line['parent_id'],
                                                       line['type_parent'],
                                                       line['plan'])

    def update_plan_parent_view_nodes(self, lines, parent_id, type_parent,
                                      value):
        for line in lines:
            if line['id'] == parent_id and line['type'] == type_parent:
                line['plan'] += value

    def search_level_parent_account(self, lines, parent_id, type_parent):
        for line in lines:
            if line['id'] == parent_id and line['type'] == type_parent:
                return line['level']

    def update_plant_for_account_report(self, lines):
        for line in lines:
            if line['account_type'] is 'account_report':
                plan = self.get_plan_for_account_report(lines,
                                            line['account_report_id'])
                if (plan > 0):
                    line['plan'] = plan
                    self.update_plan_parent(lines, line['parent_id'],
                                         line['type_parent'], line['plan'])

    def get_plan_for_account_report(self, lines, id_report):
        for line in lines:
            if line['id'] == id_report and line['type'] == 'report':
                return line['plan']

    def update_plan_parent(self, lines, parent_id, type_parent,
                                      plan):
        if bool(parent_id):
            for line in lines:
                if line['id'] == parent_id and line['type'] == type_parent:
                    if line['parent_id']:
                        line['plan'] += plan
                        self.update_plan_parent(lines, line['parent_id'],
                                         line['type_parent'], plan)

    def _get_company_reeup(self, data):
        '''
        Function _get_company_reeup: Returns the company's REEUP code.
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns the company's REEUP code.
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.reup_code
        return ''

    def _get_company_nae(self, data):
        '''
        Function _get_company_nae: Returns the company's NAE.
        @param self: the self object of class Python,
        @param data: the form arguments from Wizard like chart_account_id, \
        filter and others
        @return: Returns the company's NAE.
        '''
        if data.get('form', False) and data['form'].get('chart_account_id',
                                                        False):
            return pooler.get_pool(self.cr.dbname).get('account.account').\
                browse(self.cr, self.uid, data['form']['chart_account_id']).\
                company_id.nae
        return ''


report_sxw.report_sxw('report.df_account_financial_accounting_bp_report',
                      'account.financial.report',
    'addons/df_budget_planning_account/report/df_account_financial_accounting_bp_report.rml',
    parser=df_account_financial_accounting_bp_report, header='internal')


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
