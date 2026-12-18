# -*- coding: utf-8 -*-

from osv import osv,fields
from tools.translate import _
import time


class df_budget_plan_real_projected_wizard(osv.osv_memory):

    """
    Wizard to launch Budget Projection Report.

    This report present for all indicators used in the budget planning the
    following information for a currency:
    * Execution(Real) of previous year
    * Plan actual year
    * Execution(Real) estimated of actual year
    * Plan of next year

    The real estimated is calculated from the following form:
    real until actual month / total of months until actual month * 12

    The execution(Real) come from accounting area.
    In this wizard is selected the currency.

    :param currency: Currency that is used for search information to show in
                    Budget Projection Report.
    :type currency: many2one(res.currency)

    Related views:
      View:
        Name: df.budget.plan.real.projected.wizard.form.view
        Type: form
        Redefines:
        Type redefinition:

    """

    _name = 'df.budget.plan.real.projected.wizard'
    _description = 'Wizard Budget Projection Report'

    def _get_default_currency(self, cr, uid, context):
        """
        Get default value for field currency.

        Is the configured currency for the company of user sign in.

        :return: Id of currency
        :rtype: integer

        """
        obj_company = self.pool.get('res.company')
        obj_user = self.pool.get('res.users')
        company_id = obj_user.browse(cr, uid, uid).company_id
        return obj_company.browse(cr, uid, company_id._id).currency_id._id

    def print_report_plan_real_projected(self, cr, uid, ids, context=None):
        """
        To launch Budget Projection Report.

        This method search approved general budget plan for company in the
        actual year, approved general budget plan for company in the previus
        year and approved general budget plan for company in the next year.
        This information and other is send to the custom parser for Budget
        Projection Report in the datas dictionary.

        :return: Dictionary that represent the action of report type that
                indicate the report to show. The dictionary have the
                following structure:
                {'type': 'ir.actions.report.xml',
                 'report_name': report_name,
                 'datas': {...},
                }
        :rtype: Dictionary

        """
        if context is None:
            context = {}
        # get the data from form
        form_data = self.browse(cr, uid, ids[0], context)
        year = time.strftime('%Y')
        currency_id = form_data.currency.id
        currency_name = form_data.currency.name
        user_company = self.pool.get('res.users').browse(cr, uid, uid).\
                                      company_id
        company_id = user_company.id
        company_name = user_company.name

        # build the criteria
        args = []
        args.append(('year', '=', year))
        args.append(('state', '=', 'approved'))
        args.append(('company_id', '=', company_id))
        args.append(('level', '=', 'general_budget_plan'))
        args.append(('currency', '=', currency_id))

        # search approved general budget plan for company in the actual year
        plans = self.pool.get('df.budget.plan').search(cr, uid, args, \
                                      context=context)
        if len(plans) == 0:
            raise osv.except_osv(_('ATTENTION:'), _('No approved general '\
                                      'budget plan for the company in actual '\
                                      'year and this currency'))
        else:
            plan_actual_year = plans[0]
        # search approved general budget plan for company in the previus year
        previus_year = int(year) - 1
        args[0] = ('year', '=', previus_year)
        plans = self.pool.get('df.budget.plan').search(cr, uid, args, \
                                      context=context)
        plan_prev_year = plans[0] if len(plans) > 0 else None

        # search approved general budget plan for company in the next year
        next_year = int(year) + 1
        args[0] = ('year', '=', next_year)
        args[1] = ('state', '=', 'approved')
        plans = self.pool.get('df.budget.plan').search(cr, uid, args, \
                                      context=context)
        if len(plans) == 0:
            args[1] = ('state', '=', 'displayed')
            plans = self.pool.get('df.budget.plan').search(cr, uid, args, \
                                      context=context)
        plan_next_year = plans[0] if len(plans) > 0 else None

        # get all active indicators
        indicator_obj = self.pool.get('df.indicator')
        indicator_ids = indicator_obj.search(cr, uid, [('active', '=', True)],\
                                          order='parent_left', context=context)

        # aqui se obtiene la precision decimal, en versiones posteriores
        #debe ser en dependencia de la unidad de medida
        precision = self.pool.get('decimal.precision').\
                                      precision_get(cr, uid, 'Budget Planning')

        datas = {'form': {
                          'year': year,
                          'previus_year': previus_year,
                          'next_year': next_year,
                          'budget_concept': company_name,
                          'company_id': company_id,
                          'currency_name': currency_name,
                          'currency_id': currency_id,
                          'indicator_ids': indicator_ids,
                          'measuring_unit': '$',
                          'plan_actual_year': plan_actual_year,
                          'plan_previus_year': plan_prev_year,
                          'plan_next_year': plan_next_year,
                          'dp': precision
                          }
        }
        res = {'type': 'ir.actions.report.xml',
               'report_name': 'df.budget.plan.real.projected.report',
               'datas': datas,
        }
        return res

    _defaults = {
        'currency': lambda self, cr, uid, context: self.\
                                       _get_default_currency(cr, uid, context),
    }

    _columns = {
            'currency': fields.many2one('res.currency', 'Currency', \
                                      required=True)
    }

df_budget_plan_real_projected_wizard()
