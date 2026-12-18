# -*- coding: utf-8 -*-
from osv import fields, osv
from tools import float_round
import decimal_precision as dp
from df_budget_planning.df_constant import MONTH
from df_constant import MONTH_NUMBER
import time

"""
Dictionary for to store whats integration modules of budget-related areas \
are registered and installed.

Store the area and the function lambda for translation of name of area.

"""
BUDGET_AREAS_REGISTRY = {}


def register_areas(area, **args):
    """
    Function to be called from integration modules of budget-related areas to
    register when they are installed.

    Return the dictionary with the areas registered.

    :param area: Name of model for the integration of area, model that inherit
                 from df.budget.plan.area and overwrite
                 get_real_values_to_plan method.
    :type area: string

    :param **args: lambda function to translate the name of area, Example:
                  registry_func=lambda cr,uid, context=None:
                                  ('df.budget.plan.accounting',_('Accounting'))
    :type **args: lambda function

    :return: Dictionary with the following structure:
            {'df.budget.plan.accounting': lambda function}
    :rtype: dictionary

    """
    if not area in BUDGET_AREAS_REGISTRY:
        BUDGET_AREAS_REGISTRY[area] = args

    return BUDGET_AREAS_REGISTRY


def _get_budget_areas(cr, uid, context=None):
    """
    Get the integration modules of budget-related areas installed.

    :return: List of tuples with the following structure:
            [('df.budget.plan.accounting','Accounting'),...]
    :rtype: List of tuples

    """
    result = []
    for reg in BUDGET_AREAS_REGISTRY:
        fn = BUDGET_AREAS_REGISTRY[reg]['registry_func']
        data = fn(cr, uid, context=context)
        result.append(data)
    return result


class df_budget_plan_area(osv.osv_memory):
    """
    Class for to get the execution of budget(Real) of the indicators from
    an area.

    Areas are:
      * Contracting
      * Sales
      * Purchase
      * Invoice
      * Finance
      * Payroll
      * Accounting

    Modules that integrate this areas with Budget Planning have to inherit from
    this object and overwrite get_real_values_to_plan method.

    """
    _name = 'df.budget.plan.area'
    _description = 'Budget plan areas'

    def get_real_values_to_plan(self, cr, uid, year, currency_id, company_id, \
                                indicators=[], analytic_account_id=None, \
                                partner_id=None, context=None):
        """
        Get the execution of budget(Real) of the indicators from an area.

        Areas are:
          * Contracting
          * Sales
          * Purchase
          * Invoice
          * Finance
          * Payroll
          * Accounting

        Modules that integrate this areas with Budget Planning have to
        overwrite this method.

       :param year: The year to get the execution. It is required.
       :type year: integer

       :param currency_id: The currency id to get the execution.
                          It is required.
       :type currency_id: integer

       :param company_id: The company id to get the execution.
                          It is required.
       :type company_id: integer

       :param indicators: List of indicators id for which is to get the
                         execution. If is empty get the execution of all
                         indicators.
       :type indicators: List of integer

       :param analytic_account_id: Analytic account id to get the execution.
                                  It is optional.
                                  Default value: None
       :type analytic_account_id: integer

       :param partner: Partner id to get the execution. A partner is a customer
                      or provider. It is optional.
                      Default value: None
       :type partner: integer

       :return: Dictionary with the indicators id and amounts for months
                with the following structure:
                {'1':{'january':150, 'february' :300,....},
                 '2':{'january':300, 'february' :500,....}
                }
       :rtype: dictionary

        """

        if context is None:
            context = {}
        criteria = [('type', '=', 'normal')]
        if len(indicators) == 0:
            indicators = self.pool.get('df.indicator').\
                                      search(cr, uid, criteria)

        result = {}
        for indicator_id in indicators:
            result[indicator_id] = {'january': 0.00,
                                    'february': 0.00,
                                    'march': 0.00,
                                    'april': 0.00,
                                    'may': 0.00,
                                    'june': 0.00,
                                    'july': 0.00,
                                    'august': 0.00,
                                    'september': 0.00,
                                    'october': 0.00,
                                    'november': 0.00,
                                    'december': 0.00,
                                    'total_annual': 0.00}

        return result

