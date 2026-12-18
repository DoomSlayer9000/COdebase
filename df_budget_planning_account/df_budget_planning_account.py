# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import datetime, date
import math

from df_budget_planning_area.df_budget_planning_area import register_areas
from dis import findlabels

register_areas('df.budget.plan.accounting',registry_func=lambda cr,uid,\
               context=None:('df.budget.plan.accounting', _('Accounting')))

class df_budget_plan_accounting(osv.osv_memory):
    """To obtain information from the accounting to create a budget plan"""
    _inherit = 'df.budget.plan.area'
    _name = 'df.budget.plan.accounting'
    _description = 'Budget Accounting'

    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Redefining the method
        Gets the amount of the indicators in Accounting
        @param year: The year to obtain the information
        @param currency_id: Currency id
        @param indicators: List of indicators id, if is empty
                           obtain all indicators
        @param analytic_account_id: Analytic account id, is optional
        @param partner: Partner id, a partner is a customer or provider in
                        open, is optional
        @return: Dictionary with the indicators id and amounts for months
                {'1':{'january':150, 'february' :300,....},
                 '2':{'january':300, 'february' :500,....}
                }
        """
        
        result = {}
        type_currency = ''
            
        cmpny = self.pool.get('res.company').\
                    browse(cr, uid, company_id, context=context)

        if indicators:
            indicators_id = indicators
        else:
            indicators_id = self.pool.get('df.indicator').search(cr, uid,
                                            [('type', '=', 'normal')])

        for indicator in indicators_id:
            #initializing the list for the month values of the indicator
            months = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            total_annual = 0
            
            moves_ids = self.pool.get('account.move').\
                                    search(cr, uid, [('state','=','posted'),
                                                     ('company_id.id','=',company_id)])
                                    
            #attribute list for the detail lines search
            if cmpny.currency_id.id == currency_id:
                attr_search = [
                   ('indicator_id.id', '=', indicator),
                   ('currency_id', '=', None),
                   ('move_id.id', 'in', moves_ids)]
                type_currency = 'base'
            else:
                attr_search = [
                   ('indicator_id.id', '=', indicator),
                   ('original_currency.id', '=',currency_id),
                   ('move_id.id', 'in', moves_ids)]
                type_currency = 'additional'

            #adding the optional parameters to the attr_search
            if analytic_account_id:
                attr_search.append(('analytic_account_id.id', '=',
                                    analytic_account_id))
            if partner_id:
                attr_search.append(('partner_id.id', '=',
                                    partner_id))

            #looking for the detail lines that obey filters in the search
            details_lines_ids = self.pool.get('account.move.line').\
                                    search(cr, uid, attr_search)
            auxiliar_dict =  {}
            if details_lines_ids:
                for line in self.pool.get('account.move.line').\
                        browse(cr, uid, details_lines_ids, context=context):
                    if line.account_id.type in ['income','expense']:
                        if analytic_account_id:
                            acc_analytic_lines_ids = line.analytic_lines
                            month_value = self.month_value_analitic_line(cr, uid, context, acc_analytic_lines_ids, year,
                                type_currency)
                            if not auxiliar_dict.has_key(line.account_id.id):
                                auxiliar_dict[line.account_id.id] = month_value
                            else:
                                months_numbers = []
                                for e1 in month_value:
                                    find = False
                                    for e in auxiliar_dict[line.account_id.id]:
                                        if e['month'] == e1['month']:
                                            find = True
                                            e.update({'value': e['value'] + e1['value']})
                                    if not find:
                                        months_numbers.append(e1['month'])
                                if len(months_numbers) > 0:
                                    for e1 in month_value:
                                        if e1['month'] in months_numbers:
                                            auxiliar_dict[line.account_id.id].append(e1)
                        else:
                            month_value = self.month_value_move_line(cr, uid, context, line, year, type_currency)
                            if not auxiliar_dict.has_key(line.account_id.id):
                                auxiliar_dict[line.account_id.id] = month_value
                            else:
                                months_numbers = []
                                for e1 in month_value:
                                    find = False
                                    for e in auxiliar_dict[line.account_id.id]:
                                        if e['month'] == e1['month']:
                                            find = True
                                            e.update({'value': e['value'] + e1['value']})
                                    if not find:
                                        months_numbers.append(e1['month'])
                                if len(months_numbers) > 0:
                                    for e1 in month_value:
                                        if e1['month'] in months_numbers:
                                            auxiliar_dict[line.account_id.id].append(e1)

            for k, val in auxiliar_dict.items():
                if len(val) > 1:
                    for val1 in val:
                        months[val1['month'] - 1] += abs(val1['value'])
                else:
                    months[val[0]['month'] - 1] += abs(val[0]['value'])

            for month in months:
                total_annual += abs(month)

            result[indicator] = {'january':  months[0],
                'february': months[1], 'march': months[2], 'april': months[3],
                   'may': months[4], 'june': months[5], 'july': months[6],
                   'august': months[7], 'september': months[8],
                   'october': months[9], 'november': months[10],
                   'december': months[11], 'total_annual': total_annual}

        return result
    
    def month_value_analitic_line(self, cr, uid, context, analitic_lines,\
                                                     year,type_currency):

        """
        This method is used to set value per month for each account analytic line.

        :param analitic_lines: Analytic Lines Id's.
        :returns: dictionary with the value per month for each account analytic line.
        """

        res = []
        amount = 0
        
        for line in analitic_lines:
            date = datetime.strptime(line.date, '%Y-%m-%d')
            if date.year == year: 
                if type_currency:
                    if type_currency == 'base':
                        amount = line.amount
                    else:
                        amount = line.amount_original_currency
            res.append({'month': date.month, 'value': amount})
        return res
    
    def month_value_move_line(self, cr, uid, context, line,\
                                                     year,type_currency):

        """
        This method is used to set value per month for each account move line.

        :param line: Move Lines Id's.
        :returns: dictionary with the value per month for each account move line.
        """

        res = []
        amount = 0
        
        date = datetime.strptime(line.date, '%Y-%m-%d')
        if date.year == year: 
            if type_currency:
                if type_currency == 'base':
                    amount = line.debit - line.credit
                else:
                    amount = line.amount_currency
        res.append({'month': date.month, 'value': amount})
        return res
    
df_budget_plan_accounting()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
