# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import date, time, datetime, timedelta

from df_budget_planning_area.df_budget_planning_area import register_areas

register_areas('df.budget.plan.contract',registry_func=lambda cr,uid,\
                     context=None:('df.budget.plan.contract',_('Contracting')))

class df_budget_plan_contract(osv.osv_memory):
    """To obtain information from the contracts to create a budget plan"""
    _inherit = 'df.budget.plan.area'
    _name = 'df.budget.plan.contract'
    _description = 'Budget contracting'

    def get_month_name(self,month):
        months = [ 'january', 'february','march','april','may','june','july','august','september','october','november','december']
        return months[month -1]

        
    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Redefining the method 
        Gets the amount of the indicators in contract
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
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context=context)
            context.update({'lang': user.context_lang})

        filters = [('type','=','normal')]

        #search the indicator ids
        if len(indicators) == 0:
            indicators = self.pool.get('df.indicator').search(cr, uid, filters)
            
        #create a dic to save the data while searching
        data = {}
        for indicator_id in indicators:
            data[indicator_id] = {'january': 0,
                                    'february': 0,
                                    'march': 0,
                                    'april': 0,
                                    'may': 0,
                                    'june': 0,
                                    'july': 0,
                                    'august': 0,
                                    'september': 0,
                                    'october': 0,
                                    'november': 0,
                                    'december': 0, 
                                    'total_annual': 0
                                }

        contract_filters = []  # contain all filters for search for contracts
        
        # add the filter for company_id in the search for contracts
        contract_filters.append(('company_id.id','=',company_id))

        # add the filter for partner_id in the search for contracts
        if partner_id:
            contract_filters.append(('partner_id','in',[partner_id]))

        #add filter for start and finish date in the search for contracts
        dateFilterStart = datetime.strptime(str(year)+'-01-01', '%Y-%m-%d')
        dateFilterEnd = datetime.strptime(str(year)+"-12-31", '%Y-%m-%d')

        contract_filters.append(('filing_date','>=',dateFilterStart))
        contract_filters.append(('filing_date','<=',dateFilterEnd))

        # add the filter for state active or done in the search for contracts
        contract_filters.append(('state','in',['active','done']))

        # create the objects contract and contract detail line
        contract_object = self.pool.get("df.contract")
        contract_detail_line_object = self.pool.get("df.contract.detail_line")

        #do a search for contracts that are in state active or done and his start date is in the year specified
        contract_ids = contract_object.search(cr, uid, contract_filters)


        search_lines = []  # contain the all filters for search for contracts' details lines
        search_lines.append(('line_id','=',0))
        # add filter for currency_id in search for contracts' details lines
        if currency_id:
            search_lines.append(('currency_id','=',currency_id))

        # add filter for analytic_account_id in search for contracts' details lines
        if analytic_account_id:
            search_lines.append(('account_analytic_id','=',analytic_account_id))

        for contract_id in contract_ids:
            
            #find the detail lines of each contract found
            search_lines[0] = ('line_id','=',contract_id)

            line_ids = contract_detail_line_object.search(cr, uid, search_lines)
            for line_id in line_ids:
                line = contract_detail_line_object.browse(cr, uid, line_id)
                
                #the month of the start date of the contract will be the month we put the amount we will found
                month = datetime.strptime(line.start_date, '%Y-%m-%d').month
                month = self.get_month_name(month)
                if line.line_product and line.currency_id:
                    product = line.line_product
                    
                    #if is a contract of sales, look at the outcome_indicator property of the product, otherwise
                    # is a contract of purchases, then look at the income_indicator
                    # sum all amount of same months, we will calculate the total later after this search
                    
                    if line.line_id.sales:
                        if product.income_indicator_id and product.income_indicator_id.id in indicators:
                            indicator_id = product.income_indicator_id.id
                            month_amount = data[indicator_id][month] + line.amount
                            month_amount_total = data[indicator_id]['total_annual']+ line.amount
                            data[indicator_id].update({month: month_amount})                            
                            data[indicator_id].update({'total_annual': month_amount_total})
                    elif line.line_id.purchases:
                        if product.outcome_indicator_id and product.outcome_indicator_id.id in indicators:
                            indicator_id = product.outcome_indicator_id.id
                            month_amount = data[indicator_id][month] + line.amount
                            month_amount_total = data[indicator_id]['total_annual']+ line.amount
                            data[indicator_id].update({month: month_amount})
                            data[indicator_id].update({'total_annual': month_amount_total})

        return data

df_budget_plan_contract()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

