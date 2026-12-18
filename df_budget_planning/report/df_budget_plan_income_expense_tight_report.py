# -*- coding: utf-8 -*-

import time
from report import report_sxw
from tools.translate import _
from df_budget_planning.df_constant import PLAN_LEVEL, PLAN_STATE, \
                                                        MEASURING_UNIT, MONTH


class df_budget_plan_income_expense_tight_report(report_sxw.rml_parse):

    """
    Class to parse and configurate a income-expense report.
    """

    def _get_title(self, level, context=None):

        """
        Create a title of report from string of plan level associated
        in PLAN_LEVEL constant.

        :param level: Level key of plan.
        :type level: string

        :return: String of title from plan level associated in PLAN_LEVEL
                 constant For example:'Tight Budget Plan'.
        :rtype: string

        """
        for t in PLAN_LEVEL:
            if t[0] == level:
                level = t[1]
        msg = 'Tight ' + level
        return _(msg)

    def _get_desc_plan_state(self, state, context=None):

        """
        Find and Get the string of plan state associated
        in PLAN_STATE constant.

        :param state: State key of plan.
        :type state: string

        :return: String of plan state associated in PLAN_STATE constant
                 For example:'Model'.
        :rtype: string

        """
        for t in PLAN_STATE:
            if t[0] == state:
                return _(t[1])

    def _get_desc_plan_measure(self, measure, context=None):

        """
        Find and Get the string of plan measure unit associated
        in MEASURING_UNIT constant.

        :param measure: Measure unit key of plan.
        :type measure: string

        :return: String of plan measure unit associated in MEASURING_UNIT
                constant.
        :rtype: string

        """
        for t in MEASURING_UNIT:
            if t[0] == measure:
                return _(t[1])

    def _get_income_expense_data(self, cr, uid, ids):
        plan_ind_object = self.pool.get('df.budget.plan.indicator')
        data = {}
        for plan_id in ids:
            data[plan_id] = {}
            data[plan_id]['income'] = {}
            data[plan_id]['outcome'] = {}
            ind_ids = plan_ind_object.search(cr, uid, [('plan_id.id', '=', plan_id), ('level', '=', '1')])
            indicators = plan_ind_object.browse(cr, uid, ind_ids)
            for indicator in indicators:
                nature = indicator.income == True and 'income' or 'outcome'
                currency_name = indicator.currency_id.name
                if not data[plan_id][nature].get(currency_name,False):
                    data[plan_id][nature][currency_name] = dict.fromkeys(MONTH, 0.0)
                for month in MONTH:
                    value = indicator[month]
                    data[plan_id][nature][currency_name][month] = data[plan_id][nature][currency_name][month] + value
        return data

    def __init__(self, cr, uid, name, context):
        """
        Constructor of parser class.
        """
        super(df_budget_plan_income_expense_tight_report, self).\
        __init__(cr, uid, name, context)
        active_ids = context.get('active_ids')
        data = self._get_income_expense_data(cr, uid, active_ids)
        self.localcontext.update({
             'time': time,
             '_get_title': self._get_title,
             '_get_desc_plan_state': self._get_desc_plan_state,
             '_get_desc_plan_measure': self._get_desc_plan_measure,
             'budget': data,
             'lang': context.get('lang'),
             'context': context,
        })

report_sxw.report_sxw('report.df.budget.plan.income.expense.tight.report',
                      'df.budget.plan',
                      'addons/df_budget_planning/report/df_budget_plan_income_'\
                      'expense_tight_report.rml',
                      parser=df_budget_plan_income_expense_tight_report, \
                      header='internal landscape')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
