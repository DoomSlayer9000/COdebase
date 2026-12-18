# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _

from df_budget_planning_area.df_budget_planning_area import register_areas

register_areas('df.budget.plan.payroll',registry_func=lambda cr,uid,\
                       context=None:('df.budget.plan.payroll',_('Payroll')))

class df_budget_plan_payroll(osv.osv_memory):
    """To obtain information from the payroll to create a budget plan"""
    _inherit = 'df.budget.plan.area'
    _name = 'df.budget.plan.payroll'
    _description = 'Budget Payroll'
    
    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Redefining the method 
        Gets the amount of the indicators in payrrol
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
        
        if context is None:
            context = {}
        
        if len(indicators) == 0:
            criteria = [('type','=','normal')]
            indicators = self.pool.get('df.indicator').\
                                      search(cr, uid, criteria)
                                      
        if analytic_account_id:
            sql = '''SELECT ind.id, case extract(month from ps.date_to)
                    when 1 then 'january'
                    when 2 then 'february'
                    when 3 then 'march'
                    when 4 then 'april'
                    when 5 then 'may'
                    when 6 then 'june'
                    when 7 then 'july'
                    when 8 then 'august'
                    when 9 then 'september'
                    when 10 then 'october'
                    when 11 then 'november' 
                    else 'december' end as mes, wd.cost_center_id, sum(psl.total) as total
                  FROM hr_payslip_line psl inner join hr_payslip  ps on psl.slip_id = ps.id
                      inner join  hr_salary_rule sr on psl.salary_rule_id = sr.id
                      inner join df_indicator ind on sr.financial_id = ind.id 
                      inner join hr_payroll payroll on ps.payroll_id = payroll.id 
                      and  extract(year from ps.date_to) = %s
                      and ind.id in %s
                      and payroll.currency_id = %s
                      inner join hr_payslip_worked_days wd on
                            psl.worked_days_id = wd.id
                            and wd.cost_center_id = %s
                      inner join hr_payslip_run run on
                           ps.payslip_run_id = run.id
                           and run.company_id = %s
                      inner join hr_payslip_run run on
                           ps.payslip_run_id = run.id
                           and run.company_id = %s
                  GROUP BY ind.id, mes, wd.cost_center_id
                  '''
        else:
            sql = '''SELECT ind.id, case extract(month from ps.date_to)
                    when 1 then 'january'
                    when 2 then 'february'
                    when 3 then 'march'
                    when 4 then 'april'
                    when 5 then 'may'
                    when 6 then 'june'
                    when 7 then 'july'
                    when 8 then 'august'
                    when 9 then 'september'
                    when 10 then 'october'
                    when 11 then 'november' 
                    else 'december' end as mes, sum(psl.total) as total
                  FROM hr_payslip_line psl inner join hr_payslip  ps on psl.slip_id = ps.id
                      inner join  hr_salary_rule sr on psl.salary_rule_id = sr.id
                      inner join df_indicator ind on sr.financial_id = ind.id 
                      inner join hr_payroll payroll on ps.payroll_id = payroll.id 
                      and  extract(year from ps.date_to) = %s
                      and ind.id in %s
                      and payroll.currency_id = %s
                      inner join hr_payslip_run run on
                           ps.payslip_run_id = run.id
                           and run.company_id = %s
                  GROUP BY ind.id, mes
                  '''
        
        result = {}
        
#        cr.execute(sql%(year,tuple( indicators)))
#        res = cr.fetchall()
        
        for indicator_id in indicators:
            result[indicator_id] = {'january':0, 'february' :0, 'march' : 0, 'april' : 0, 
                                    'may' : 0, 'june' : 0, 'july' : 0, 'august' : 0, 
                                    'september' : 0, 'october' : 0, 'november' : 0, 
                                    'december': 0, 'total_annual' : 0}
            
            if analytic_account_id:
                str_sql = sql%(year, "(%s)"%indicator_id, "(%s)"%currency_id,analytic_account_id, company_id)
            else:
                str_sql = sql%(year, "(%s)"%indicator_id, "(%s)"%currency_id, company_id)
            
            cr.execute(str_sql)
            
            for row in cr.dictfetchall():
                result[indicator_id][row['mes'] ] = row['total']
                result[indicator_id]['total_annual'] += row['total']
                
        return result
        
df_budget_plan_payroll()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
