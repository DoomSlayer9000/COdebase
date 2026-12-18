# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import datetime, date
import calendar

from df_budget_planning_area.df_budget_planning_area import register_areas

register_areas('df.budget.plan.purchase',registry_func=lambda cr,uid,\
                       context=None:('df.budget.plan.purchase',_('Purchases')))

class df_budget_plan_purchase(osv.osv_memory):
    """To obtain information from the purchases to create a budget plan"""
    _inherit = 'df.budget.plan.area'
    _name = 'df.budget.plan.purchase'
    _description = 'Budget purchases'
    
    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Redefining the method 
        Gets the amount of the indicators in purchase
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

        criteria = [('type','=','normal')]
        if len(indicators) == 0:
            indicators = self.pool.get('df.indicator').\
                                      search(cr, uid, criteria)
        
        result = {}
        for indicator_id in indicators:
            result[indicator_id] = {'january':0, 
                                    'february' :0, 
                                    'march' : 0, 
                                    'april' : 0, 
                                    'may' : 0, 
                                    'june' : 0, 
                                    'july' : 0, 
                                    'august' : 0, 
                                    'september' : 0, 
                                    'october' : 0, 
                                    'november' : 0, 
                                    'december': 0, 
                                    'total_annual' : 0
                                }
        
        year_first_day = date(year, 1, 1)
        year_last_day = date(year, 12, 31)
        
        order_filters = []
        order_filters.append(('company_id.id','=',company_id))
        order_filters.append(('date_approve','>=',year_first_day))
        order_filters.append(('date_approve','<=',year_last_day))
        order_filters.append(('state','in',['approved', 'done']))
        if partner_id:
            order_filters.append(('partner_id','in',[partner_id]))
        
        purchase_order_object = self.pool.get('purchase.order')
        purchase_order_ids = purchase_order_object.search(cr, uid, order_filters)

        search_lines = []
        # add filter for analytic_account_id in search for purchases order' details lines
        if analytic_account_id:
            search_lines.append(('account_analytic_id', '=', analytic_account_id))
        search_lines.append(('order_id', 'in', purchase_order_ids))

        purchase_order_line_object = self.pool.get('purchase.order.line')
        line_ids = purchase_order_line_object.search(cr, uid, search_lines)
        lines = purchase_order_line_object.browse(cr, uid, line_ids)

        for po_line in lines:
            if po_line.order_id.pricelist_id.currency_id.id == currency_id:
                month = datetime.strptime(po_line.order_id.date_approve, "%Y-%m-%d").month
                month_name = self.get_month_name(month)
                subtotal = po_line.price_subtotal
                if po_line.product_id.outcome_indicator_id and po_line.product_id.outcome_indicator_id.id in indicators:
                    result[po_line.product_id.outcome_indicator_id.id][month_name] += subtotal
                    result[po_line.product_id.outcome_indicator_id.id]['total_annual'] += subtotal
                
                for tax_id in po_line.taxes_id:
                    if tax_id.indicator_id.id in indicators:
                        result[tax_id.indicator_id.id][month_name] += tax_id.amount
                        result[tax_id.indicator_id.id]['total_annual'] += tax_id.amount
                    
        return result
    
    def get_month_name(self,month):
        months = [ 'january', 'february','march','april','may','june','july','august','september','october','november','december'] 
        return months[month -1]
        
df_budget_plan_purchase()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
