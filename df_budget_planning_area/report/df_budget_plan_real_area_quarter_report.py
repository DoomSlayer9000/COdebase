# -*- coding: utf-8 -*-
import time
from report import report_sxw
from tools import float_round
from tools.translate import _
from df_budget_planning.df_constant import PLAN_LEVEL,PLAN_STATE,MEASURING_UNIT
from df_budget_planning_area.df_constant import QUARTER
from df_budget_planning_area.df_budget_planning_area import _get_budget_areas


class df_budget_plan_real_area_quarter_report(report_sxw.rml_parse):

    """
    Custom Parser for report that show plan, execution(Real) and deviation
    in one quarter of year for the indicators of budget plan.

    Deviation is: (Plan - Real).
    The execution come from one of the following areas:
    * Contracting
    * Sales
    * Purchase
    * Invoice
    * Finance
    * Payroll
    * Accounting.
    188.0,86.0,220.0,235.0

    """

    def _accumulated_plan(self, plan_ind, quarter):
        accumulated_plan = 0.0
        for item in QUARTER:
            qua = item[0]
            accumulated_plan += plan_ind[qua]
            if quarter == qua:
                break
        plan_ind['accumulated_plan'] = accumulated_plan
        return accumulated_plan

    def _accumulated_real(self, plan_ind, quarter):
        accumulated_real = 0.0
        for item in QUARTER:
            qua = item[0]
            accumulated_real += plan_ind['real_' + qua]
            if quarter == qua:
                break
        plan_ind['accumulated_real'] = accumulated_real
        return accumulated_real

    def _accumulated_percent(self, plan_ind):
        return plan_ind['accumulated_plan'] > 0 and float_round(plan_ind['accumulated_real'] * 100 / plan_ind['accumulated_plan'], 2) or 0.0

    def _get_desc_plan_measure(self, measure, context=None):
        """
        Get translation of description of measure unit of plan from list
        of tuples with the following structure:
        [('$', '$'), ('thousands', 'Thousands of $')].

        :param measure: Measure unit of plan. Position zero in the tuple.
                       e.g. thousands.
        :type measure: string

        :return: Translation of description of measure unit. Description is
                the position one in the tuple.
                e.g. Translation of: Thousands of $.
        :rtype: string

        """
        for t in MEASURING_UNIT:
            if t[0] == measure:
                return _(t[1])

    def _get_objects(self, form, context=None):
        """
        Get the list of dictionaries with the data to show in the report.

        The data are Plan, Execution(Real) and Deviation(Plan - Real) for the
        quarter of year.

        :param form: dictionary with data from the wizard with the following
                     structure: {'year': 2014,
                                 'area': 'df.budget.plan.accounting',
                                 ...}
        :type form: dictionary

        :return: In the dictionaries of the list come the following data:
                Indicator name, Plan, Execution(Real), Deviation(Plan - Real)
                for the quarter of year.
        :rtype: List of dictionaries

        """
        # push in the context area, year, is_base_currency
        context['year'] = form['year']
        context['area'] = form['area']
        context['currency_id_for_real'] = form['currency_id_for_real']
        if form['analytic_account_id']:  # is for cost center
            context['analytic_account_id'] = form['analytic_account_id']
        elif form['partner_id']:  # is for client/supplier
            context['partner_id'] = form['partner_id']
        context['company_id'] = form['company_id']
        # get the values for plan and real
        values = self.pool.get('df.budget.plan.indicator').read(self.cr, \
                                      self.uid, form['ids'], context=context)
        return values

    def _get_desc_area(self, area, context=None):
        """
        Get translation of description of the integration module of
        budget-related area from what to get execution of budget(Real).

        Get the area from a list of tuples with the following structure:
        [('df.budget.plan.invoice', 'Invoicing'),
         ('df.budget.plan.accounting', 'Accounting'), ...]

        :param area: Area from what to get execution of budget(Real). In the
                     before list is the position zero in each tuple.
                     e.g. df.budget.plan.accounting, is the same that name of
                     model of integration module.
        :type area: string

        :return: Translation of description of area. Description is the
                position one in the tuple.
                e.g. Translation of: Accounting.
        :rtype: string

        """
        areas = _get_budget_areas(self.cr, self.uid, context)
        for t in areas:
            if t[0] == area:
                return _(t[1])

    def _get_desc_quarter(self, quarter, context=None):
        """
        Get translation of name of quarter. The name of quarter come from a
        list of tuples with the following structure:
        [('first_quarter','1st Quarter'),('second_quarter','2nd Quarter'),...]

        :param quarter: Key value represent the quarter to get execution of
                       budget(Real). In the before list is the position zero in
                       each tuple. e.g.: first_quarter.
        :type quarter: string

        :return: Translation of name of quarter. Name of quarter is the
                position one in the tuple. Ex: Translation of: 1st Quarter.
        :rtype: string

        """
        for t in QUARTER:
            if t[0] == quarter:
                return _(t[1])

    def __init__(self, cr, uid, name, context):
        """
        Constructor of custom parser.

        Update localcontext dictionary to send utility functions to use in
        the report.

        """
        super(df_budget_plan_real_area_quarter_report, self).\
        __init__(cr, uid, name, context)
        self.localcontext.update({
            'time': time,
            '_get_desc_plan_measure': self._get_desc_plan_measure,
            '_get_objects': self._get_objects,
            '_get_desc_area': self._get_desc_area,
            '_get_desc_quarter': self._get_desc_quarter,
            '_accumulated_plan': self._accumulated_plan,
            '_accumulated_real': self._accumulated_real,
            '_accumulated_percent': self._accumulated_percent,
            'lang': context.get('lang'),
            'context': context,
        })

report_sxw.report_sxw('report.df.budget.plan.real.area.quarter.report', \
                      'df.budget.plan', 'addons/df_budget_planning_area/report/df_budget_plan_real_area_quarter_report.rml', parser=df_budget_plan_real_area_quarter_report, header='internal landscape')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
