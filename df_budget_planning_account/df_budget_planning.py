# -*- coding: utf-8 -*-
from osv import fields, osv
from tools.translate import _
from datetime import date

class df_budget_plan(osv.osv):
    _name = 'df.budget.plan'
    _inherit = 'df.budget.plan'
    
    def is_ind_associated_accounting_operation(self, cr, uid, plan, indicator_id, context=None):
        attr_search = [('indicator_id.id', '=', indicator_id)]
        # si el plan es para un centro de costo
        if plan.analytic_account_id.id:
            attr_search.append(('analytic_account_id.id', '=',
                                    plan.analytic_account_id.id))
        elif plan.partner_id.id: # si el plan es para un cliente/proveedor
            attr_search.append(('partner_id.id', '=',
                                    plan.partner_id.id))
        # falta ponerle el año del plan para filtrar los movimientos de ese año
        year = int(plan.year)
        year_first_day = date(year, 1, 1)
        year_last_day = date(year, 12, 31)
        attr_search.append(('date', '>=',year_first_day))
        attr_search.append(('date', '<=',year_last_day))

        details_lines_ids = self.pool.get('account.move.line').\
                                    search(cr, uid, attr_search)
        if details_lines_ids:
            return True
        return False
    
    def write(self, cr, uid, ids, values, context=None):
        if context is None:
            context = {}
        if not context.has_key("normal_flow"):
            if values.has_key('indicator_ids'):
                # validar que no se quiten indicadores del plan que esten relacionados a operaciones contables en el año del plan
                indicator_ids = values.get('indicator_ids')
                for plan_id in ids:
                    change_state = self.pool.get('df.budget.plan.historic.change.state').\
                                        search(cr,uid,[('plan_id','=',plan_id),\
                                                     ('state','=','approved')])
                    if change_state:
                        final_ind_ids = indicator_ids[0][2]
                        # buscar los indicadores usados en el plan antes de la modificacion
                        plan = self.browse(cr,uid,plan_id,context)
                        used_indicators = eval(plan.used_indicators)
                        # buscar de los usados los de tipo normal
                        normal_ind_used = self.pool.get('df.indicator').search(cr,uid,[('type','=','normal'),('id','in',used_indicators)])
                        deleted_ind = [ind for ind in normal_ind_used if final_ind_ids.count(ind) == 0]
                        if deleted_ind:
                            # de los eliminados ver cuales estan asociados a 
                            #operaciones contables
                            ind_associated = [ind for ind in deleted_ind if self.is_ind_associated_accounting_operation(cr, uid, plan, ind, context)]
                            if ind_associated:
                                # obtener los nombres de los indicadores
                                ind_names = self.pool.get('df.indicator').read(cr,uid,ind_associated,['name'])
                                ind_names_msg = ""
                                for ind_name in ind_names:
                                    ind_names_msg += "-"+ind_name['name']+"\n"
                                raise osv.except_osv(_('ATTENTION:'),_("You can not delete the following indicators of the plan, are being used in accounting operations related with the execution of plan:\n") +\
                                                                ind_names_msg)
            
        res = super(df_budget_plan, self).write(cr, uid, ids, values, context)
        return res

df_budget_plan()

class df_budget_plan_indicator(osv.osv):
    _name = 'df.budget.plan.indicator'
    _inherit = 'df.budget.plan.indicator'
    
    def onchange_update_total(self, cr, uid, ids, month, january, february, march, april, may, june, july,
                              august, september, october, november, december, total_annual, field, currency_id, context=None):
        plan_indicator = self.browse(cr, uid, ids)[0]
        indicator = plan_indicator.indicator_id
        # si el indicador tiene habilitado el control del presupuesto desde contabilidad
        if indicator.require_budget_planning_indicator:
            indicator_id = indicator.id
            months_aux = {"january" : january, 
                          "february" : february, 
                          "march" : march, 
                          "april" : april, 
                          "may" : may, 
                          "june" : june, 
                          "july" : july, 
                          "august" : august, 
                          "september" : september, 
                          "october" : october, 
                          "november" : november, 
                          "december" : december, 
                          'total_annual': total_annual}

            plan = plan_indicator.plan_id

            val = months_aux[month]
            data = {}
            if val < 0:
                data[month] = plan_indicator[month]
                return {'value': data, 'warning':{'title': 'Error',\
                                       'message':_("The value must be greater or equal to zero")}
                        }

            company_id = plan.company_id.id
            analytic_id = plan.analytic_account_id.id
            partner_id = plan.partner_id.id

            currency_name = ""
            if currency_id == plan.currency.id:
                currency_name = plan.currency.name
            elif currency_id == plan.additional_currency.id:
                currency_name = plan.additional_currency.name

            year = int(plan.year)

            objct = self.pool.get('df.budget.plan.accounting')
            # obtener el real de ejecucion para la compañia en el mes especificado [month]
            real_values_company = objct.get_real_values_to_plan(cr,uid,year,currency_id,company_id,indicators = [indicator_id], context=context)
            real_month_company = real_values_company[indicator_id][month]
            real_month_concept = 0
            if analytic_id:# el plan es para un centro de costo
                # obtener el real de ejecucion para el centro de costo
                real_values_analytic = objct.get_real_values_to_plan(cr,uid,year,currency_id,company_id,[indicator_id],analytic_id,partner_id,context)
                real_month_concept = real_values_analytic[indicator_id][month]
            elif partner_id:# el plan es para un cliente proveedor 
                real_values_partner = objct.get_real_values_to_plan(cr,uid,year,currency_id,company_id,[indicator_id],analytic_id,partner_id,context)
                real_month_concept = real_values_partner[indicator_id][month]
            else:
                real_month_concept = real_month_company
            if val < real_month_concept:
                data[month] = plan_indicator[month]
                return {'value': data, 
                        'warning':{'title': 'Error',\
                                   'message':_("The value must be greater or equal to the execution in this month for that budget concept, that is: %d %s") % (real_month_concept,currency_name)
                                   }
                        }

        res = super(df_budget_plan_indicator, self).onchange_update_total(cr, uid, ids, month, january, february, march, april, may, june, july,
                              august, september, october, november, december, total_annual, field, currency_id,context)
        return res
    
df_budget_plan_indicator()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

