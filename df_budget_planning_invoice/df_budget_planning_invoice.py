# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import datetime, date
import calendar

from df_budget_planning_area.df_budget_planning_area import register_areas

register_areas('df.budget.plan.invoice',registry_func=lambda cr,uid,\
                       context=None:('df.budget.plan.invoice', _('Invoicing')))

class df_budget_plan_invoice(osv.osv_memory):
    """To obtain information from the invoices to create a budget plan"""
    _inherit = 'df.budget.plan.area'
    _name = 'df.budget.plan.invoice'
    _description = 'Budget invoices'
    
    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Redefining the method 
        Gets the amount of the indicators in invoices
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
        
        invoice_type = context.get('invoice_type')
        types = []
        if invoice_type:
            if invoice_type == 'sales':
                types.append('out_invoice')
                types.append('out_refund')
            else:
                types.append('in_invoice')
                types.append('in_refund')
        else:
            types.append('out_invoice')
            types.append('in_invoice')
            types.append('out_refund')
            types.append('in_refund')

        year_first_day = date(year, 1, 1)
        year_last_day = date(year, 12, 31)
        invoice_filters = []
        invoice_filters.append(('date_invoice','>=',year_first_day))
        invoice_filters.append(('date_invoice','<=',year_last_day))
        invoice_filters.append(('state','in',['open', 'paid']))
        invoice_filters.append(('type', 'in', types))
        invoice_filters.append(('currency_id', '=', currency_id))
        invoice_filters.append(('company_id.id','=',company_id))
        
        if partner_id:
            invoice_filters.append(('partner_id','in',[partner_id]))
        
        invoice_object = self.pool.get('account.invoice')
        invoice_line_object = self.pool.get('account.invoice.line')
        invoice_ids = invoice_object.search(cr, uid, invoice_filters)
        invoice_objs = invoice_object.browse(cr, uid, invoice_ids)

        search_lines = []  # contain all filters for invoice lines
        search_lines.append(('invoice_id', 'in', invoice_ids))
        # add filter for analytic_account_id in search for invoices' details lines
        if analytic_account_id:
            search_lines.append(('account_analytic_id', '=', analytic_account_id))


        line_ids = invoice_line_object.search(cr, uid, search_lines)
        lines = invoice_line_object.browse(cr, uid, line_ids)
        
        for inv_line in lines:
            month = datetime.strptime(inv_line.invoice_id.date_invoice,"%Y-%m-%d").month
            month_name = self.get_month_name(month)
            subtotal = inv_line.price_subtotal
            if invoice_type == 'sales':
                if inv_line.product_id.income_indicator_id and inv_line.product_id.income_indicator_id.id in indicators:
                    result[inv_line.product_id.income_indicator_id.id][month_name] += subtotal
                    result[inv_line.product_id.income_indicator_id.id]['total_annual'] += subtotal

            elif invoice_type == 'purchases':
                if inv_line.product_id.outcome_indicator_id and inv_line.product_id.outcome_indicator_id.id in indicators:
                    result[inv_line.product_id.outcome_indicator_id.id][month_name] += subtotal
                    result[inv_line.product_id.outcome_indicator_id.id]['total_annual'] += subtotal
            else:
                if inv_line.invoice_id.type in ('out_invoice', 'out_refund') and inv_line.product_id.income_indicator_id and inv_line.product_id.income_indicator_id.id in indicators:
                    result[inv_line.product_id.income_indicator_id.id][month_name] += subtotal
                    result[inv_line.product_id.income_indicator_id.id]['total_annual'] += subtotal
                if inv_line.invoice_id.type in ('in_invoice', 'in_refund') and inv_line.product_id.outcome_indicator_id and inv_line.product_id.outcome_indicator_id.id in indicators:
                    result[inv_line.product_id.outcome_indicator_id.id][month_name] += subtotal
                    result[inv_line.product_id.outcome_indicator_id.id]['total_annual'] += subtotal

        # add for indicator the invoice's lines tax amount
        for invoice in invoice_objs:
            for tax_id in invoice.tax_line:
                if tax_id.indicator_id.id in indicators:
                    result[tax_id.indicator_id.id][month_name]+= tax_id.amount
                    result[tax_id.indicator_id.id]['total_annual']+= subtotal
                    
        return result
    
    def get_month_name(self,month):
        months = [ 'january', 'february','march','april','may','june','july','august','september','october','november','december'] 
        return months[month -1]
df_budget_plan_invoice()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
