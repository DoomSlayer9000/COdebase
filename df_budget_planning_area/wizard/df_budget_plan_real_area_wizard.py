# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
import time
from tools.translate import _
from df_budget_planning_area.df_constant import PERIOD,MONTH,QUARTER
from df_budget_planning_area.df_budget_planning_area import _get_budget_areas


class df_budget_plan_real_area_wizard(osv.osv_memory):

    """
    Wizard to launch and print Plan and Execution(Real) Reports.

    All reports show deviation(Plan - Real) of budget.
    To launch the followings reports:
    - Plan and Execution(Real) for all months of year
    - Plan and Execution(Real) for a month of year
    - Plan and Execution(Real) for a year
    - Plan and Execution(Real) for a quarter of year

    :param plan_id: Budget Plan to use in the report of Plan and
                   Execution(Real). Have value when a Plan is selected in the
                   tree view of budget plans and clic in the button 'Execution
                   of budget' of the tree or clic in the right lateral menu.
                   When the wizard is launch from left lateral menu 'Execution
                   of budget' the value of plan_id is None because is not
                   selected any Plan from the tree.
    :type plan_id: many2one(df.budget.plan)

    :param area: To select the area. Are the integration modules of
                 budget-related areas installed. Is the area from which will
                 get the real of execution.
                 Allowed values: [('df.budget.plan.contract','Contracting'),
                                  ('df.budget.plan.purchase','Purchases'),
                                  ('df.budget.plan.sales','Sales'),
                                  ('df.budget.plan.invoice','Invoicing'),
                                  ('df.budget.plan.finance','Finance'),
                                  ('df.budget.plan.accounting','Accounting')]
    :type area: selection

    :param year: Year to get Plan and Execution(Real) to show in the report.
                 If the wizard is launch from a button in the tree view or from
                 the right lateral menu after selected a Plan then this field
                 take the value from a plan selected else should be introduced
                 by the user.
    :type year: char

    :param currency: Currency to get Plan and Execution(Real) to show in the
                    report. If the wizard is launch from a button in the tree
                    view or from the right lateral menu after selected a Plan
                    then this field take the value from a plan selected else
                    should be introduced by the user.
    :type currency: many2one(res.currency)

    :param period: Period to show in the report.
                  Allowed values: [('a_month','A month'),
                                   ('all_months','All months'),
                                   ('a_quarter','A quarter'),
                                   ('annual','Annual')]
    :type period: selection

    :param month: Month to show in the report. This field is showing if
                 period is: A month.
                 Allowed values:
                        [('january','January'),('february','February'),
                         ('march','March'),('april','April'), ('may','May'),
                         ('june','June'), ('july','July'),('august','August'),
                         ('september','September'), ('october','October'),
                         ('november','November'), ('december','December')]
    :type month: selection

    :param quarter: Quarter of year to show in the report. This field is
                   showing if period is: A quarter.
                   Allowed values: [('first_quarter','1st Quarter'),
                                    ('second_quarter','2nd Quarter'),
                                    ('third_quarter','3er Quarter'),
                                    ('fourth_quarter','4th Quarter')]
    :type quarter: selection

    Related views:
      View:
        Name: df.budget.plan.real.area.wizard.form.view
        Type: form
        Redefines:
        Type redefinition:

    """

    _name = 'df.budget.plan.real.area.wizard'
    _description = 'Wizard to launch and print Execution Reports'

    def fields_view_get(self, cr, uid, view_id=None,  view_type='form',
                        context=None,  toolbar=False, submenu=False):
        """
        Overwrite fields_view_get method of BaseModel.

        To validate that the user select only one plan in Approved state before
        launch the wizard.

        Please see the description of the :py:meth:`~BaseModel.fields_view_get`

        """
        if context is None:
            context = {}
        res = super(df_budget_plan_real_area_wizard, self).\
                                        fields_view_get(cr, uid, view_id, \
                                            view_type, context, toolbar, False)
        if (context.get('active_model', '') == 'df.budget.plan'):
            ids = context['active_ids']
            if len(ids) > 1:
                raise osv.except_osv(_('ATTENTION:'),
                _('Please select only one plan in Approved state.'))
            elif len(ids) == 1:
                current = self.pool.get('df.budget.plan').browse(cr, uid, \
                                                               ids[0], context)
                if (current.state != 'approved'):
                    raise osv.except_osv(_('ATTENTION:'),\
                           _('Please select only one plan in Approved state.'))
        return res

    def _get_areas(self, cr, uid, context=None):
        """
        Get the integration modules of budget-related areas installed.

        :return: List of tuples with the following structure:
                [('df.budget.plan.accounting','Accounting'),...]
        :rtype: List of tuples

        """
        if context is None:
            context = {}
        areas = _get_budget_areas(cr, uid, context)
        return areas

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
        return obj_company.browse(cr, uid, company_id.id).currency_id.id

    def _get_default_plan(self, cr, uid, context):
        """
        Get default Budget Plan to use in the report of Plan and
        Execution(Real).

        Is the plan selected from the tree view if the wizard is launch from
        the tree view or from right lateral menu.

        :return: Id of Plan
        :rtype: integer

        """
        return context.get('active_id', False)

    def print_report_real_area(self, cr, uid, ids, context=None):
        """
        To launch Plan and Execution(Real) Reports.

        The report type to show is in dependence of period selected.

        :return: Dictionary that represent the action of report type that
                indicate the report to show. The dictionary have the following
                structure:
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
        plan_id = form_data.plan_id.id
        year = form_data.year
        currency_id = form_data.currency.id

        area = form_data.area
        #area = 'df.budget.plan.area'

        period = form_data.period
        month = form_data.month
        quarter = form_data.quarter
        report_name = 'df.budget.plan.real.area.report'
        if period == 'a_month':
            report_name = 'df.budget.plan.real.area.month.report'
        elif period == 'all_months':
            report_name = 'df.budget.plan.real.area.report'
        elif period == 'annual':
            report_name = 'df.budget.plan.real.area.annual.report'
        elif period == 'a_quarter':
            report_name = 'df.budget.plan.real.area.quarter.report'
        # area = 'df.budget.plan.area'

        analytic_account_id = None
        partner_id = None
        if not plan_id:  # the wizard is launch from Reports/Models/Execution of budget
            # build the criteria
            args = []
            args.append(('year', '=', year))
            args.append(('state', '=', 'approved'))
            user_company = self.pool.get('res.users').browse(cr, uid, uid).\
                                          company_id
            user_company_id = user_company.id
            args.append(('company_id', '=', user_company_id))
            args.append(('level', '=', 'general_budget_plan'))
            args.append(('currency', '=', currency_id))

            # search approved general budget plan for company
            plans = self.pool.get('df.budget.plan').search(cr, uid, args, \
                                          context=context)
            if len(plans) > 0:
                plan = self.pool.get('df.budget.plan').browse(cr, uid, \
                                                     plans[0], context=context)
            else:
                raise osv.except_osv(_('ATTENTION:'), _('No approved general '\
                                'budget plan for the company with this data.'))
        else:  # the wizard is launch from tree of plans
            plan = self.pool.get('df.budget.plan').browse(cr, uid, plan_id, \
                                          context=context)
            analytic_account_id = plan.analytic_account_id.id
            partner_id = plan.partner_id.id

        # plan_indicators_id for approved general budget plan for company
        arg_nature = []
        if area == 'df.budget.plan.payroll':
            arg_nature.append(('outcome', '=', True))
        elif area == 'df.budget.plan.purchase':
            arg_nature.append(('outcome', '=', True))
        elif area == 'df.budget.plan.sales':
            arg_nature.append(('income', '=', True))
        arg_ind = [('plan_id', '=', plan.id), \
                                        ('currency_id', '=', plan.currency.id)]
        if arg_nature:
            arg_ind.extend(arg_nature)
        ids = self.pool.get('df.budget.plan.indicator').search(cr, uid, \
                                                                       arg_ind)

        datas = {'form': {'ids': ids,
                          'year': plan.year,
                          'area': area,
                          'currency_id_for_real': plan.currency.id,
                          'budget_concept': plan.entity,
                          'currency_name': plan.currency.name,
                          'measuring_unit': plan.measuring_unit,
                          'month': month,
                          'quarter': quarter,
                          'analytic_account_id': analytic_account_id,
                          'partner_id': partner_id,
                          'company_id': plan.company_id.id,
                          }
        }
        res = {'type': 'ir.actions.report.xml',
               'report_name': report_name,
               'datas': datas,
        }
        return res

    _defaults = {
        'plan_id': lambda self, cr, uid, context: self.\
                                       _get_default_plan(cr, uid, context),
        'year': time.strftime('%Y'),
        'currency': lambda self, cr, uid, context: self.\
                                       _get_default_currency(cr, uid, context),
        'period': lambda * a: 'a_month',
    }

    _columns = {
            'plan_id': fields.many2one('df.budget.plan', 'Budget Plan'),
            'area': fields.selection(_get_areas, 'Area', required=True, \
                                      help='Area from which will get the real'\
                                      ' executed'),
            'year': fields.char('Year', size=4, required=True),
            'currency': fields.many2one('res.currency', 'Currency', \
                                      required=True),
            'period': fields.selection(PERIOD, 'Period', required=True, \
                                      help="Period to display in the report"),
            'month': fields.selection(MONTH, 'Month', \
                                      help="Month to display in the report"),
            'quarter': fields.selection(QUARTER, 'Quarter', \
                                      help="Quarter to display in the report"),
    }

df_budget_plan_real_area_wizard()
