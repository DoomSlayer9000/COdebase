# -*- coding: utf-8 -*-

import time
from report import report_sxw
from tools.translate import _

from df_budget_planning.df_constant import PLAN_LEVEL
from df_budget_planning.df_constant import PLAN_STATE
from df_budget_planning.df_constant import MEASURING_UNIT


class df_budget_plan_disaggregated_by_quarter_report(report_sxw.rml_parse):

    """
    Class to parse and configurate a income-expense report.
    """

    def _get_title(self, level, context=None):

        """
        Create a title of report from string of plan level associated
        in PLAN_LEVEL constant.

        :param level: Level key of plan.
        :type level: list

        :return: String of title from plan level associated in PLAN_LEVEL
                 constant For example:'Budget Plan disaggregated by quarter'.
        :rtype: string

        """
        for t in PLAN_LEVEL:
            if t[0] == level:
                level = t[1]
        msg = level + ' disaggregated by quarter'
        return _(msg)

    def _get_desc_plan_state(self, state, context=None):

        """
        Find and Get the string of plan state associated in PLAN_STATE constant.

        :param state: State key of plan.
        :type state: string

        :return: String of plan state associated in PLAN_STATE constant For
                 example:'Model'.
        :rtype: string

        """
        for t in PLAN_STATE:
            if t[0] == state:
                return _(t[1])

    def _get_desc_plan_measure(self, measure, context=None):

        """
        Find and Get the string of plan measure unit associated in
        MEASURING_UNIT constant.

        :param measure: Measure unit key of plan.
        :type measure: string

        :return: String of plan measure unit associated in MEASURING_UNIT
                 constant For example:'thousands'.
        :rtype: string

        """
        for t in MEASURING_UNIT:
            if t[0] == measure:
                return _(t[1])

    def __init__(self, cr, uid, name, context):

        """
        Constructor of parser class.

        :param name: Name of class.
        :type name: string

        """
        super(df_budget_plan_disaggregated_by_quarter_report, self).\
        __init__(cr, uid, name, context)

        self.localcontext.update({
             'time': time,
             '_get_title': self._get_title,
             '_get_desc_plan_state': self._get_desc_plan_state,
             '_get_desc_plan_measure': self._get_desc_plan_measure,
             'lang': context.get('lang'),
             'context': context,
        })

report_sxw.report_sxw('report.df.budget.plan.disaggregated.by.quarter.report',
                       'df.budget.plan',
                       'addons/df_budget_planning/report/df_budget_plan_'\
                       'disaggregated_by_quarter_report.rml',
                       parser=df_budget_plan_disaggregated_by_quarter_report,\
                       header='internal landscape')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
