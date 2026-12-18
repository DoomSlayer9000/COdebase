# -*- coding: utf-8 -*-
import time
from report import report_sxw
from tools.translate import _
from df_budget_planning.df_constant import MEASURING_UNIT


class df_budget_plan_real_projected_report(report_sxw.rml_parse):

    """
    Custom Parser for Budget Projection Report. This report show the
    following information: Execution(Real) of previous year, Plan actual year,
    Execution(Real) estimated of actual year and Plan of next year.

    The real estimated is calculated the following form:
    real until actual month / total of months until actual month * 12
    The execution(Real) come from accounting area.

    """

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

    def _get_total_annual_actual_year(self, cr, uid, ids, \
                                         plan_indicator_object, form, context):
        """
        Get the planning for the indicators in the plan of actual year for
        the currency come from the wizard. The values ​​are expressed in $.

        Besides get execution(Real) estimated for actual year.
        The real estimated is calculated the following form:
        real until actual month / total of months until actual month * 12
        The execution(Real) come from accounting area.

        :param ids: List of plan indicators ids.
        :type ids: List

        :param plan_indicator_object: plan indicator object
                                      (df.budget.plan.indicator).
        :type plan_indicator_object: object

        :param form: Dictionary with data from the wizard with the following
                     structure: {'year': 2014,
                                 'currency_id': 5,
                                 ...}
        :type form: Dictionary

        :return: Dictionary with the values of planning annual and real
                estimated for the indicators of budget plan.
                e.g.: {25: {'total_annual': 2500,
                               'real_estimated': 2600},
                       26: {'total_annual': 2800,
                               'real_estimated': 2900}
                      }.
        :rtype: dictionary

        """
        p_ind_ids_actual_year = plan_indicator_object.search(self.cr, \
                                 self.uid, [('plan_id', '=',\
                                 form['plan_actual_year']),\
                                 ('indicator_id', 'in', ids),\
                                 ('currency_id', '=', form['currency_id'])],\
                                 context=context)

        context['year'] = form['year']
        v_actual_year = plan_indicator_object.read(self.cr, self.uid, \
                                     p_ind_ids_actual_year, ['indicator_id',\
                                                             'measuring_unit',\
                                                             'total_annual',\
                                                             'real_estimated'],
                                                               context=context)
        dict_v_actual_year = {}
        for value in v_actual_year:
            measuring_unit = value['measuring_unit']
            ind_id = value['indicator_id'][0]
            total_annual = 0.00
            if measuring_unit == 'thousands':
                total_annual = value['total_annual'] * 1000
            elif measuring_unit == 'millions':
                total_annual = value['total_annual'] * 1000000
            else:
                total_annual = value['total_annual']
            real_estimated = value['real_estimated']
            dict_v_actual_year[ind_id] = {'total_annual': total_annual,
                                          'real_estimated': real_estimated}
        return dict_v_actual_year

    def _get_real_previus_year(self, cr, uid, ids, \
                                         plan_indicator_object, form, context):
        """
        Get the real execution for the indicators in the plan of previous
        year for the currency come from the wizard.

        The execution(Real) come from accounting area.

        :param ids: List of plan indicators ids.
        :type ids: List

        :param plan_indicator_object: plan indicator object
                                     (df.budget.plan.indicator).
        :type plan_indicator_object: object

        :param form: Dictionary with data from the wizard with the following
                    structure: {'previus_year': 2014,
                                'currency_id': 5,
                                ...}
        :type form: dictionary

        :return: Dictionary with the values of execution annual for the
                indicators of budget plan of previous year.
                The dictionary have the following structure:
                e.g.: {25: {'real_total_annual': 2600},
                     26: {'real_total_annual': 2800},
                          ...
                    }.
        :rtype: dictionary

        """
        p_previus_year = form['plan_previus_year']
        dict_v_previus_year = {}
        if p_previus_year:
            p_ind_ids_previus_year = plan_indicator_object.search(self.cr, \
                                 self.uid, [('plan_id', '=', \
                                 p_previus_year), ('indicator_id', 'in', ids),\
                                 ('currency_id', '=', form['currency_id'])],\
                                 context=context)
            context['year'] = form['previus_year']
            v_previus_year = plan_indicator_object.read(self.cr, self.uid,\
                                        p_ind_ids_previus_year, \
                                        ['indicator_id', 'real_total_annual'],\
                                        context=context)
            for value in v_previus_year:
                ind_id = value['indicator_id'][0]
                dict_v_previus_year[ind_id] = value['real_total_annual']
        return dict_v_previus_year

    def _get_total_annual_next_year(self, cr, uid, ids, \
                                         plan_indicator_object, form, context):
        """
        Get the planning for the indicators in the plan of next year for
        the currency come from the wizard. The values ​​are expressed in $.

        :param ids: List of plan indicators ids.
        :type ids: List

        :param plan_indicator_object: plan indicator object
                                     (df.budget.plan.indicator).
        :type plan_indicator_object: object

        :param form: Dictionary with data from the wizard with the following
                     structure: {'currency_id': 5,
                                 ...}
        :type form: dictionary

        :return: Dictionary with the values of planning annual for the
                indicators of budget plan of next year.
                The dictionary have the following structure:
                e.g.: {25: {'total_annual': 2600},
                       26: {'total_annual': 2800},
                          ...
                      }.
        :rtype: dictionary

        """

        p_next_year = form['plan_next_year']
        dict_v_next_year = {}
        if p_next_year:
            p_ind_ids_next_year = plan_indicator_object.search(self.cr, \
                                   self.uid, [('plan_id', '=', p_next_year),\
                                   ('indicator_id', 'in', ids),\
                                   ('currency_id', '=', form['currency_id'])],\
                                    context=context)
            v_next_year = plan_indicator_object.read(self.cr, self.uid, \
                                   p_ind_ids_next_year, ['indicator_id',\
                                                         'measuring_unit',\
                                                         'total_annual'],\
                                                               context=context)
            for value in v_next_year:
                measuring_unit = value['measuring_unit']
                ind_id = value['indicator_id'][0]
                if measuring_unit == 'thousands':
                    total_annual = value['total_annual'] * 1000
                elif measuring_unit == 'millions':
                    total_annual = value['total_annual'] * 1000000
                else:
                    total_annual = value['total_annual']
                dict_v_next_year[ind_id] = total_annual
        return dict_v_next_year

    def _get_objects(self, form, context=None):
        """
        Get the list of dictionaries with the data to show in the report.

        The data are: Execution(Real) of previous year, Plan actual year,
        Execution(Real) estimated of actual year and Plan of next year.

        :param form: Dictionary with data from the wizard with the following
                    structure: {'year': 2014,
                                'previous_year': 2013,
                                'indicator_ids': [23,24,25],
                                'currency_id': 5,
                                ...}
        :type form: dictionary

        :return: List of dictionaries with the values of Execution(Real) of
                previous year, Plan actual year, Execution(Real) estimated
                of actual year and Plan of next year.
                The dictionary have the following structure:
                Ex: [{'indicator_name': 'Develop',
                      'total_annual': 2600,
                      'real_estimated': 2800,
                      'real_previus_year': 2500,
                      'total_annual_next_year': 2900},
                       ...
                          ].
        :rtype: List of dictionaries

        """
        plan_indicator_object = self.pool.get('df.budget.plan.indicator')
        # indicator_ids
        ids = form['indicator_ids']
        indicator_obj = self.pool.get('df.indicator')
        indicators = indicator_obj.read(self.cr, self.uid, ids, ['name'], \
                                                               context=context)
        dict_indicators = dict([(ind['id'], ind['name']) for ind in \
                                                                   indicators])
        context['area'] = 'df.budget.plan.accounting'
        context['currency_id_for_real'] = form['currency_id']
        context['measuring_unit_for_real'] = form['measuring_unit']

        # get total_annual of approved general budget plan in actual year
        dict_v_actual_year = self._get_total_annual_actual_year(self.cr, \
                                     self.uid, ids, plan_indicator_object, \
                                                                 form, context)

        # get real of approved general budget plan of previus year
        dict_v_previus_year = self._get_real_previus_year(self.cr, self.uid, \
                                     ids, plan_indicator_object, form, context)

        # get total_annual of approved general budget plan in next year
        dict_v_next_year = self._get_total_annual_next_year(self.cr, self.uid,\
                                     ids, plan_indicator_object, form, context)
        values = []
        for ind_id in ids:
            value = {}
            value['indicator_name'] = dict_indicators[ind_id]
            if dict_v_actual_year.has_key(ind_id):
                value['total_annual'] = dict_v_actual_year[ind_id]\
                                                               ['total_annual']
                value['real_estimated'] = dict_v_actual_year[ind_id]\
                                                             ['real_estimated']
            else:
                value['total_annual'] = 0.00
                value['real_estimated'] = 0.00

            if dict_v_previus_year and dict_v_previus_year.has_key(ind_id):
                value['real_previus_year'] = dict_v_previus_year[ind_id]
            else:
                value['real_previus_year'] = 0.00

            if dict_v_next_year and dict_v_next_year.has_key(ind_id):
                value['total_annual_next_year'] = dict_v_next_year[ind_id]
            else:
                value['total_annual_next_year'] = 0.00
            values.append(value)

        return values

    def __init__(self, cr, uid, name, context):
        """
        Constructor of custom parser.

        Update localcontext dictionary to send utility functions to use in
        the report.

        """
        super(df_budget_plan_real_projected_report, self).\
        __init__(cr, uid, name, context)
        self.localcontext.update({
            'time': time,
            '_get_desc_plan_measure': self._get_desc_plan_measure,
            '_get_objects': self._get_objects,
            'lang': context.get('lang'),
            'context': context,
        })

report_sxw.report_sxw('report.df.budget.plan.real.projected.report', \
                      'df.budget.plan', 'addons/df_budget_planning_area/report/df_budget_plan_real_projected_report.rml', parser=df_budget_plan_real_projected_report,  header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
