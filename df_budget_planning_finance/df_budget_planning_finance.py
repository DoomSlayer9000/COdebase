# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import datetime, date

from df_budget_planning_area.df_budget_planning_area import register_areas

register_areas('df.budget.plan.finance',registry_func=lambda cr,uid,\
                       context=None:('df.budget.plan.finance', _('Finance')))

DOCUMENT_WITH_TERMS = [
                  'change_letter',
                  'be_payment',
                  'credit_letter'
]


class df_budget_plan_finance(osv.osv_memory):
    """To obtain information from the finance to create a budget plan"""
    _inherit = 'df.budget.plan.area'
    _name = 'df.budget.plan.finance'
    _description = 'Budget Finance'

    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Redefining the method
        Gets the amount of the indicators in Finance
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

        if indicators:
            indicators_id = indicators
        else:
            indicators_id = self.pool.get('df.indicator').search(cr, uid,
                                            [('type', '=', 'normal')])

        result = {}
        for indicator in indicators_id:
            #initializing the list for the month values of the indicator
            months = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            total_annual = 0

            #types of document for the detail lines search
            doc_types = ['check_deposit', 'cash_deposit', 'transfer',
                         'automated_payments', 'adjustment',
                         'liquidity_letter', 'change_letter', 'be_payment',
                         'check', 'onat_model', 'surcharge',
                         'banking_commission', 'automated_charges',
                         'credit_letter']

            #attribute list for the detail lines search
            attr_search = [
                 ('indicator_id.id', '=', indicator),
                 ('document_id.company_bank_account_id.currency.id', '=',
                    currency_id),
                 ('document_id.type_id.type_id.type', 'in', doc_types),
                 ('document_id.company_id.id','=',company_id)]

            #adding the optional parameters to the attr_search
            if analytic_account_id:
                attr_search.append(('analytic_id.id', '=',
                                    analytic_account_id))
            if partner_id:
                attr_search.append(('document_id.partner_id.id', '=',
                                    partner_id))

            #looking for the detail lines that obey filters in the search
            details_lines_ids = self.pool.get('df.finance.document.line').\
                                    search(cr, uid, attr_search)

            if details_lines_ids:
                for line in self.pool.get('df.finance.document.line').\
                        browse(cr, uid, details_lines_ids, context=context):
                    document = self.pool.get('df.finance.document').\
                        browse(cr, uid, line.document_id.id, context=context)

                    if document.type_id.nature == 'credit':
                        month_value = self.month_value_credit(cr, uid, context,
                                                line.amount, year, document)
                    else:
                        month_value = self.month_value_debit(cr, uid, context,
                                                line.amount, year, document)

                    for x in month_value:
                        months[x['month'] - 1] += x['value']

            for month in months:
                total_annual += month

            result[indicator] = {'january':  months[0],
                'february': months[1], 'march': months[2], 'april': months[3],
                   'may': months[4], 'june': months[5], 'july': months[6],
                   'august': months[7], 'september': months[8],
                   'october': months[9], 'november': months[10],
                   'december': months[11], 'total_annual': total_annual}

        return result

    def month_value_credit(self, cr, uid, context, amount, year, document):

        res = []

        #documents with terms (change_letter,be_payment,credit_letter)
        #in this case there will not be credit_letter -- nature 'credit'
        if document.type in DOCUMENT_WITH_TERMS:
            #if the document has terms no value is returned
            #change_letter and be_payment are both df.treasury.effect
            attr_search = [('document_id', '=', document.id),
                           ('term_ids', '!=', False)]
            if len(self.pool.get('df.treasury.effect').search(cr, uid,
                                                        attr_search)) != 0:
                return res

        #types with ('processed +'   'returned -')
        docs_group_1 = ['check_deposit', 'cash_deposit', 'transfer',
                        'liquidity_letter', 'automated_payments',
                        'change_letter', 'be_payment']

        #types with ('processed +')
        docs_group_2 = ['adjustment']

        if document.type in docs_group_1:
            for state in document.state_historic_ids:
                date = datetime.strptime(state.state_date, '%Y-%m-%d')
                if  date.year == year:
                    if state.state_key == 'processed':
                        res.append({'month': date.month, 'value': amount})
                    if state.state_key == 'returned':
                        res.append({'month': date.month, 'value': amount * -1})
            return res

        if document.type in docs_group_2:
            for state in document.state_historic_ids:
                date = datetime.strptime(state.state_date, '%Y-%m-%d')
                if  date.year == year:
                    if state.state_key == 'processed':
                        res.append({'month': date.month, 'value': amount})
            return res

        return res

    def month_value_debit(self, cr, uid, context, amount, year, document):

        res = []

        #documents with terms (change_letter,be_payment,credit_letter)
        if document.type in DOCUMENT_WITH_TERMS:
            #if the document has terms no value is returned

            if document.type == 'credit_letter':
                attr_search = [('document_id', '=', document.id),
                           ('credit_letter_ids', '!=', False)]
                if len(self.pool.get('df.treasury.credit.letter').search(cr,
                                                    uid, attr_search)) != 0:
                    return res
            else:
                #change_letter and be_payment are both df.treasury.effect
                attr_search = [('document_id', '=', document.id),
                               ('term_ids', '!=', False)]
                if len(self.pool.get('df.treasury.effect').search(cr, uid,
                                                        attr_search)) != 0:
                    return res

        #types with ('transit +'  'expired - '  'cancelled - '  'returned -')
        docs_group_1 = ['check', 'transfer', 'liquidity_letter', 'onat_model']

        #types with ('processed +')
        docs_group_2 = ['surcharge', 'banking_commission']

        #types with ('processed +'   'returned -')
        docs_group_3 = ['automated_charges', 'change_letter', 'be_payment',
                        'credit_letter']

        if document.type in docs_group_1:
            for state in document.state_historic_ids:
                date = datetime.strptime(state.state_date, '%Y-%m-%d')
                if  date.year == year:
                    if state.state_key == 'transit':
                        res.append({'month': date.month, 'value': amount})
                    if state.state_key in ['expired', 'cancelled', 'returned']:
                        res.append({'month': date.month, 'value': amount * -1})
            return res

        if document.type in docs_group_2:
            for state in document.state_historic_ids:
                date = datetime.strptime(state.state_date, '%Y-%m-%d')
                if  date.year == year:
                    if state.state_key == 'processed':
                        res.append({'month': date.month, 'value': amount})
            return res

        if document.type in docs_group_3:
            for state in document.state_historic_ids:
                date = datetime.strptime(state.state_date, '%Y-%m-%d')
                if  date.year == year:
                    if state.state_key == 'processed':
                        res.append({'month': date.month, 'value': amount})
                    if state.state_key == 'returned':
                        res.append({'month': date.month, 'value': amount * -1})
            return res
        return res

df_budget_plan_finance()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