df_budget_plan_area()


class df_budget_plan_indicator(osv.osv):

    """
    Class for inheritance of model df.budget.plan.indicator in module
    df_budget_planning_area.

    To add fields and functions related to execution(Real) of budget.

    Inheritances:
      Type of inheritance: Traditional
      Inherited model: df.budget.plan.indicator

    :param real_january: Execution(Real) of budget in january.
    :type real_january: function->float

    :param real_february: Execution(Real) of budget in february.
    :type real_february: function->float

    :param real_march: Execution(Real) of budget in march.
    :type real_march: function->float

    :param real_april: Execution(Real) of budget in april.
    :type real_april: function->float

    :param real_may: Execution(Real) of budget in may.
    :type real_may: function->float

    :param real_june: Execution(Real) of budget in june.
    :type real_june: function->float

    :param real_july: Execution(Real) of budget in july.
    :type real_july: function->float

    :param real_august: Execution(Real) of budget in august.
    :type real_august: function->float

    :param real_september: Execution(Real) of budget in september.
    :type real_september: function->float

    :param real_october: Execution(Real) of budget in october.
    :type real_october: function->float

    :param real_november: Execution(Real) of budget in november.
    :type real_november: function->float

    :param real_december: Execution(Real) of budget in december.
    :type real_december: function->float

    :param real_total_annual: Execution(Real) of budget in the year.
    :type real_total_annual: function->float

    :param real_estimated: Estimated execution(Real) of budget.
    :type real_estimated: function->float

    :param real_first_quarter: Execution(Real) of budget in first quarter
                              of year.
    :type real_first_quarter: function->float

    :param real_second_quarter: Execution(Real) of budget in second quarter
                              of year.
    :type real_second_quarter: function->float

    :param real_third_quarter: Execution(Real) of budget in third quarter
                              of year.
    :type real_third_quarter: function->float

    :param real_fourth_quarter: Execution(Real) of budget in fourth quarter
                              of year.
    :type real_fourth_quarter: function->float

    :param dev_january: Deviation of budget in january.
    :type dev_january: function->float

    :param dev_february: Deviation of budget in february.
    :type dev_february: function->float

    :param dev_march: Deviation of budget in march.
    :type dev_march: function->float

    :param dev_april: Deviation of budget in april.
    :type dev_april: function->float

    :param dev_may: Deviation of budget in may.
    :type dev_may: function->float

    :param dev_june: Deviation of budget in june.
    :type dev_june: function->float

    :param dev_july: Deviation of budget in july.
    :type dev_july: function->float

    :param dev_august: Deviation of budget in august.
    :type dev_august: function->float

    :param dev_september: Deviation of budget in september.
    :type dev_september: function->float

    :param dev_october: Deviation of budget in october.
    :type dev_october: function->float

    :param dev_november: Deviation of budget in november.
    :type dev_november: function->float

    :param dev_december: Deviation of budget in december.
    :type dev_december: function->float

    :param dev_total_annual: Deviation of budget in the year.
    :type dev_total_annual: function->float

    :param dev_first_quarter: Deviation of budget in first quarter of year.
    :type dev_first_quarter: function->float

    :param dev_second_quarter: Deviation of budget in second quarter of year.
    :type dev_second_quarter: function->float

    :param dev_third_quarter: Deviation of budget in third quarter of year.
    :type dev_third_quarter: function->float

    :param dev_fourth_quarter: Deviation of budget in fourth quarter of year.
    :type dev_fourth_quarter: function->float

    """
    _name = 'df.budget.plan.indicator'
    _inherit = 'df.budget.plan.indicator'

    def get_real_indicators(self, cr, uid, ids, context=None):
        """
        Get real of execution of indicators from one area.

        Calculate real by months,real by quarter, deviation(Plan - Real) and
        compliment percent.

        :param ids: List of ids of plan indicators object for which to get
                   the real of execution.
        :type ids: List of integers

        :return: Dictionary with real of execution, deviation and compliment
                percent for each plan indicator id.
                The structure is the following:
                {plan_ind_id: {'real_january': 234.00,
                               'real_february': 555.00, ...}
                }
        :rtype: dictionary

        """

        read_ids = self.read(cr, uid, ids, ['indicator_id', 'measuring_unit',
                                           'january', 'february', 'march',
                                           'april', 'may', 'june', 'july',
                                           'august', 'september', 'october',
                                           'november', 'december',
                                           'total_annual', 'first_quarter',
                                           'second_quarter', 'third_quarter',
                                           'fourth_quarter',
                                           'decimal_precision'],
                                           context=context)
        # get dict {id:indicator_id}
        list_ind_id = []
        dict_ind = {}
        for v in read_ids:
            ind_id = v['indicator_id'][0]
            list_ind_id.append(ind_id)
            dict_ind[v['id']] = {'indicator_id': v['indicator_id'][0],
                                'measuring_unit': v['measuring_unit'],
                                'decimal_precision': v['decimal_precision'],
                                'january': v['january'],
                                'february': v['february'],
                                'march': v['march'],
                                'april': v['april'],
                                'may': v['may'],
                                'june': v['june'],
                                'july': v['july'],
                                'august': v['august'],
                                'september': v['september'],
                                'october': v['october'],
                                'november': v['november'],
                                'december': v['december'],
                                'total_annual': v['total_annual'],
                                'first_quarter': v['first_quarter'],
                                'second_quarter': v['second_quarter'],
                                'third_quarter': v['third_quarter'],
                                'fourth_quarter': v['fourth_quarter']}

        # get normal indicators
        indicators = self.pool.get('df.indicator').browse(cr, uid, \
                                     list_ind_id, context=context)
        normal_ind_ids = [ind.id for ind in indicators if ind.type == 'normal']

        # get real of normal indicator

        area = context.get('area')
        #area = 'df.budget.plan.area'

        year = int(context.get('year'))
        if context.has_key('company_id'):
            company_id = context.get('company_id')
        else:
            company_id = self.pool.get('res.users').browse(cr, uid, uid).\
                                      company_id.id

        company = self.pool.get('res.company').browse(cr, uid, \
                                                      company_id, context)
        analytic_account_id = context.get('analytic_account_id', None)
        partner_id = context.get('partner_id', None)

        if context.has_key('currency_id_for_real'):
            currency_id = context.get('currency_id_for_real')
        else:
            currency_id = company.currency_id.id
        real_normal_ind = self.pool.get(area).\
                                get_real_values_to_plan(cr, uid, year, \
                                     currency_id, company_id, normal_ind_ids, \
                                     analytic_account_id=analytic_account_id, \
                                     partner_id=partner_id, context=context)

        # dict to contain all real values
        real = {}
        for ind_id in list_ind_id:
            real[ind_id] = dict.fromkeys(MONTH, 0.0)

        real.update(real_normal_ind)

        for ind_id in normal_ind_ids:
            self._consolidate_indicator(cr, uid, ind_id, real)

        res = {}

        for v in ids:
            ind_id = dict_ind[v]['indicator_id']
            if context.has_key('measuring_unit_for_real'):
                measuring_unit = context.get('measuring_unit_for_real')
            else:
                measuring_unit = dict_ind[v]['measuring_unit']
            if measuring_unit == '$':
                div = 1
            elif measuring_unit == 'thousands':
                div = 1000.00
            elif measuring_unit == 'millions':
                div = 1000000.00

            # aqui se obtiene la precision decimal, en versiones posteriores
            #debe ser en dependencia de la unidad de medida
            precision = dict_ind[v]['decimal_precision']

            # calculate the real by month
            self._calculate_real(v, ind_id, real, div, precision, res)

            # calculate real by quarter
            self._calculate_real_by_quarter(v, ind_id, real, div, \
                                                                precision, res)

            # calculate the estimating
            month = int(time.strftime('%m'))
            self._calculate_real_estimated(v, res, month, precision)

            # calculate the deviation
            self._calculate_deviation(v, dict_ind, res)

            # calculate compliment percent
            self._calculate_compliment_percent(v, dict_ind, res)

        return res

    def _consolidate_indicator(self, cr, uid, ind_id, real):
        """
        Recursive function for calculate the Execution(Real) of "View"
        type indicators.

        :param ind_id: Indicator id.
        :type ind_id: integer

        :param real: Dictionary with real of execution of indicators by months.
        :type real: Dictionary

        :return: Dictionary whith real of execution by months of one
                indicator. The structure is the following:
                {ind_id: {'january': 234.00,
                          'february': 555.00, ...}
                }
        :rtype: Dictionary

        """
        indicator_object = self.pool.get('df.indicator')
        parents_list = indicator_object.get_parents_of(cr, uid, ind_id)
        for parent in parents_list:
            for m in MONTH:
                real[parent][m] += real[ind_id][m]

    def _calculate_real(self, plan_ind_id, ind_id, real, div, dp, res):
        """
        Get and convert measuring_unit of plan the real of execution by
        months from dictionary result of query to area.

        :param plan_ind_id: Plan indicator id to get the real of execution.
        :type plan_ind_id: integer

        :param ind_id: Indicator id to get the real of execution.
        :type ind_id: integer

        :param real: Dictionary with real of execution for each
                     indicator id, result of query to area. The structure is
                     the following:
                     {ind_id: {'january': 234.00,
                               'february': 555.00, ...}
                      }.
        :type real: Dictionary

        :param div: Divisor for convert real to measuring_unit of plan.
        :type div: float

        :param dp: Decimal precision.
        :type dp: integer

        :param res: Dictionary with the result of execution by months of the
                   indicators. The structure is the following:
                   {plan_ind_id: {'real_january': 234.00,
                                  'real_february': 555.00, ...}
                   }.
        :type res: Dictionary

        """

        res[plan_ind_id] = {
            'real_january': float_round(real[ind_id]['january'] / div, dp),
            'real_february': float_round(real[ind_id]['february'] / div, dp),
            'real_march': float_round(real[ind_id]['march'] / div, dp),
            'real_april': float_round(real[ind_id]['april'] / div, dp),
            'real_may': float_round(real[ind_id]['may'] / div, dp),
            'real_june': float_round(real[ind_id]['june'] / div, dp),
            'real_july': float_round(real[ind_id]['july'] / div, dp),
            'real_august': float_round(real[ind_id]['august'] / div, dp),
            'real_september': float_round(real[ind_id]['september'] / div, dp),
            'real_october': float_round(real[ind_id]['october'] / div, dp),
            'real_november': float_round(real[ind_id]['november'] / div, dp),
            'real_december': float_round(real[ind_id]['december'] / div, dp),
            'real_total_annual': float_round(real[ind_id]['total_annual'] / div, dp),
        }

    def _calculate_real_by_quarter(self, plan_ind_id, ind_id, \
                                                           real, div, dp, res):
        """
        Calculate and convert to measuring_unit of plan the real of
        execution by quarter from dictionary result of query to area.

        :param plan_ind_id: Plan indicator id to get the real of execution.
        :type plan_ind_id: integer

        :param ind_id: Indicator id to get the real of execution.
        :type ind_id: integer

        :param real: Dictionary with real of execution for each
                     indicator id, result of query to area. The structure is
                     the following:
                     {ind_id: {'january': 234.00,
                               'february': 555.00, ...}
                      }.
        :type real: Dictionary

        :param div: Divisor for convert real to measuring_unit of plan.
        :type div: float

        :param dp: Decimal precision.
        :type dp: integer

        :param res: Dictionary with the result of calculate real of execution
                   by quarter. The structure is the following:
                   {plan_ind_id: {'real_first_quarter': 234.00,
                                  'real_second_quarter': 555.00,
                                  'real_third_quarter': 395.00,
                                  'real_fourth_quarter': 490.00,...}
                   }.
        :type res: Dictionary

        """

        v = plan_ind_id
        real_first_quarter = float_round((real[ind_id]['january'] + \
                  real[ind_id]['february'] + real[ind_id]['march']) / div, dp)
        real_second_quarter = float_round((real[ind_id]['april'] + \
                  real[ind_id]['may'] + real[ind_id]['june']) / div, dp)
        real_third_quarter = float_round((real[ind_id]['july'] + \
                real[ind_id]['august'] + real[ind_id]['september']) / div, dp)
        real_fourth_quarter = float_round((real[ind_id]['october'] + \
               real[ind_id]['november'] + real[ind_id]['december']) / div, dp)

        res[v]['real_first_quarter'] = real_first_quarter
        res[v]['real_second_quarter'] = real_second_quarter
        res[v]['real_third_quarter'] = real_third_quarter
        res[v]['real_fourth_quarter'] = real_fourth_quarter

    def _calculate_real_estimated(self, plan_ind_id, res, month, dp):
        """
        Calculate estimation of real of execution for actual year.

        The real estimated is calculated the following form:
        real until actual month / total of months until actual month * 12

        :param plan_ind_id: Plan indicator id to get the real of execution.
        :type plan_ind_id: integer

        :param res: Dictionary with the result of calculate real estimated
                    of execution for each plan indicator id. The structure is
                    the following:
                    {plan_ind_id: {'real_estimated': 234.00,...}
        :type res: Dictionary

        :param month: Actual month.
        :type month: string

        :param dp: Decimal precision.
        :type dp: integer

        """

        real_until_month = 0.00
        for index in range(1, month + 1):
            month_name = MONTH_NUMBER[index]
            key_real = 'real_' + month_name
            real_until_month += res[plan_ind_id][key_real]
        real_avg = real_until_month / month
        real_estimated = real_avg * 12
        res[plan_ind_id]['real_estimated'] = float_round(real_estimated, dp)

    def _calculate_deviation(self, plan_ind_id, dict_ind, res):
        """
        Calculate deviation of indicators. The Deviation is Plan - Real.

        :param plan_ind_id: Plan indicator id to get the deviation.
        :type plan_ind_id: integer

        :param dict_ind: Dictionary with plan of indicators.
        :type dict_ind: Dictionary

        :param res: Dictionary with the real of execution of plan indicators.
                   This dictionary include the deviation of indicators
                   result of calculate Plan - Real. The structure is
                   the following:
                   {plan_ind_id: {'dev_january': 185.00,
                                  'dev_first_quarter': 500.00,
                                  ...}
        :type res: Dictionary

        """

        v = plan_ind_id
        res[v]['dev_january'] = abs(dict_ind[v]['january'] - \
                                                res[v]['real_january'])
        res[v]['dev_february'] = abs(dict_ind[v]['february'] - \
                                                res[v]['real_february'])
        res[v]['dev_march'] = abs(dict_ind[v]['march'] - \
                                                res[v]['real_march'])
        res[v]['dev_april'] = abs(dict_ind[v]['april'] - \
                                                res[v]['real_april'])
        res[v]['dev_may'] = abs(dict_ind[v]['may'] - \
                                                res[v]['real_may'])
        res[v]['dev_june'] = abs(dict_ind[v]['june'] - \
                                                res[v]['real_june'])
        res[v]['dev_july'] = abs(dict_ind[v]['july'] - \
                                                res[v]['real_july'])
        res[v]['dev_august'] = abs(dict_ind[v]['august'] - \
                                                res[v]['real_august'])
        res[v]['dev_september'] = abs(dict_ind[v]['september'] - \
                                                res[v]['real_september'])
        res[v]['dev_october'] = abs(dict_ind[v]['october'] - \
                                                res[v]['real_october'])
        res[v]['dev_november'] = abs(dict_ind[v]['november'] - \
                                                res[v]['real_november'])
        res[v]['dev_december'] = abs(dict_ind[v]['december'] - \
                                                res[v]['real_december'])
        res[v]['dev_total_annual'] = abs(dict_ind[v]['total_annual'] - \
                                               res[v]['real_total_annual'])

        res[v]['dev_first_quarter'] = abs(dict_ind[v]['first_quarter'] - \
                                       res[v]['real_first_quarter'])
        res[v]['dev_second_quarter'] = abs(dict_ind[v]['second_quarter'] - \
                                        res[v]['real_second_quarter'])
        res[v]['dev_third_quarter'] = abs(dict_ind[v]['third_quarter'] - \
                                       res[v]['real_third_quarter'])
        res[v]['dev_fourth_quarter'] = abs(dict_ind[v]['fourth_quarter'] - \
                                        res[v]['real_fourth_quarter'])

    def _calculate_compliment_percent(self, plan_ind_id, dict_ind, res):
        """ Calculate compliemnt percent of plan execution. The compliment
        percent is: Real*100/Plan.
        Parameters:
          Parameter:
            Name: plan_ind_id
            Type: integer
            Purpose: Plan indicator id to get the deviation.
          Parameter:
            Name: dict_ind
            Type: Dictionary
            Purpose: Dictionary with plan of indicators.
          Parameter:
            Name: res
            Type: Dictionary
            Purpose: Dictionary with the real of execution of plan indicators.
                     This dictionary include the compliemnt percent of
                     indicators.
        """
        v = plan_ind_id
        res[v]['comp_january'] = dict_ind[v]['january'] > 0 and float_round(res[v]['real_january'] * 100 / dict_ind[v]['january'], 2) or 0.0
        res[v]['comp_february'] = dict_ind[v]['february'] > 0 and float_round(res[v]['real_february'] * 100 / dict_ind[v]['february'], 2) or 0.0
        res[v]['comp_march'] = dict_ind[v]['march'] > 0 and float_round(res[v]['real_march'] * 100 / dict_ind[v]['march'], 2) or 0.0
        res[v]['comp_april'] = dict_ind[v]['april'] > 0 and float_round(res[v]['real_april'] * 100 / dict_ind[v]['april'], 2) or 0.0
        res[v]['comp_may'] = dict_ind[v]['may'] > 0 and float_round(res[v]['real_may'] * 100 / dict_ind[v]['may'],2) or 0.0
        res[v]['comp_june'] = dict_ind[v]['june'] > 0 and float_round(res[v]['real_june'] * 100 / dict_ind[v]['june'], 2) or 0.0
        res[v]['comp_july'] = dict_ind[v]['july'] > 0 and float_round(res[v]['real_july'] * 100 / dict_ind[v]['july'], 2) or 0.0
        res[v]['comp_august'] = dict_ind[v]['august'] > 0 and float_round(res[v]['real_august'] * 100 / dict_ind[v]['august'], 2) or 0.0
        res[v]['comp_september'] = dict_ind[v]['september'] > 0 and float_round(res[v]['real_september'] * 100 / dict_ind[v]['september'], 2) or 0.0
        res[v]['comp_october'] = dict_ind[v]['october'] > 0 and float_round(res[v]['real_october'] * 100 / dict_ind[v]['october'], 2) or 0.0
        res[v]['comp_november'] = dict_ind[v]['november'] > 0 and float_round(res[v]['real_november'] * 100 / dict_ind[v]['november'], 2) or 0.0
        res[v]['comp_december'] = dict_ind[v]['december'] > 0 and float_round(res[v]['real_december'] * 100 / dict_ind[v]['december'], 2) or 0.0
        res[v]['comp_total_annual'] = dict_ind[v]['total_annual'] and float_round(res[v]['real_total_annual'] * 100 / dict_ind[v]['total_annual'], 2) or 0.0

        res[v]['comp_first_quarter'] = dict_ind[v]['first_quarter'] > 0 and float_round(res[v]['real_first_quarter'] * 100 / dict_ind[v]['first_quarter'], 2) or 0.0
        res[v]['comp_second_quarter'] = dict_ind[v]['second_quarter'] > 0 and float_round(res[v]['real_second_quarter'] * 100 / dict_ind[v]['second_quarter'], 2) or 0.0
        res[v]['comp_third_quarter'] = dict_ind[v]['third_quarter'] > 0 and float_round(res[v]['real_third_quarter'] * 100 / dict_ind[v]['third_quarter'], 2) or 0.0
        res[v]['comp_fourth_quarter'] = dict_ind[v]['fourth_quarter'] > 0 and float_round(res[v]['real_fourth_quarter'] * 100 / dict_ind[v]['fourth_quarter'], 2) or 0.0

    def _function_get_real(self, cr, uid, ids, field_name, arg, context=None):
        """
        Get the real of execution and deviation by months and by quarter
        of plan indicators.

        :param ids: List of id of plan indicators.
        :type ids: List of integers

        :param field_name: Name of field of function type that uses the
                          function to be calculated.
        :type field_name: char

        :param arg: Arguments send from the field to the function.
        :type arg: List

        :return: Dictionary with the identifiers(ids) of the plan
                indicators and for each one the real of execution and
                deviation. The structure is the following:
                {1: {'real_january': 555.00,
                     'real_february': 500.00
                     'real_first_quarter': 2000.00
                     'dev_january': 200.00,
                     'dev_first_quarter': 200.00,}
                2: ...}
        :rtype: dictionary

        """

        if context is None:
            context = {}
        res = {}
        if not len(ids):
            return {}
        else:
            if not context.get('area', False):
                for id_ind in ids:
                    res[id_ind] = {}
            else:
                res = self.get_real_indicators(cr, uid, ids, context)
        return res

    _columns = {
                'real_january': fields.function(_function_get_real, \
                           digits_compute=dp.get_precision('Budget Planning'),\
                      method=True, type='float', string='R.JAN', multi='real'),
                'real_february': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.FEB', multi='real'),
                'real_march': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.MAR', multi='real'),
                'real_april': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.APR', multi='real'),
                'real_may': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.MAY', multi='real'),
                'real_june': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.JUN', multi='real'),
                'real_july': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.JUL', multi='real'),
                'real_august': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.AUG', multi='real'),
                'real_september': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.SEP', multi='real'),
                'real_october': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.OCT', multi='real'),
                'real_november': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.NOV', multi='real'),
                'real_december': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                      method=True, type='float', string='R.DEC', multi='real'),
                'real_total_annual': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                   method=True, type='float', string='R.ANNUAL', multi='real'),
                'real_estimated': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='R.ESTIMATED', \
                          multi='real'),

                'real_first_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='R. 1st Quarter', \
                          multi='real'),
                'real_second_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='R. 2nd Quarter', \
                          multi='real'),
                'real_third_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='R. 3er Quarter', \
                          multi='real'),
                'real_fourth_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='R. 4th Quarter', \
                          multi='real'),

                'dev_january': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='D.JAN', \
                          multi='real'),
                'dev_february': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.FEB', \
                          multi='real'),
                'dev_march': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.MAR', \
                          multi='real'),
                'dev_april': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.APR', \
                          multi='real'),
                'dev_may': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.MAY', \
                          multi='real'),
                'dev_june': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.JUN', \
                          multi='real'),
                'dev_july': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='D.JUL', \
                          multi='real'),
                'dev_august': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.AUG', \
                          multi='real'),
                'dev_september': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.SEP', \
                          multi='real'),
                'dev_october': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.OCT', \
                          multi='real'),
                'dev_november': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.NOV', \
                          multi='real'),
                'dev_december': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.DEC', \
                          multi='real'),
                'dev_total_annual': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          method=True, type='float', string='D.ANNUAL', \
                          multi='real'),

                'dev_first_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='D. 1st Quarter', \
                          multi='real'),
                'dev_second_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='D. 2nd Quarter', \
                          multi='real'),
                'dev_third_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='D. 3er Quarter', \
                          multi='real'),
                'dev_fourth_quarter': fields.function(_function_get_real, \
                          digits_compute=dp.get_precision('Budget Planning'),\
                          method=True, type='float', string='D. 4th Quarter', \
                          multi='real'),

                'comp_january': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. JAN', \
                          multi='real'),
                'comp_february': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. FEB', \
                          multi='real'),
                'comp_march': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. MAR', \
                          multi='real'),
                'comp_april': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. APR', \
                          multi='real'),
                'comp_may': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. MAY', \
                          multi='real'),
                'comp_june': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. JUN', \
                          multi='real'),
                'comp_july': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. JUL', \
                          multi='real'),
                'comp_august': fields.function(_function_get_real, \
                          method=True, type='float', string='% Comp. AUG', \
                          multi='real'),
                'comp_september': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. SEP', multi='real'),
                'comp_october': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. OCT', multi='real'),
                'comp_november': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. NOV', multi='real'),
                'comp_december': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. DEC', multi='real'),
                'comp_total_annual': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. ANNUAL', multi='real'),

                'comp_first_quarter': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. 1st Quarter', multi='real'),
                'comp_second_quarter': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. 2nd Quarter', multi='real'),
                'comp_third_quarter': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. 3er Quarter', multi='real'),
                'comp_fourth_quarter': fields.function(_function_get_real, \
                          method=True, type='float', \
                          string='% Comp. 4th Quarter', multi='real'),
    }

df_budget_plan_indicator()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
