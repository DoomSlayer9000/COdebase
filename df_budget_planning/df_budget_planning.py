# -*- coding: utf-8 -*-
import re
from osv import fields, osv
import decimal_precision as dp
from tools.translate import _
import time, netsvc
from df_constant import PERIOD, PLAN_LEVEL, PLAN_STATE, MONTH, MEASURING_UNIT
from random import random


class df_budget_plan(osv.osv):
    """
    Class intended to describe the information that characterizes Budget Plans
    in the processes for budget management.

    :param currency: Currency of budget plan.
                 Allowed values: res.currency object
    :type currency: many2one (res.currency)

    :param company_id: Company for the plan, is always the company of user who
                       is logged.
                 Allowed values: res.company object
    :type company_id: many2one (res.company)

    :param partner_id: Select whether the plan is for a customer or a supplier.
                 Allowed values: res.partner object
    :type partner_id: many2one (res.partner)

    :param analytic_account_id: Select whether the plan is for a cost 
                        center, are analytic accounts representing 
                        departments, projects or other structures 
                        within the company.
                 Allowed values: account.analytic.account object
    :type analytic_account_id: many2one (account.analytic.account)

    :param tight: A tight plan only has generic indicators and no tight can
                  have all indicators.
                Allowed values: True or False
    :type tight: boolean

    :param period: Monthly: budget is planned by indicators in each of the
                   months of the year. Annual: The budget is planned annually.
                Allowed values: [('monthly', 'Monthly'), ('annual', 'Annual')]
    :type period: selection

    :param measuring_unit: Measuring unit in which the budget says.
                Allowed values: [('$', '$'), ('thousands', 'Thousands of $')
                       ('millions', 'Millions of $')]
    :type measuring_unit: selection

    :param code: Code that identifies the plan, must be unique and supports a
                 alphanumeric character string.
                Allowed values: char (alphanumeric character string)
    :type code: char

    :param year: Year of budget plan.
                Allowed values: string to represent a valid year
    :type year: char

    :param state: States of budget plan.
                Allowed values: [('model', 'Model'), ('draft', 'Draft'), 
                      ('displayed', 'Displayed'), ('approved', 'Approved'),
                      ('rejected', 'Rejected')]
    :type state: selection

    :param description: Description of budget plan.
                Allowed values: Any text
    :type description: text

    :param bunched: Indicates whether the plan has grouped
                        the sons plans. When sons plans are grouped
                        the budget of plan is formed by the 
                        summation of the sons plans.
                Allowed values: True or False
    :type bunched: boolean

    :param disaggregate: In an disaggregated plan begins to be 
                        budgeted for the first level indicators, 
                        whose budget is disaggregated in the last
                        level indicators. In an not disaggregated 
                        the budget of last level indicators 
                        consolidates or group at higher levels, is 
                        the reverse process
                Allowed values: True or False
    :type disaggregate: boolean

    :param level: Type: Budget Plan or General Budget Plan.
                Allowed values: [('budget_plan', 'Budget Plan'),
                        ('general_budget_plan', 'General Budget Plan')]
    :type level: selection

    :param parent_ids: Parent Plans.
                Allowed values: list of df.budget.plan
    :type parent_ids: many2many (df.budget.plan)

    :param child_ids: Child plans.
                Allowed values: list of df.budget.plan
    :type child_ids: many2many (df.budget.plan)

    :param historic_plan_ids: Historics Plans.
                Allowed values: list of df.budget.plan.historic.rejected
    :type historic_plan_ids: one2many (df.budget.plan.historic.rejected)

    :param plan_indicator_ids: Indicators to be planed.
                Allowed values: list of df.budget.plan.indicator
    :type plan_indicator_ids:  one2many (df.budget.plan.indicator)

    :param historic_change_state_ids: Historic of changes of state.
                Allowed values: list of df.budget.plan.historic.change.state
    :type historic_change_state_ids: one2many (df.budget.plan.historic.change.state)

    :param indicator_ids: Indicators.
                Allowed values: list of df.indicator
    :type indicator_ids: many2many (df.indicator)

    :param entity: Budget concept: Company, cost center or client / supplier
                   that owns the budget.
                Allowed values:
    :type entity: function.char (_function_get_name_entity)

    :param domain_plans: Determine the ids of plans cant be grouped in this entity.
                Allowed values:
    :type domain_plans: function.char

    :param indicator_id: Indicator to filter.
                Allowed values:
    :type indicator_id: function.many2one (df.indicator)

    :param used_indicators: Indicator used in plan.
                Allowed values:
    :type used_indicators: function.char

    :param decimal_precision: Decimal precision.
                Allowed values:
    :type decimal_precision: function.integer

    Restrictions:
      Data base:
        unique(code):Restriction to validate the code must be unique.

    Related views:
      View:
        Name: df.budget.plan.tree.view
        Type: tree
        Redefines:
        Type redefinition:
      View:
        Name: df.budget.plan.form.view
        Type: form
        Redefines:
        Type redefinition:
      View:
        Name: df.budget.plan.search.view
        Type: search
        Redefines:
        Type redefinition:

    Workflow: Workflow to represent the planification proces:
         the start state is: model, this state is used to configure 
         the general data of plan, after that the plan pass to draft state,
         this state is used to set the indicator planification numbers, after that
         the plan pass to displayed state, in this state the plan is evaluated for
         the superior level and pass to approved if data is correct or rejected
         if data is wrong.
    """
    # View function
    def onchange_year_valid(self, cr, uid, ids, year, context=None):
        """
        Change the year of plan.

        :param ids: Ids list of planes for change year.
        :type ids: list

        :param year: New value of year field in plan.
        :type year: string

        :return: Dictionary where the ‘value’ key  contains a dictionary of
                 the new values for the plan.
                 For example:{'value': {'child_ids': None}}
        :rtype: dictionary

        :raise Exceptions:
                            * if the year is not valid, only supports 4-digit numbers.
                            * if the year should be equal to the parent plans.

        """
        if not re.match("^[0-9]+$", year) or len(year) != 4:
            raise osv.except_osv(_('ATTENTION:'),\
                     _('The year is not valid, only supports 4-digit '\
                       'numbers. Ex. %d, %d.') % (2000, 2004))

        if len(ids):
            plan = self.browse(cr, uid, ids[0])
            if plan.parent_ids:
                return {'warning': {'title': _('ATTENTION'),\
                      'message': _("Can not change the year because must be "\
                                 "equal to the plans that include to this.")},\
                      'value': {'year': plan.year}}

            super(df_budget_plan, self).write(cr, uid, ids,\
                             {'bunched': False, 'child_ids': [(6, False, [])]})

        return {'value': {'child_ids': None}}

    def onchange_currency_valid(self, cr, uid, ids, currency, context=None):
        """
        Change the currency the plan.

        :param ids: Ids list of planes for change currency.
        :type ids: list

        :param currency:  New value of id for currency field in plan.
        :type currency: integer

        :return: Dictionary where the ‘value’ key contains a dictionary of the
                 new values for the plan.
                 For example:{'value': {'child_ids': None}}
        :rtype: dictionary

        :raise Exceptions:
                            * if the currency should be equal to the parent plans.

        """

        if len(ids):
            plan = self.browse(cr, uid, ids[0])
            if plan.parent_ids:
                return {'warning': {'title': _('ATTENTION'),\
                                   'message': _("Can not change the currency "\
                                               "because must be equal to the "\
                                              "plans that include to this.")},\
                        'value': {'currency': plan.currency.id}}

            super(df_budget_plan, self).write(cr, uid, ids,\
                               {'bunched': False,
                                'child_ids': [(6, False, [])]})

        return {'value': {'child_ids': None}}

    def onchange_tight_valid(self, cr, uid, ids, tight, disaggregate, \
                                                                 context=None):
        """
        Change the tight value of the plan.

        :param ids: Ids list of planes for change tight.
        :type ids: list

        :param tight: New value of tight field in plan.
        :type tight: string

        :param disaggregate: The disaggregate attribute value in the plan.
        :type disaggregate: string

        :return: Dictionary where the ‘value’ key contains a dictionary of
                 the new values for the plan.
                 For example:{'value': {'indicator_ids': None,
                              'disaggregate': False }}
        :rtype: dictionary

        :raise Exceptions:
                        * if the tight should be equal to the parent plans.

        """

        if len(ids):
            plan = self.browse(cr, uid, ids[0])
            if plan.parent_ids:
                return {'warning': {'title': _('ATTENTION'),\
                                   'message': _("Can not change the tight "\
                                               "field value because must be"\
                                               " equal to the plans that "\
                                               "include to this.")},\
                        'value': {'tight': plan.tight}}

            grn_crd = [(6, False, [])]

            delete_indicators = []

            for plan_indicador in plan.plan_indicator_ids:
                delete_indicators.append([2, plan_indicador._id, False])

            super(df_budget_plan, self).write(cr, uid, ids,\
                                              {'bunched': False,\
                                               'child_ids': grn_crd,\
                                               'indicator_ids': grn_crd,\
                                      'plan_indicator_ids': delete_indicators})

            return {'value': {'child_ids': None,
                             'indicator_ids': None,
                             'plan_indicator_ids': None,
                             'disaggregate': False if \
                                   (tight and disaggregate) else disaggregate}}
        else:
            return {'value': {'indicator_ids': None,
                              'disaggregate': False if \
                                  (tight and disaggregate) else disaggregate}}

    def onchange_period_valid(self, cr, uid, ids, period, context=None):
        """
        Change the period value of the plan.

        :param ids: Ids list of planes for change period.
        :type ids: list

        :param period: New value of period field in plan.
        :type period: string

        :return: Dictionary where the ‘value’ key contains a dictionary of the
                 new values for the plan. For example:{'value': {'child_ids': None}}
        :rtype: dictionary

        :raise Exceptions:
                        * if the period should be equal to the parent plans.

        """

        if len(ids):
            plan = self.browse(cr, uid, ids[0])
            if plan.parent_ids:
                return {'warning': {'title': _('ATTENTION'),\
                                   'message': _('Can not change the period '\
                                              'because must be equal to the '\
                                              'plans that include to this.')},\
                        'value': {'period': plan.period}}

            reset_indicators = []

            for plan_indicador in plan.plan_indicator_ids:
                reset_indicators.append([1, plan_indicador._id, {
                                            "january":0,
                                            "february":0,
                                            "march":0,
                                            "april":0,
                                            "may":0,
                                            "june":0,
                                            "july":0,
                                            "august":0,
                                            "september":0,
                                            "october":0,
                                            "november":0,
                                            "december":0,
                                            "total_annual":0
                                            }])

            super(df_budget_plan, self).write(cr, uid, ids,\
                                      {'bunched': False,\
                                       'child_ids': [(6, False, [])],\
                                       'plan_indicator_ids': reset_indicators})

            return {'value': {'child_ids': None}}

    def bunched(self, cr, uid, ids, context=None):
        """
        Group children plans in this plan.

        :param ids: Ids list of plans that will be grouped.
        :type ids: list

        :param period: New value of period field in plan.
        :type period: string

        :return: None
        :rtype: None

        :raise Exceptions:
                        * if try to group plans in estate diferent to approved.
                        * if the parent plan is not right disaggregate.

        """
        parent_plan = self.browse(cr, uid, ids[0], context)
        valid_childs = []
        for child in parent_plan.child_ids:
            if child.state != 'approved':
                raise osv.except_osv(_('ATTENTION:'),\
                _("Only can group plans in estate approved."))
            elif child.partner_id._id == None:
                valid_childs.append(child)
        indicator_result = {}
        plan_indicators_ids_dic = {}
        indicator_flags = {}
        parent_indicators = parent_plan.plan_indicator_ids
        for indicator in parent_indicators:
            indicator_result[indicator.indicator_id._id] = {
                                 "january": indicator.january,
                                 "february": indicator.february,
                                 "march": indicator.march,
                                 "april": indicator.april,
                                 "may": indicator.may,
                                 "june": indicator.june,
                                 "july": indicator.july,
                                 "august": indicator.august,
                                 "september": indicator.september,
                                 "october": indicator.october,
                                 "november": indicator.november,
                                 "december": indicator.december,
                                 "total_annual": indicator.total_annual
                                 }

            indicator_flags[indicator.indicator_id._id] = False
            plan_indicators_ids_dic[indicator.indicator_id._id] = indicator._id

        for child in valid_childs:
            for child_indicators in child.plan_indicator_ids:
                id_key_indicator = child_indicators.indicator_id._id
                if indicator_flags.has_key(id_key_indicator):
                    if not indicator_flags[id_key_indicator]:
                        for m in MONTH:
                            indicator_result[id_key_indicator][m] = 0
                        indicator_flags[id_key_indicator] = True

                    for k in MONTH:
                        indicator_result[id_key_indicator][k] += \
                                                            child_indicators[k]

        if parent_plan.disaggregate:
            generics_indicators = [v for v in parent_indicators \
                                                if v.indicator_id.level == '1']
            error_menssage = ""
            for gi in generics_indicators:
                indicator_value = indicator_result[gi.indicator_id._id]
                for m in MONTH:
                    if (gi[m]) < indicator_value[m]:
                        error_menssage += _('The Indicator '\
                        '%s in %s %s in %.2f \n') % (gi.indicator_id.name,\
                         _(m), _("exeed"), indicator_value[m] - gi[m])
            if error_menssage == "":
                for gi in generics_indicators:

                    indicator_result[gi.indicator_id._id] = {
                                             "january": gi.january,
                                             "february": gi.february,
                                             "march": gi.march,
                                             "april": gi.april,
                                             "may": gi.may,
                                             "june": gi.june,
                                             "july": gi.july,
                                             "august": gi.august,
                                             "september": gi.september,
                                             "october": gi.october,
                                             "november": gi.november,
                                             "december": gi.december,
                                             "total_annual": gi.total_annual
                                             }
            else:
                final_message = _("Not right disaggregate:\n") + error_menssage
                raise osv.except_osv(_('ATTENTION:'), final_message)

        new_indicators = []
        for indicator_id in indicator_result.keys():
            new_indicators.append((1, plan_indicators_ids_dic[indicator_id],
                                    indicator_result[indicator_id]))

        super(df_budget_plan, self).write(cr, uid, ids,\
                                        {'bunched': True, \
                                         'plan_indicator_ids': new_indicators})

        self.calculate_indicators(cr, uid, ids, context)

    def general_bunched(self, cr, uid, ids, context=None):
        """
        Group children plans for general plans.

        :param ids: Ids list of plans that will be grouped.
        :type ids: list

        :return: None
        :rtype: None

        :raise Exceptions:
                        * if try  to group plans in estate diferent to approved.
                        * if try to group plans of diferent budget concept type 
                          - All plans must be for cost centers or all plans
                           must be for the company.

        """
        plan = self.browse(cr, uid, ids[0], context)
        indicator_result = {}
        plan_childs = [v for v in plan.child_ids if v.partner_id._id == None]

        old_indicators = [v._id for v in plan.plan_indicator_ids]

        last_type = None
        for child in plan_childs:
            if child.state != 'approved':
                raise osv.except_osv(_('ATTENTION:'),\
                                 _("Only can group plans in estate approved."))
            # verificar que todos los planes a agrupar son del mismo tipo
            #o todos son por centro de costo o todos son pos compannia
            if child.analytic_account_id:
                current_type = 'cost_center'
            else:
                current_type = 'company'
            if last_type and last_type != current_type:
                raise osv.except_osv(_('ATTENTION:'),\
                    _('Only can group plans of same type of budget concept:\n'\
                      '- All plans must be for cost centers or'\
                      ' all plans must be for the company.'))
            else:
                last_type = current_type

            for indicator in child.plan_indicator_ids:
                if indicator_result.has_key(indicator.indicator_id._id):
                    for m in MONTH:
                        indicator_result[indicator.indicator_id._id][2][m] \
                                                             += indicator[m]
                else:
                    indicator_result[indicator.indicator_id._id] = [0, 0, {
                                    'indicator_id':indicator.indicator_id._id,
                                     'plan_id':plan._id,
                                     'currency_id':plan.currency.id
                                     }]

                    for m in MONTH:
                        indicator_result[indicator.indicator_id._id][2][m] =\
                                                                 indicator[m]

        if(len(old_indicators) > 0):
            lista = []
            for v in old_indicators:
                lista.append((2, v))
            super(df_budget_plan, self).write(cr, uid, ids, \
                                                 {'bunched': True,\
                                                  'plan_indicator_ids': lista})

        super(df_budget_plan, self).write(cr, uid, ids, \
              {'bunched': True,
               'plan_indicator_ids': [indicator_result[v] for v
                                      in indicator_result.keys()]})

    def create(self, cr, uid, values, context=None):
        """
        Create a budget plan.

        :param values: Dictionary with the values ​​of the plan.
        :type values: dictionary

        :return: Id of created plan.
        :rtype: integer

        :raise Exceptions:
                        * if try to create a plan without select at least one indicators.

        """

        if context is None:
            context = {}
        if context.has_key("normal_flow"):
            return super(df_budget_plan, self).create(cr, uid, values, context)

        if values.has_key('tight') and values['tight']:
            values['disaggregate'] = False

        if values.has_key('disaggregate') and values['disaggregate']:
            values['tight'] = False

        if context.get('form') == 'plan':
            values['level'] = 'budget_plan'
        elif context.get('form') == 'general':
            values['level'] = 'general_budget_plan'

        if (context.has_key('form') and (context['form'] != 'general' and \
                context['form'] != 'consolidated')):

            if (not values['indicator_ids'] or
                 len(values['indicator_ids'][0][2]) == 0):
                raise osv.except_osv(_('ATTENTION:'),\
                                      _('Select at least one indicators.'))

            indicadores = values['indicator_ids'][0][2]

            if (not (context.has_key('action_clonar') \
                     or context.has_key('action_copy'))):
                new_tree = self.associate_indicators(cr, uid, indicadores,\
                                  values['tight'], values['currency'], context)
                if len(new_tree) == 0:
                    raise osv.except_osv(_('ATTENTION:'), \
                                         _('Select at least one indicators.'))

                values['plan_indicator_ids'] = new_tree

        return super(df_budget_plan, self).create(cr, uid, values, context)

    def copy(self, cr, uid, ids, values, context=None):
        """
        Create a copy of budget plan.

        :param ids: Ids list of planes for be copy.
        :type ids: list

        :param values: Dictionary with values ​​to change before create the copy.
        :type values: dictionary

        :return: True or False.
        :rtype: boolean

        """

        if context is None:
            context = {}
        context['action_copy'] = True
        code = str(random())[2:]
        return super(df_budget_plan, self).copy(cr, uid, ids,\
                                                 {'code': code}, context)

    def write(self, cr, uid, ids, values, context=None):
        """
        Update a budget plan.

        :param ids: Ids list of planes for be Updated.
        :type ids: list

        :param values: Dictionary with the values ​​update the plan.
        :type values: dictionary

        :return: True or False.
        :rtype: boolean

        :raise Exceptions:
                        * if try to create a plan without select at least one indicators.

        """
        if context is None:
            context = {}
        if context.has_key("normal_flow"):
            return super(df_budget_plan, self).write(cr, uid, ids, values,\
                                                                      context)

        if values.has_key('child_ids'):
            values['bunched'] = False

        if values.has_key('tight') and values['tight']:
            values['disaggregate'] = False

        if values.has_key('disaggregate') and values['disaggregate']:
            values['tight'] = False

        if values.has_key('indicator_ids'):   

            if len(values['indicator_ids'][0][2]) == 0:
                raise osv.except_osv(_('ATTENTION:'),\
                                     _('Select at least one indicators.'))

            plan = self.browse(cr, uid, ids[0], context)

            if not values.has_key('tight'):
                values['tight'] = plan.tight

            if not values.has_key('period'):
                values['period'] = plan.period

            if not values.has_key('disaggregate'):
                values['disaggregate'] = plan.disaggregate

            new_tree = self.associate_indicators(cr, uid,\
                         values['indicator_ids'][0][2], values['tight'], \
                         plan.currency.id, context)

            if len(new_tree) == 0:
                raise osv.except_osv(_('ATTENTION:'),\
                                      _('Select at least one indicators.'))
            conditions = [('plan_id.id', '=', plan.id)]
            if values['tight']:
                conditions.append(('indicator_id.level', '=', '1'))
            else:
                conditions.append(('indicator_id.type', '=', 'normal'))
                if values['disaggregate']:
                    conditions.append(('indicator_id.level', '=', '1'))

            plan_indicator_id =\
             self.pool.get('df.budget.plan.indicator').search(cr, uid,\
                                                               conditions)

            real_plan_indicator =\
             self.pool.get('df.budget.plan.indicator').browse(cr, uid,\
                                                 plan_indicator_id, context)

            for indicator in real_plan_indicator:
                for new_indicator in new_tree:
                    if new_indicator[2]['indicator_id'] == \
                            indicator.indicator_id._id and \
                                           new_indicator[2]['currency_id'] == \
                                                      indicator.currency_id.id:

                        for m in MONTH:
                            new_indicator[2][m] = indicator[m]

            plan_indicator_id = \
            self.pool.get('df.budget.plan.indicator').search(cr, uid, \
                                               [('plan_id.id', '=',  plan.id)])
            list_indicator_delete = []
            for delete_plan_indicator in plan_indicator_id:
                list_indicator_delete.append([2, delete_plan_indicator])

            super(df_budget_plan, self).write(cr, uid, ids,\
                                {'plan_indicator_ids': list_indicator_delete})
            values['plan_indicator_ids'] = new_tree
            super(df_budget_plan, self).write(cr, uid, ids, values)
            self.calculate_indicators(cr, uid, ids, context)
        else:
            super(df_budget_plan, self).write(cr, uid, ids, values)
        return True

    def associate_indicators(self, cr, uid, indicators, tight, \
                                                    currency_id, context=None):
        """
        Make the plan_indicators(df.budget.plan.indicator) tree associated with
        the plan.

        :param indicators: List of generic and subgeneric indicators associated
                           with the plan.
        :type indicators: list

        :param tight: Value of tight field of plan.
        :type tight: boolean

        :param currency_id: Value of currency_id field of indicator.
        :type currency_id: integer

        :return: For example:Final updated indicators tree:
          [(0, False, {"indicator_id": 1,"currency_id": 12,
                        "january": 0,"february": 0,
                        "march": 0,"april": 0,"may": 0,
                        "june": 0,"july": 0,"august": 0,
                        "september": 0,"october": 0,"november": 0,
                        "december": 0,"total_annual": 0}),
           (0, False, {"indicator_id": 2,"currency_id": 11,
                        "january": 0,"february": 0,
                        "march": 0,"april": 0,"may": 0,
                        "june": 0,"july": 0,"august": 0,
                        "september": 0,"october": 0,"november": 0,
                        "december": 0,"total_annual": 0})]
        :rtype: list

        """

        data = []
        for indicator_id in indicators:
            indicator = self.pool.get('df.indicator').browse(cr, uid,\
                                                        indicator_id, context)
            if indicator.active == True:
                data.append([0, False, {"indicator_id": indicator_id,
                                        "currency_id": currency_id,
                                        "january": 0,
                                        "february": 0,
                                        "march": 0,
                                        "april": 0,
                                        "may": 0,
                                        "june": 0,
                                        "july": 0,
                                        "august": 0,
                                        "september": 0,
                                        "october": 0,
                                        "november": 0,
                                        "december": 0,
                                        "total_annual": 0}])
                if indicator.parent_id:
                    data = self.explorer(cr, uid, data, \
                                                indicator.parent_id.id, \
                                                currency_id, context=context)

        return  data

    def find_indicator(self, data, id_indicator):
        """
        Search an indicator with the id equal to id_indicator in data list.

        :param data: List of indicators.
        :type data: list

        :param id_indicator: Id of the indicator to search.
        :type id_indicator: integer

        :return: For example:True (if the indicator is in the data list).
        :rtype: boolean

        :raise Exceptions:
                        * if try to create a plan without select at least one indicators.

        """
        for raw_data in data:
            if raw_data[2]['indicator_id'] == id_indicator:
                return True
        return False

    def explorer(self, cr, uid, data, normal_id, currency_id, context=None):
        """
        Build the tree of the indicators(df.budget.plan.indicator).

        :param indicators: List of indicators associated with the plan.
        :type indicators: list

        :param normal_id: Id of the indicator to add in the tree.
        :type normal_id: integer

        :param currency_id: Currency Id of the indicator.
        :type currency_id: integer

        :return: For example:Final List of indicators:
          [(0, False, {"indicator_id": 1,"currency_id": 12,
                        "january": 0,"february": 0,
                        "march": 0,"april": 0,"may": 0,
                        "june": 0,"july": 0,"august": 0,
                        "september": 0,"october": 0,"november": 0,
                        "december": 0,"total_annual": 0}),
           (0, False, {"indicator_id": 2,"currency_id": 11,
                        "january": 0,"february": 0,
                        "march": 0,"april": 0,"may": 0,
                        "june": 0,"july": 0,"august": 0,
                        "september": 0,"october": 0,"november": 0,
                        "december": 0,"total_annual": 0})]
        :rtype: list

        """

        flag = self.find_indicator(data, normal_id)
        if not flag:
            data.append([0, False, {"indicator_id": normal_id,
                                    "currency_id": currency_id,
                                    "january": 0,
                                    "february": 0,
                                    "march": 0,
                                    "april": 0,
                                    "may": 0,
                                    "june": 0,
                                    "july": 0,
                                    "august": 0,
                                    "september": 0,
                                    "october": 0,
                                    "november": 0,
                                    "december": 0,
                                    "total_annual": 0}])
            parent = self.pool.get('df.indicator').browse(cr, uid,\
                                                normal_id, context).parent_id

            if parent:
                data = self.explorer(cr, uid, data, parent.id, currency_id,\
                                                               context=context)

        return data

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',\
                         context=None, toolbar=False, submenu=False):
        """
        Switch views as the context.

        :param context: Contain a key view_id whit id of requested view:
                     {view_id:df_budget_plan_tree_view}
        :type context: dictionary

        :return: For example:The object view corresponding to the context.
        :rtype: object

        """
        name = ''

        if view_type == 'form':
            if context.get('form') == 'general':
                name = 'df.general.budget.plan.form.view'
            elif context.get('form') == 'plan':
                name = 'df.budget.plan.form.view'
        elif view_type == 'search':
            if context.get('form') == 'general':
                name = 'df.general.budget.plan.search.view'
            elif context.get('form') == 'plan':
                name = 'df.budget.plan.search.view'
        elif view_type == 'tree':
            if context.get('form') == 'general':
                name = 'df.general.budget.plan.tree.view'
            elif context.get('form') == 'plan':
                name = 'df.budget.plan.tree.view'

        if name != '':
            view_id = self.pool.get('ir.ui.view').search(cr, uid,\
                                        [('name', '=', name)])[0]

        return super(df_budget_plan, self).fields_view_get(cr, uid,\
                 view_id, view_type, context, toolbar=toolbar, submenu=submenu)

    def _function_get_name_entity(self, cr, uid, ids, field, arg, \
                                                                 context=None):
        """
        Determines the name to display for each plan.

        :param ids: Id list plans.
        :type ids: list

        :return: For example:Dicionary that associate the name with the id of the
                 plan: {1:'Your company2014-2'}
        :rtype: dicionary

        """
        res = {}
        for plan in self.browse(cr, uid, ids, context=context):
            entity_type = ''

            if plan.partner_id:
                entity_type = 'partner_id'
            elif plan.analytic_account_id:
                entity_type = 'analytic_account_id'
            elif plan.company_id:
                entity_type = 'company_id'
            res[plan.id] = plan[entity_type][plan[entity_type]['_rec_name']]
        return res

    def _can_be_child(self, plan):
        """
        Determines that plans can be children of other plan.

        :param plan: The object plan.
        :type plan: object

        :return: For example:True or False.
        :rtype: boolean

        """
        if plan.parent_ids:
            parents = plan.parent_ids
            valid = True
            for parent in parents:
                if parent.state not in ('model', 'draft'):
                    valid = False
                    break
            return valid
        else:
            return True

    def _is_analytic_account_child_of(self, cr, uid, \
                                              parent_analytic, child_analytic):
        """
        Determines if one analytic account(child_analytic) is child 
        of other analytic account(parent_analytic).

        :param parent_analytic: Id of(account.analytic.account) parent analytic
                                account.
        :type parent_analytic: integer

        :param child_analytic: Id of(account.analytic.account) child analytic
                               account.
        :type child_analytic: integer

        :return: For example:True if child_analytic if child of parent_analytic
                 else False.
        :rtype: boolean

        """
        analytic_object = self.pool.get('account.analytic.account')
        child = analytic_object.search(cr, uid, [('id', 'child_of', \
                              parent_analytic), ('id', '!=', parent_analytic)])
        if child_analytic in child:
            return True
        return False

    def _can_be_child_of_plan(self, cr, uid, parent_plan, child_plan):
        """
        Determines if a plan (child_plan) can be children of other
        plan(parent_plan).

        :param parent_plan: Object of(df.budget.plan) possible parent.
        :type parent_plan: object(df.budget.plan)

        :param child_plan: Object of(df.budget.plan) possible child.
        :type child_plan: object(df.budget.plan)

        :return: For example:True if child_plan can be child of parent_plan else False.
        :rtype: boolean

        """

        if parent_plan.level == 'budget_plan':
            if not parent_plan.analytic_account_id.id and \
                                                 not parent_plan.partner_id.id:
                if (child_plan.analytic_account_id.id and \
                    child_plan.analytic_account_id.company_id.id == \
                    parent_plan.company_id.id) or child_plan.partner_id.id:
                    return True
            elif parent_plan.analytic_account_id.id:
                if (child_plan.analytic_account_id.id and \
                    child_plan.analytic_account_id.id != \
                    parent_plan.analytic_account_id.id and \
                    self._is_analytic_account_child_of(cr, uid, parent_plan.analytic_account_id.id, child_plan.analytic_account_id.id)) \
                    or child_plan.partner_id.id:
                    return True
            else:
                return False
        else: # el padre es uno general
            if (not child_plan.analytic_account_id.id and not child_plan.partner_id.id) \
               or (child_plan.analytic_account_id.id and \
               child_plan.analytic_account_id.company_id.id == parent_plan.company_id.id):
                return True
        return False

    def _function_get_domain_plans(self, cr, uid, ids, field,arg,context=None):
        """
        Determines what plans can be children of other plans.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :param field: Name of calculated field assosiated with this function.
        :type field: string

        :return: For example:Dicionary that associate possible child plans
                 with plans ids: {1:'2,3,4',2:'6,7,8'}
        :rtype: dictionary

        """
        res = {}
        if ids:
            for plan in self.browse(cr, uid, ids, context=context):
                domain = [('id', '!=', plan._id),\
                          ('level', '=', 'budget_plan'),\
                          ('currency', '=', plan.currency._id),\
                          ('tight', '=', plan.tight),\
                          ('year', '=', plan.year),\
                          ('period', '=', plan.period),\
                          ('company_id', '=',plan.company_id._id ),\
                          ('measuring_unit','=', plan.measuring_unit),\
                          ('state', '=', 'approved')]

                if plan.level == 'budget_plan':
                    plan_ids = self.search(cr,uid,domain)
                    plan_list = []
                    for p in self.browse(cr, uid, plan_ids, context=context):
                        if (self._can_be_child(p) and \
                                  self._can_be_child_of_plan(cr, uid, plan,p)):
                            plan_list.append(p)

                    indicators = {}
                    for indicator in plan.indicator_ids:
                        indicators[indicator._id] = indicator._id  

                    p_childs = []
                    for pchild in plan_list:
                        flag = True
                        for pchild_indicators in pchild.indicator_ids:
                            if not indicators.has_key(pchild_indicators._id):
                                flag = False
                                break
                        if flag:
                            p_childs.append(pchild._id) 

                    res[plan.id] = str(p_childs)
                else:
                    domain.append(('partner_id','=',False))
                    plan_ids = self.search(cr,uid,domain)
                    p_childs = []
                    for pchild in self.browse(cr, uid, plan_ids,context):
                        if (self._can_be_child(pchild) and \
                                  self._can_be_child_of_plan(cr, uid, plan,pchild)):
                            p_childs.append(pchild.id)

                    res[plan.id] = str(p_childs)

        return res

    def budget_plan_model(self, cr, uid, ids, context=None):
        """
        Change the state of plan to model.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        if ids:
            self.pool.get('df.budget.plan.historic.change.state').create(cr,\
                                                                         uid,{
                                                            'plan_id':ids[0],
                                                            'state':'model',
                                'datetime':time.strftime('%Y-%m-%d %H:%M:%S')})

        super(df_budget_plan, self).write(cr, uid, ids, { 'state': 'model' })
        return True

    def budget_plan_draft(self, cr, uid, ids, context=None):
        """
        Change the state of plan from model to draft.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        self.pool.get('df.budget.plan.historic.change.state').create(cr, uid,{
                                                'plan_id':ids[0],
                                                'state':'draft',
                               'datetime':time.strftime('%Y-%m-%d %H:%M:%S')})

        super(df_budget_plan, self).write(cr, uid, ids, { 'state': 'draft' })
        return True

    def execute_workflow_for_plans_demo(self, cr, uid, ids, context=None):
        """
        Execute the workflow until approved state for plans loaded in demo.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: None
        :rtype: None

        """
        wf_service = netsvc.LocalService("workflow")
        for plan_id in ids:
            wf_service.trg_validate(uid, 'df.budget.plan', plan_id, 'budget_plan_draft', cr)
            wf_service.trg_validate(uid, 'df.budget.plan', plan_id, 'budget_plan_displayed', cr)
            wf_service.trg_validate(uid, 'df.budget.plan', plan_id, 'budget_plan_approved', cr)

    def budget_plan_validate_indicators(self, cr, uid, plan, context=None):
        """
        Validates that not exist other plan with the same general characteristics.

        :param plan: The plan object(df.budget.plan).
        :type plan: objec(df.budget.plan)

        :return: For example:Empty string if there is no plan with the same
                 characteristics or menssage with the matches plans details.
        :rtype: string

        :raise Exceptions:
                        * if exist other plan whit the same characteristics.

        """
        message = ""
        entity_type = ''
        if plan.partner_id:
            entity_type = 'partner_id'
        elif plan.analytic_account_id:
            entity_type = 'analytic_account_id'
        elif plan.company_id:
            entity_type = 'company_id'

        if plan.level != 'general_budget_plan':
            aux = [('id', '!=', plan._id),\
                   ('level', '=', 'budget_plan'),\
                   ('currency', '=', plan.currency._id),\
                   ('tight', '=', plan.tight),\
                   ('year', '=', plan.year),\
                   ('period', '=', plan.period),\
                   ('state', '!=', 'model'),\
                   ('state', '!=', 'draft'),\
                   ('state', '!=', 'rejected'),\
                   (entity_type, '=', plan[entity_type]._id)]

            if entity_type == 'company_id':
                aux.append(('partner_id','=', None))
                aux.append(('analytic_account_id','=', None))

            family_aux_plans = self.pool.get('df.budget.plan').search(cr, uid,\
                                                                           aux)

            family_aux_plans = self.pool.get('df.budget.plan').browse(cr, uid,\
                                                              family_aux_plans) 

            family_plans = []
            flag_child = True

            for plan_aux in family_aux_plans:
                flag_child = True
                for child in plan.child_ids:
                    if plan_aux._id == child._id:
                        flag_child = False
                        break
                if flag_child:
                    family_plans.append(plan_aux)

            if len(family_plans) > 0:
                plan_indicators = {}
                plan_indicators_shares = {}
                msg_ind_names = ""
                for indicator in plan.indicator_ids:
                    plan_indicators[indicator._id] = indicator._id

                for f_plan in family_plans:

                    for indic_family_plan in f_plan.indicator_ids:
                        id_indicator = indic_family_plan._id
                        if plan_indicators.has_key(id_indicator):
                            if not plan_indicators_shares.has_key(\
                                                                id_indicator):
                                plan_indicators_shares[id_indicator] = \
                                                                id_indicator
                                name = "- "+indic_family_plan.name+"\n"
                                msg_ind_names += name

                if msg_ind_names != "":
                    message = _("The following indicators are already "\
                                  "planned in other plan in presented "\
                                  "or approved state:\n") + msg_ind_names
        return message

    def budget_plan_displayed(self, cr, uid, ids, context=None):
        """
        Change the state of plan from draft to displayed.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        :raise Exceptions:
                        * if try to display the plan whitout group.
                        * if try to display the plan whitout budget.
                        * if try to display the plan and exist other
                          approved or displayed general plan with the same
                          currency and year for the same company.

        """
        plan = self.browse(cr, uid, ids)[0]
        modify = False
        menssage_share_indicator = self.budget_plan_validate_indicators(cr,\
                                                            uid, plan, context)
        if menssage_share_indicator != "":
            raise osv.except_osv(_('ATTENTION:'), menssage_share_indicator)

        if (plan.child_ids != None and len(plan.child_ids) > 0)\
                                                and plan.bunched == False and \
                                                  plan.level == 'budget_plan':
            raise osv.except_osv(_('ATTENTION:'),\
                                  _('Must group the children plans'\
                                    ' before display.'))

        for indicator_plan in plan.plan_indicator_ids:
            if indicator_plan['total_annual'] > 0:
                modify = True
                break

        if not modify and plan.level == 'budget_plan':
            raise osv.except_osv(_('ATTENTION:'),\
                           _('Plan at least one indicator.'))

        if (not modify or len(plan.child_ids) == 0 or plan.bunched == False) \
                                       and plan.level == 'general_budget_plan':
            raise osv.except_osv(_('ATTENTION:'),\
                                  _('Must select and group the children plans'\
                                    ' before display.'))

        if plan.level == 'general_budget_plan':
            general_ident_plans = self.pool.get('df.budget.plan').search(cr,\
                  uid, [('id', '!=', plan._id),\
                        ('company_id','=',plan.company_id._id),\
                        ('currency', '=', plan.currency._id),\
                        ('year', '=', plan.year),\
                        ('state', '!=', 'model'),\
                        ('state', '!=', 'draft'),\
                        ('state', '!=', 'rejected'),\
                        ('level', '=', 'general_budget_plan')])

            if len(general_ident_plans) > 0:
                raise osv.except_osv(_('ATTENTION:'),\
                             _("Can not display the plan because there is "\
        "another approved or displayed general plan with the same "\
                             "currency and year for this company."))

        if plan.disaggregate and not plan.tight:

            error_menssage = ""

            #indicatores genericos y total annual
            generic_indicator = [ v  for v in plan.plan_indicator_ids \
                                 if v.indicator_id.level == '1']

            for indicator in generic_indicator:

                indicator_model = {
                                   "january":0,
                                   "february":0,
                                   "march":0,
                                   "april":0,
                                   "may":0,
                                   "june":0,
                                   "july":0,
                                   "august":0,
                                   "september":0,
                                   "october":0,
                                   "november":0,
                                   "december":0,
                                   "total_annual":0
                                   }

                for v in plan.plan_indicator_ids:

                    if v.indicator_id.parent_id._id ==\
                                                    indicator.indicator_id._id:
                        indicator_model['january'] += v.january
                        indicator_model['february'] += v.february
                        indicator_model['march'] += v.march
                        indicator_model['april'] += v.april
                        indicator_model['may'] += v.may
                        indicator_model['june'] += v.june
                        indicator_model['july'] += v.july
                        indicator_model['august'] += v.august
                        indicator_model['september'] += v.september
                        indicator_model['october'] += v.october
                        indicator_model['november'] += v.november
                        indicator_model['december'] += v.december
                        indicator_model['total_annual'] += v.total_annual

                keys = ["january",
                       "february",
                       "march",
                       "april",
                       "may",
                       "june",
                       "july",
                       "august",
                       "september",
                       "october",
                       "november",
                       "december",
                       "total_annual"]

                for m in keys:
                    if indicator_model[m] != indicator[m]:
                        result = indicator[m] - indicator_model[m]
                        error_menssage += _('The Indicator '\
                        '%s in %s %s in %.2f \n') % (indicator.indicator_id.name,\
                         _(m),(_("exeed") if result >=0 else _("disaggregate exeed")),
                         result if result >= 0 else result * -1)

            if error_menssage != '':
                raise osv.except_osv(_('ATTENTION:'),\
                                     _("Not right disaggregate:\n") +\
                                                                error_menssage)

        self.pool.get('df.budget.plan.historic.change.state').create(cr,uid,{
                                                'plan_id':ids[0],
                                                'state':'displayed', 
                                'datetime':time.strftime('%Y-%m-%d %H:%M:%S')}) 

        super(df_budget_plan, self).write(cr, uid, ids,\
                                                        {'state': 'displayed'})
        return True

    def budget_plan_approved(self, cr, uid, ids, context=None):
        """
        Change the state of plan from displayed to approved.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        self.pool.get('df.budget.plan.historic.change.state').create(cr,uid,{
                                                        'plan_id':ids[0],
                                                        'state':'approved',
                                'datetime':time.strftime('%Y-%m-%d %H:%M:%S')})

        super(df_budget_plan, self).write(cr, uid, ids, \
                                                         {'state': 'approved'})
        return True

    def _can_be_readjusted(self, plan):
        if plan.parent_ids:
            parents = plan.parent_ids
            valid = True
            for parent in parents:
                if parent.state in ('approved', 'displayed'):
                    valid = False
                    break
            return valid
        else:
            return True

    def budget_plan_readjust(self, cr, uid, ids, context=None):
        """
        Change the state of plan from rejected to model and
        send a copy to historic.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        :raise Exceptions:
                        * if try to readjust a plan without readjust the childs.

        """
        plan = self.browse(cr, uid, ids)[0]

        if not self._can_be_readjusted(plan):
            raise osv.except_osv(_('ATTENTION:'),_("First you must readjust "\
                                                   "the plans that include to"\
                                                   " this."))

        self.send_historic_rejected(cr, uid, ids, plan)

        super(df_budget_plan, self).write(cr, uid, ids, \
                                                           { 'bunched': False})

        wf_service = netsvc.LocalService("workflow")

        wf_service.trg_delete(uid, 'df.budget.plan', ids[0], cr)
        wf_service.trg_create(uid, 'df.budget.plan', ids[0], cr)

        return True

    def send_historic_rejected(self, cr, uid, ids, plan):
        """
        Send rejected plans to historic.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        indicator_ids = []
        for indicator in plan.indicator_ids:
            indicator_ids.append(indicator._id)
        indicator_ids = [(6, 0, indicator_ids)]
        indicator_value_ids = []
        for indicator in plan.plan_indicator_ids:
            indicator_value_ids.append((0, 0, {
                        'indicator_id': indicator.indicator_id._id,
                        'currency_id': indicator.currency_id.id,
                        'january': indicator.january,
                        'february': indicator.february,
                        'march': indicator.march,
                        'april': indicator.april,
                        'may': indicator.may,
                        'june': indicator.june,
                        'july': indicator.july,
                        'august': indicator.august,
                        'september': indicator.september,
                        'october': indicator.october,
                        'november': indicator.november,
                        'december': indicator.december,
                        'total_annual': indicator.total_annual
                        }))

        values = {}
        values['plan_id'] = plan._id
        values['tight'] = plan.tight
        values['period'] = plan.period
        values['code'] = plan.code
        values['year'] = plan.year
        values['currency'] = plan.currency._id
        values['measuring_unit'] = plan.measuring_unit
        values['description'] = plan.description
        values['bunched'] = plan.bunched
        values['disaggregate'] = plan.disaggregate
        values['level'] = plan.level
        values['historic_plan_indicator_ids'] = indicator_value_ids
        values['historic_indicator_ids'] = indicator_ids
        values['company_id'] = plan.company_id._id
        values['analytic_account_id'] = plan.analytic_account_id._id
        values['partner_id'] = plan.partner_id._id

        self.pool.get('df.budget.plan.historic.rejected').create(cr, uid, \
                                                                        values)

        self.pool.get('df.budget.plan.historic.change.state').create(cr, uid,\
                                        {'plan_id':ids[0], 'state':'rejected'})
        return True

    def budget_plan_rejected(self, cr, uid, ids, context=None):
        """
        Change the state of plan from displayed to rejected and
        send a copy to historic.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        plan = self.browse(cr, uid, ids)[0]
        self.send_historic_rejected(cr, uid, ids, plan)
        super(df_budget_plan, self).write(cr, uid, ids, {'bunched': False,
                                                         'state': 'rejected'})
        return True

    def unlink(self, cr, uid, ids, context=None):
        """
        Unlink the plan.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        :raise Exceptions:
                        * if try to delete a plan in approved, displayed or rejected state.

        """
        if context is None:
            context = {}
        plan = self.browse(cr, uid, ids)[0]
        if ((plan.state == 'approved' or plan.state == 'displayed' or
                                                    plan.state == 'rejected') and not context.get('demo', False)):
            raise osv.except_osv(_('ATTENTION:'),\
                            _("The plan can not be eliminated in this state."))
        return super(df_budget_plan, self).unlink(cr, uid, ids)

    def refresh_grid_indicators(self, cr, uid, ids, context=None):
        """
        Refresh the indicators grid.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        return True

    def calculate_indicators(self, cr, uid, ids, context=None):
        """
        Calculate the values for view type indicators.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: True or False
        :rtype: boolean

        """
        for id_plan in ids:
            plan = self.browse(cr, uid, id_plan)

            #copiamos los indicadores del plan sin los genericos
            df_plan_indicators = self.pool.get('df.budget.plan.indicator')
            child_indicator = df_plan_indicators.search(cr, uid, \
                                               [('plan_id.id', '=', id_plan), \
                                                ('type', '=', 'normal')])

            child_indicator = df_plan_indicators.browse(cr, uid, \
                                                               child_indicator)

            full_indicators = []
            for v in child_indicator:
                full_indicators.append(v)

            dic_copy = {}

            for child in child_indicator:
                #hacemos una copia del indicador hoja
                leaf = child.indicator_id._id
                id_ind = leaf
                dic_copy[id_ind] = df_plan_indicators.get_dic(child, \
                        ['total_annual'] if plan.period == 'annual' else MONTH)

                indicator_child = child
                #si no hay valor no ejecutamos

                while id_ind != None:
                    # si tiene un padre y no es un indicator generico o es
                    #generico pero el plan es no es desagregado
                    if (indicator_child.indicator_id.parent_id
                       and indicator_child.indicator_id.parent_id.level != '1'
                       or (indicator_child.indicator_id.parent_id.level == '1'
                                              and plan.disaggregate == False)):

                        id_par = indicator_child.indicator_id.parent_id._id
                        indicator_parent = df_plan_indicators.search(cr, uid,\
                                    [('plan_id.id', '=', plan._id), \
                                     ('indicator_id.id', '=', id_par), \
                                     ('currency_id','=',child.currency_id.id)])

                        indicator_parent = df_plan_indicators.browse(cr, uid, \
                                                              indicator_parent) 

                        if dic_copy.has_key(id_par) == False:#copia del indicador
                            full_indicators.append(indicator_parent[0])
                            dic_copy[id_par] = {'total_annual':0} \
                                              if plan.period == 'annual' else \
                                              {"january":0,
                                               "february":0,
                                               "march":0,
                                               "april":0, 
                                               "may":0, 
                                               "june":0, 
                                               "july":0, 
                                               "august":0,
                                               "september":0,
                                               "october":0,
                                               "november":0,
                                               "december":0,
                                               "total_annual":0} 

                        for v in dic_copy[id_ind]:#calculamos los nuevos valores 
                            dic_copy[id_par][v] += dic_copy[leaf][v]

                        id_ind = id_par
                        indicator_child = indicator_parent[0]
                    else:
                        id_ind = None

            #final_values = []    
            for indicator in full_indicators:
                self.pool.get('df.budget.plan.indicator').write(cr, uid,\
                           indicator._id, dic_copy[indicator.indicator_id._id])
        return True

    def onchange_save_plan_indicator_leaf(self, cr, uid, ids,plan_indicators,\
                                                         period, context=None):
        """
        Update the values of indicators.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :param plan_indicators: List of indiators with new values.
        :type plan_indicators: List

        :return: True or False
        :rtype: boolean

        """
        for plan_indicator in plan_indicators:
            if(plan_indicator[2] != False):
                plan_indicator_obj = self.pool.get('df.budget.plan.indicator')
                p_indicator =\
plan_indicator_obj.get_dic(plan_indicator_obj.browse(cr, uid,\
                                                     plan_indicator[1]), MONTH)
                total = 0
                for m in plan_indicator[2].keys():
                    p_indicator[m] = plan_indicator[2][m]
                if period == 'monthly':
                    for a in MONTH:
                        if a != 'total_annual':
                            total += p_indicator[a]
                    p_indicator['total_annual'] = total

                plan_indicator_obj.write(cr, uid, plan_indicator[1],\
                                                                  p_indicator)
        self.calculate_indicators(cr, uid, ids, context)
        return None

    def _function_get_used_indicators(self, cr, uid, ids, field, arg, \
                                      context=None):
        """
        Get Indicators Ids used by plan.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :param plan_indicators: List of indiators with new values.
        :type plan_indicators: List

        :return: For example:A dictionary with the id of the plans as key and a
                 str(list of indicators ids) as value:
                 {1:'333,454,345,2343',2:'2221,123,1233'}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        res = {}
        if ids:
            plans = self.read(cr, uid, ids, ['plan_indicator_ids'], context)
            plan_indicator_obj = self.pool.get('df.budget.plan.indicator')
            for plan in plans:
                plan_indicators = plan_indicator_obj.read(cr, uid, \
                        plan['plan_indicator_ids'], ['indicator_id'], context)
                res[plan['id']] = str([plan_indicator['indicator_id'][0] \
                                       for plan_indicator in plan_indicators])
        return res

    def _function_get_decimal_precision(self, cr, uid, ids, field, arg, \
                                      context=None):
        """
        Get decimal precision used in budget planning.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: For example:A dictionary with the id of the plans as key and a
                 decimal precision value: {1:2,2:3}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        res = {}
        # aqui se obtiene la precision decimal, en versiones posteriores
        #debe ser en dependencia de la unidad de medida
        precision = self.pool.get('decimal.precision').\
                                      precision_get(cr, uid, 'Budget Planning')

        for id_plan in ids:
            res[id_plan] = precision
        return res

    def _function_dummy_filter(self, cr, uid, ids, field, arg, \
                                      context=None):
        """
        Get the indicator to filter.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: For example:A dictionary with the id of the plans as key:
                 {1:False,2:False}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        res = {}
        if ids:
            for v in ids:
                res[v] = False
        return res

    def onchange_indicator_id(self, cr, uid, ids, field_to_refresh, \
                           indicator_id, currency_id, context=None):
        """
        Get the indicator to filter.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: For example:A dictionary with the id of the plans as key:
                 {1:False,2:False}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        result = {}
        plan_indicator_ids = []
        if ids and indicator_id:
            plan_ind_ids = self.pool.get('df.budget.plan.indicator').\
                              search(cr, uid, [('plan_id', '=', ids[0]), \
                                        ('indicator_id', '=', indicator_id), \
                                        ('currency_id', '=', currency_id)], \
                                        context=context)
            if plan_ind_ids:
                plan_indicator_ids.append((4, plan_ind_ids[0], False))
        else:
            plan_ind_ids = self.pool.get('df.budget.plan.indicator').\
                               search(cr, uid, [('plan_id', '=', ids[0]), \
                                     ('currency_id', '=', currency_id)], \
                                     context=context)
            for plan_ind_id in plan_ind_ids:
                plan_indicator_ids.append((4, plan_ind_id, False))
        if len(plan_indicator_ids) > 0:
            result = {'value': {field_to_refresh: plan_indicator_ids
                                }
            }
        return result

    def launch_action_import_plan(self, cr, uid, ids, context=None):
        """
        launch import plan action.

        :param ids: Ids list of planes(df.budget.plan).
        :type ids: List

        :return: For example:A dictionary with import plan action data:
                  {
                    'name':_('Import plan'),
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'df.budget.plan.import',
                    'type': 'ir.actions.act_window',
                    'target':'new',
                    'nodestroy':True,
                }
        :rtype: dictionary

        """
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context=context)
            context.update({'lang': user.context_lang})
        res = {
            'name': _('Import plan'),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.budget.plan.import',
            'type': 'ir.actions.act_window',
            'target': 'new',
            'nodestroy': True,
        }
        return res

    _defaults = {
        'period': lambda * a: 'monthly',
        'measuring_unit': lambda * a: '$',
        'state': lambda * a: 'model',
        'level': lambda * a: 'budget_plan',
        'year': time.strftime('%Y'),
        'domain_plans': lambda self, cr, uid,\
                context: self._function_get_domain_plans(cr, uid, None, None,\
                                                               None, context),
        'company_id': lambda s, cr, uid, c: s.pool.get('res.company').\
                    _company_default_get(cr, uid, 'df.budget.plan', context=c),
        'currency': lambda self, cr, uid,\
                context: self.pool.get('res.company').browse(cr, uid,\
                            self.pool.get('res.users').browse(cr, uid, \
                                          uid).company_id._id).currency_id._id
    }

    _sql_constraints = [('code', 'unique(code,company_id)', \
                                  'The plan code must be unique per company.')]

    _name = 'df.budget.plan'
    _description = 'Budget Plan'
    _rec_name = 'code'
    _order = 'year desc,code desc'
    _columns = {
                'currency': fields.many2one('res.currency', 'Currency',\
                                 required=True, select=True, \
                                 help='Currency of budget plan.'),

                'company_id': fields.many2one('res.company', 'Company',\
                                 select=True, readonly=True, \
                                 help='Company for the plan, is always the '\
                                 'company of user who is logged.'),

                'partner_id': fields.many2one('res.partner',\
                                'Customer/Provider', select=True,\
                                 help='Select whether the plan is for a '\
                                 'customer or a supplier.'),

                'analytic_account_id':\
                                fields.many2one('account.analytic.account', \
                                'Cost center', select=True,\
                                help='Select whether the plan is for a cost '\
                                'center, are analytic accounts representing '\
                                'departments, projects or other structures '\
                                'within the company.'),

                'tight': fields.boolean('Tight', required=True,\
                                        help='A tight plan only has generic'\
                                        ' indicators and no tight can have'\
                                        ' all indicators'),

                'period': fields.selection(PERIOD, 'Period', required=True,\
                                help='Monthly: budget is planned by '\
                                'indicators in each of the months of the '\
                                'year. Annual: The budget is planned '\
                                'annually.'),

                'measuring_unit': fields.selection(MEASURING_UNIT,\
                                    'Measuring unit', required=True,\
                                    help='Measuring unit in which the budget '\
                                    'says.'),

                'code': fields.char('Code', size=85, required=True, \
                                help='Code that identifies the plan, must be '\
                                'unique and supports a alphanumeric character'\
                                ' string.'),

                'year': fields.char('Year', size=4, required=True, \
                                help='Year of budget plan.'),

                'state': fields.selection(PLAN_STATE, 'State', readonly=True,\
                                help='States of budget plan.'),

                'description': fields.text('Description', help='Description '\
                                           'of budget plan.'),

                'bunched': fields.boolean('Bunched', required=True,\
                                help='Indicates whether the plan has grouped'\
                                ' the sons plans. When sons plans are grouped'\
                                ' the budget of plan is formed by the '\
                                'summation of the sons plans.'),

                'disaggregate': fields.boolean('Disaggregated', required=True,\
                                help='In an disaggregated plan begins to be '\
                                'budgeted for the first level indicators, '\
                                'whose budget is disaggregated in the last '\
                                'level indicators. In an not disaggregated '\
                                'the budget of last level indicators '\
                                'consolidates or group at higher levels, is '\
                                'the reverse process.'),

                'level': fields.selection(PLAN_LEVEL, 'Type', required=True,\
                              help='Type: Budget Plan or General Budget Plan'),

                'parent_ids': fields.many2many('df.budget.plan', \
                                     'df_budget_plan_parent_childs_rel', \
                                     'child_id', 'parent_id', 'Parent Plans', \
                                     help='Parent Plans'),

                'child_ids': fields.many2many('df.budget.plan', \
                                     'df_budget_plan_parent_childs_rel', \
                                     'parent_id', 'child_id', 'Child Plans', \
                                     help='Child plans'),

                'historic_plan_ids':\
                fields.one2many('df.budget.plan.historic.rejected','plan_id',\
                                'Historics Plans', help='Historics Plans'),

                'plan_indicator_ids':\
                fields.one2many('df.budget.plan.indicator', 'plan_id',\
                                'Indicators', help='Indicators', \
                                                  context={'currency':'base'}),

                'historic_change_state_ids':\
                      fields.one2many('df.budget.plan.historic.change.state',\
                                      'plan_id', 'Changes of state',\
                                       help='Historic of changes of state'),

                'indicator_ids':fields.many2many('df.indicator',\
                                      'df_budget_plan_indicator_rel',\
                                      'plan_id', 'indicator_id',\
                                      'Indicators', help='Indicators'),

                'entity':fields.function(_function_get_name_entity,\
                                          string='Concept', type='char',\
                                          method='True', store=True,\
                                          help='Budget concept: Company, cost'\
                                          ' center or client / supplier that '\
                                          'owns the budget.'),

                'domain_plans':fields.function(_function_get_domain_plans, \
                                          type='char', method='True'),

                'indicator_id':fields.function(_function_dummy_filter, \
                                         string='Indicator',
                                         type='many2one', obj='df.indicator', \
                                         help='Indicator to filter'),

                'used_indicators':fields.function(\
                                  _function_get_used_indicators, type='char', \
                                 method='True', help='Indicator used in plan'),

                'decimal_precision':fields.function(\
                             _function_get_decimal_precision, type='integer', \
                             method='True', help='Decimal precision'),
               }

    def init(self, cr):
        cr.execute("""SELECT indexname FROM pg_indexes WHERE indexname = 'df_budget_plan_unique_name_company_id_idx'""")
        if not cr.fetchone():
            cr.execute("""CREATE UNIQUE INDEX df_budget_plan_unique_name_company_id_idx
                          ON df_budget_plan
                          (lower(code), company_id)""")

df_budget_plan()


class df_budget_plan_indicator(osv.osv):
    """
    Class for budget plan indicator.

    Represent information on monthly and annual values indicators that make
    a budget plan and General Plan.

    :param january: Budget of january month.
                 Allowed values: float > 0
    :type january: float

    :param february: Budget of february month.
                 Allowed values: float > 0
    :type february: float

    :param march: Budget of march month.
                 Allowed values: float > 0
    :type march: float

    :param april: Budget of april month.
                 Allowed values: float > 0
    :type april: float

    :param may: Budget of may month.
                 Allowed values: float > 0
    :type may: float

    :param may: Budget of may month.
                 Allowed values: float > 0
    :type may: float

    :param june: Budget of june month.
                 Allowed values: float > 0
    :type june: float

    :param july: Budget of july month.
                 Allowed values: float > 0
    :type july: float

    :param august: Budget of august month.
                 Allowed values: float > 0
    :type august: float

    :param september: Budget of september month.
                 Allowed values: float > 0
    :type september: float

    :param october: Budget of october month.
                 Allowed values: float > 0
    :type october: float

    :param november: Budget of november month.
                 Allowed values: float > 0
    :type november: float

    :param december: Budget of december month.
                 Allowed values: float > 0
    :type december: float

    :param total_annual: Budget of total_annual month.
                 Allowed values: float > 0
    :type total_annual: float

    :param first_quarter: Determine budget in first cuarter of year.
                 Allowed values:
    :type first_quarter: function.float

    :param second_quarter: Determine budget in second cuarter of year.
                 Allowed values:
    :type second_quarter: function.float

    :param third_quarter: Determine budget in third cuarter of year.
                 Allowed values:
    :type third_quarter: function.float

    :param fourth_quarter: Determine budget in fourth cuarter of year.
                 Allowed values:
    :type fourth_quarter: function.float

    :param editable: Determine if the indicator moths are calculabe or not.
                 Allowed values:
    :type editable: function.boolean

    :param editable_total:Determine if the indicator total_annual is calculabe or not.
                 Allowed values:
    :type editable_total: function.boolean

    :param is_base_currency: Determine if the indicator currency is base currency.
                 Allowed values:
    :type is_base_currency: function.boolean

    :param is_current_user_company: Determine if the company is current user currency.
                 Allowed values:
    :type is_current_user_company: function.boolean

    :param plan_id: A plan related whit this(df.budget.plan.indicator).
                 Allowed values: df.budget.plan object
    :type plan_id: many2one (df.budget.plan)

    :param currency_id: Currency of plan indicator.
                 Allowed values: res.currency object
    :type currency_id: many2one (res.currency)

    :param indicator_id: A indicator related whit this(df.budget.plan.indicator).
                 Allowed values: df.indicatr object
    :type indicator_id: many2one (df.indicator)

    Related views:
      View:
        Name: df.budget.plan.form.view
        Type: form
        Redefines:
        Type redefinition:
    """

    def onchange_update_total(self, cr, uid, ids, month, january,
                              february, march, april, may, june, july,
                              august, september, october, november,
                    december, total_annual, field, currency_id, context=None):
        """
        Update the total_annual value for the plan_indicator.

        :param ids: Ids list of plan_indicator(df.budget.plan.indicator).
        :type ids: List

        :param month: The modificated month.
        :type month: string

        :param january: Value of january month.
        :type january: float

        :param february: Value of february month.
        :type february: float

        :param march: Value of march month.
        :type march: float

        :param april: Value of april month.
        :type april: float

        :param may: Value of may month.
        :type may: float

        :param june: Value of june month.
        :type june: float

        :param july: Value of july month.
        :type july: float

        :param august: Value of august month.
        :type august: float

        :param september: Value of september month.
        :type september: float

        :param october: Value of october month.
        :type october: float

        :param november: Value of october month.
        :type november: float

        :param december: Value of december month.
        :type december: float

        :param total_annual: Value of total_annual month.
        :type total_annual: float

        :param currency_id: Id of current currency.
        :type currency_id: integer

        :param currency_id: Id of current currency.
        :type currency_id: integer

        :return: Dictionary where the ‘value’ key contains a dictionary of the
                 new values for the plan_indicator.
                 For example:{'value': {'january': 12}}
        :rtype: dictionary

        :raise Exceptions:
                        * if try to set value of any month to negative number.
                        * if the the budget in month exeed the value of
                          dissagregated generic indicator.

        """
        months_aux = {"january": january, "february": february, "march": march,
                 "april": april, "may": may, "june": june, "july": july,
                 "august": august, "september": september,
                 "october": october, "november": november,
                 "december": december, 'total_annual': total_annual}

        plan_indicator = self.browse(cr, uid, ids)[0]
        plan = plan_indicator.plan_id

        val = months_aux[month]
        data = {}
        if val < 0:
            data[month] = plan_indicator[month]
            return {'value': data, 'warning': {'title': 'Error',\
                   'message': _("The value must be greater or equal to zero")}}

        total = 0

        data[month] = val

        for m in months_aux:
            if m != 'total_annual':
                total += months_aux[m]

        total_annual = total

        # es una hoja
        if (plan_indicator.type == 'normal'
           and plan_indicator.indicator_id.parent_id.id and plan.disaggregate):

            generic_build = {}
            for m in MONTH:
                generic_build[m] = 0
            #obtenemos los indicadores genericos
            generic_indicator = [v  for v in plan[field] if \
                                                   v.indicator_id.level == '1']
            flag = False
            for generic in generic_indicator:
                #obtenemos los indicadores hojas hijos de generic
                child_of = self.pool.get('df.indicator').search(cr, uid,\
                                                   [('id', 'child_of',\
                                                   generic.indicator_id._id),\
                                                   ('type', '=', 'normal')])

                child_of = self.pool.get('df.indicator').browse(cr, uid,\
                                                                     child_of)
                # que el idicador que se modifica sea hijo de generic

                for leaf_child in child_of:
                    if leaf_child._id == plan_indicator.indicator_id._id:
                        flag = True
                        break
                #si existe obtenemos el arbol de generic
                if flag:
                    generic_tree = generic
                    for leaf in child_of:
                        a = False
                        if leaf._id == plan_indicator.indicator_id._id:
                        #actualizamos los valores del indicator en la bd
                            dic = self.get_dic(plan_indicator, MONTH)
                            dic[month] = val
                            dic['total_annual'] = total_annual
                            a = True
                        else:
                            p_i_ids = self.search(cr, uid,\
                                        [('indicator_id.id', '=', leaf._id),\
                                         ('plan_id.id', '=', plan._id),\
                                         ('currency_id', '=', currency_id)])

                            plan_ind = self.browse(cr, uid, p_i_ids)
                            if len(plan_ind) > 0:
                                plan_ind = plan_ind[0]
                                dic = self.get_dic(plan_ind, MONTH)
                                a = True
                        if a:
                            for m in MONTH:
                                generic_build[m] += dic[m]
                    break

            conflic_menssage = ""
            for v in MONTH:
                resta = generic_tree[v] - generic_build[v]
                if resta < 0:
                    if v != 'total_annual':
                        conflic_menssage +=\
                            _("\n The Months %s exceeded the budget in %.2f")\
                             % (_(v), resta * -1)

                    elif month == 'total_annual': 
                        conflic_menssage +=\
             _("\n The %s exceeded the budget in %.2f")%(_(v),resta*-1)

            if conflic_menssage != '':
                data[month] = 0
                data['total_annual'] = plan_indicator['total_annual']
                return {'value': data, 'warning': {'title': 'Error',\
                                                'message': conflic_menssage}}
            else:
                data[month] = val
                data['total_annual'] = total_annual
        else:
            if plan_indicator.type == 'normal' and plan.child_ids:
                plan_ind_consolidated = self.get_plan_ind_consolidated(cr, \
                                   uid, plan, plan_indicator.indicator_id.id, \
                                   month, currency_id, context)
                if val < plan_ind_consolidated:
                    data[month] = plan_indicator[month]
                    data['total_annual'] = plan_indicator['total_annual']
                    return {'value': data, 
                            'warning':{'title': 'Error',\
                                       'message':_("The value can't less than"\
                                       " consolidated of the childs plans"\
                                       " in this month, that is: %d %s") % \
                                   (plan_ind_consolidated,plan.currency.name)}}
            data[month] = val
            data['total_annual'] = total_annual

        return {'value': data}

    def get_plan_ind_consolidated(self, cr, uid, plan, indicator_id, month, \
                                                    currency_id, context=None):
        """
        Get colnsolidated value of plan_indicator.

        :param plan: Budget plan(df.budget.plan).
        :type plan: object

        :param indicator_id: Id of indicator to calculate the
                            consolidated value.
        :type indicator_id: integer

        :param month: Month ton calculate the consolidated value.
        :type month: string

        :param currency_id: Id of currency.
        :type month: integer

        :return: The consolidated value.
        :rtype: float

        """
        plan_child_ids = [plan_child.id for plan_child in plan.child_ids]
        plan_ind_ids = self.search(cr, uid, [('plan_id', 'in', \
                         plan_child_ids), ('indicator_id', '=', indicator_id),
                                          ('currency_id', '=', currency_id)])
        plan_indicators = self.browse(cr, uid, plan_ind_ids)
        plan_consolidated = 0.0
        for plan_indicator in plan_indicators:
            plan_value = plan_indicator[month]
            plan_consolidated += plan_value

        return plan_consolidated

    def get_dic(self, object_die, dict_extract):
        """
        Creates a dictionary with the values ​​of the object passed as
        parameter.

        :param object_die: Object to extract the desired properties.
        :type object_die: object

        :param dict_extract: Dictionary with the keys to extract the object.
        :type dict_extract: dictionary

        :return: Dictionary with the keys to extract the object.
                 For example:{'property':value}
        :rtype: dictionary

        """
        result = {}
        for v in dict_extract:
            result[v] = object_die[v]
        return result

    def _function_get_editable(self, cr, uid, ids, field, arg, context=None):
        """
        Get if the field is editable.

        :param ids: Ids list of plan_indicator(df.budget.plan.indicator).
        :type ids: List

        :param field: Field to get if is editable.
        :type field: string

        :return: True If the field id editable or False.
        :rtype: boolean

        """
        res = {}

        # This loop generates only 2 queries thanks to browse()!
        for plan_indf in self.browse(cr, uid, ids, context=context):

            editable = True
            if plan_indf.plan_id.period == 'annual':
                editable = False
            elif (plan_indf.type == 'view' and plan_indf.level != '1'):
                    editable = False
            elif (not plan_indf.plan_id.disaggregate 
                  and not plan_indf.plan_id.tight and plan_indf.level == '1'):
                    editable = False

            res[plan_indf.id] = editable
        return res

    def _function_get_editable_total(self, cr, uid, ids, field, arg,\
                                                                 context=None):
        """
        Get if total_annual field is editable

        :param ids: Ids list of plan_indicator(df.budget.plan.indicator).
        :type ids: List

        :param field: total_annual
        :type field: string

        :return: True If total_annual field id editable or False.
        :rtype: boolean

        """
        if context is None:
            context = {}
        res = {}
        # This loop generates only 2 queries thanks to browse()!
        for plan_indf in self.browse(cr, uid, ids, context=context):

            editable = True
            if plan_indf.plan_id.period != 'annual':
                editable = False
            elif (plan_indf.type == 'view' and plan_indf.level != '1'):
                    editable = False
            elif (not plan_indf.plan_id.disaggregate 
                  and not plan_indf.plan_id.tight and plan_indf.level == '1'):
                    editable = False

            res[plan_indf.id] = editable
        return res

    def _function_search_is_base_currency(self, cr, uid, obj, name, args, \
                                      context=None):
        """
        Get if plan_indicator budget is in base currency. Parameters: All
        parameters for function fields in Open Object.

        :return: List of tuples with criteria of currency_id value.
        :rtype: List

        """
        if context is None:
            context = {}
        res = []
        if args:
            for arg in args:
                if arg[0] == 'is_base_currency':
                    user_company_id = self.pool.get('res.users').browse(cr, \
                                      uid, uid).company_id.id
                    company = self.pool.get('res.company').browse(cr, uid, \
                                      user_company_id, context)
                    base_currency_id = company.currency_id.id
                    if arg[2] == True:
                        res.append(('currency_id','=',base_currency_id))
        return res

    def _function_search_is_current_user_company(self, cr, uid, obj, name, \
                                      args, context=None):
        """
        Get if plan_indicator budget is for usser company.
        Parameters: All parameters for function fields in Open Object.

        :return: List of tuples with criteria of company_id value.
        :rtype: List

        """
        if context is None:
            context = {}
        res = []
        if args:
            for arg in args:
                if arg[0] == 'is_current_user_company':
                    user_company_id = self.pool.get('res.users').browse(cr, \
                                      uid, uid).company_id.id
                    if arg[2] == True:
                        res.append(('company_id','=',user_company_id))
                    else:
                        res.append(('company_id','!=',user_company_id))
        return res

    def _function_is_base_currency(self, cr, uid, ids, field_name, arg, 
                                      context=None):
        """
        Get if plan_indicator budget is for usser company.
        Parameters: All parameters for function fields in Open Object.

        :return: List of tuples with criteria of currency_id value.
        :rtype: List

        """
        if context is None:
            context = {}
        res = {}
        user_company_id = self.pool.get('res.users').browse(cr, uid, uid).\
                                      company_id.id
        company = self.pool.get('res.company').browse(cr, uid, \
                                      user_company_id, context)
        base_currency_id = company.currency_id.id

        for plan_ind in self.browse(cr, uid, ids, context):
            is_base_currency = False
            if plan_ind.currency_id == base_currency_id:
                is_base_currency = True    
            res[plan_ind.id] = is_base_currency
        return res

    def _function_is_current_user_company(self, cr, uid, ids, field, arg, \
                                      context=None):
        """
        Get if plan_indicator budget is for usser company.
        Parameters: All parameters for function fields in Open Object.

        :return: List of tuples with criteria of company_id value.
        :rtype: List

        """
        if context is None:
            context = {}
        res = {}
        user_company_id = self.pool.get('res.users').browse(cr, uid, uid).\
                                      company_id.id
        for plan_indf in self.browse(cr, uid, ids, context):
            is_current_user_company = False
            if plan_indf.plan_id.company_id._id == user_company_id:
                is_current_user_company = True
            res[plan_indf.id] = is_current_user_company
        return res

    def _function_get_plan_quarter(self, cr, uid, ids, field, arg, \
                                                                 context=None):
        """
        Get if plan_indicator budget is for usser company.
        Parameters: All parameters for function fields in Open Object.

        :return: Dicionary that associate plan_indicators ids
          with values of budget for years quarter: {1:{'first_quarter': 120,
                              'second_quarter': 210,
                              'third_quarter': 121,
                              'fourth_quarter': 212
            }}.
        :rtype: dicionary

        """

        read_ids = self.read(cr, uid, ids,['indicator_id','january','february',
                                           'march','april','may','june','july',
                                           'august','september','october',
                                           'november','december',
                                           'total_annual'], context=context)
        res = {}
        for plan_ind in read_ids:
            plan_ind_id = plan_ind['id']
            first_quarter = plan_ind['january'] + plan_ind['february'] + \
                                    plan_ind['march']
            second_quarter = plan_ind['april'] + plan_ind['may'] + \
                                    plan_ind['june']
            third_quarter = plan_ind['july'] + plan_ind['august'] + \
                                    plan_ind['september']
            fourth_quarter = plan_ind['october'] + plan_ind['november'] + \
                                    plan_ind['december']
            accumulated_1st_q = first_quarter
            accumulated_2nd_q = accumulated_1st_q + second_quarter
            accumulated_3rd_q = accumulated_2nd_q + third_quarter
            accumulated_4th_q = accumulated_3rd_q + fourth_quarter

            res[plan_ind_id] = {'first_quarter': first_quarter,
                              'second_quarter': second_quarter,
                              'third_quarter': third_quarter,
                              'fourth_quarter': fourth_quarter,
                              'accumulated_1st_q': accumulated_1st_q,
                              'accumulated_2nd_q': accumulated_2nd_q,
                              'accumulated_3rd_q': accumulated_3rd_q,
                              'accumulated_4th_q': accumulated_4th_q,
            }
        return res

    _name = 'df.budget.plan.indicator'
    _description = 'Plan Indicators'
    _columns = {
                'january': fields.float('January', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of january month'),

                'february':fields.float('February', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of february month'),

                'march':fields.float('March', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of march month'),

                'april':fields.float('April', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of april month'),

                'may':fields.float('May', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of may month'),

                'june':fields.float('June', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of june month'),

                'july':fields.float('July', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of july month'),

                'august':fields.float('August', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of august month'),

                'september':fields.float('September', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of september month'), 

                'october':fields.float('October', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of october month'), 

                'november':fields.float('November', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of november month'),

                'december':fields.float('December', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget of december month'),

                'total_annual':fields.float('Total', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           help='Budget annual'),

                'first_quarter': fields.function(_function_get_plan_quarter, \
                           method=True, type='float', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           string='1st Quarter', multi='quarter', \
                           help='Budget of 1st Quarter'),
                'second_quarter': fields.function(_function_get_plan_quarter, \
                           method=True, type='float', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           string='2nd Quarter', multi='quarter', \
                           help='Budget of 2nd Quarter'),
                'third_quarter': fields.function(_function_get_plan_quarter, \
                           method=True, type='float', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           string='3er Quarter', multi='quarter', \
                           help='Budget of 3er Quarter'),
                'fourth_quarter': fields.function(_function_get_plan_quarter, \
                           method=True, type='float', \
                           digits_compute=dp.get_precision('Budget Planning'),\
                           string='4th Quarter', multi='quarter', \
                           help='Budget of 4th Quarter'),

                'accumulated_1st_q': fields.function(_function_get_plan_quarter, \
                         method=True, type='float', \
                         digits_compute=dp.get_precision('Budget Planning'), \
                         string='Accumulated 1st Q.', multi='quarter', \
                         help='Accumulated budget in 1st quarter.'),
                'accumulated_2nd_q': fields.function(_function_get_plan_quarter, \
                         method=True, type='float', \
                         digits_compute=dp.get_precision('Budget Planning'), \
                         string='Accumulated 2nd Q.', multi='quarter', \
                         help='Accumulated budget in 2nd quarter.'),
                'accumulated_3rd_q': fields.function(_function_get_plan_quarter, \
                         method=True, type='float', \
                         digits_compute=dp.get_precision('Budget Planning'), \
                         string='Accumulated 3rd Q.', multi='quarter', \
                         help='Accumulated budget in 3rd quarter.'),
                'accumulated_4th_q': fields.function(_function_get_plan_quarter, \
                         method=True, type='float', \
                         digits_compute=dp.get_precision('Budget Planning'), \
                         string='Accumulated 4th Q.', multi='quarter', \
                         help='Accumulated budget in 4th quarter.'),

                'plan_id': fields.many2one('df.budget.plan', 'Budget Plan',\
                             select=True, required=True, ondelete='cascade'),

                'indicator_id':fields.many2one('df.indicator', 'Indicator', \
                                                 select=True, required=True),

                'bunched':fields.related('plan_id', 'bunched',type='boolean',\
                                                           string="Bunched"),

                'level':fields.related('indicator_id', 'level', type='char',\
                                                   string="Type of indicator"),

                'indicator_name':fields.related('indicator_id', 'name', \
                                  store=True, type='char', string="Indicator"),

                'controllable_budget':fields.related('indicator_id', \
                                      'controllable_budget', type='boolean', \
                                      string="Controllable"),

                'income':fields.related('indicator_id', 'income', \
                                        type='boolean', string="Income"),

                'outcome':fields.related('indicator_id', 'outcome', \
                                        type='boolean', string="Outcome"),

                'type':fields.related('indicator_id', 'type',\
                                      relation='df.indicator', type='char',\
                                      string="Type of indicator"),

                'parent_left':fields.related('indicator_id', 'parent_left',\
                                        relation='df.indicator', store=True,\
                                        type='integer', string="Parent Left"),

                'state':fields.related('plan_id', 'state', type='char',\
                                                             string="State"),

                'level_plan':fields.related('plan_id', 'level', type='char',\
                                                        string="Type of plan"),

                'year':fields.related('plan_id', 'year', type='char',\
                                                              string="Year"),

                'company_id':fields.related('plan_id', 'company_id',\
                                    type='many2one', relation='res.company',\
                                    string="Company"),

                'editable':fields.function(_function_get_editable,\
                                                type='boolean', method=True),

                'editable_total':fields.function(_function_get_editable_total,\
                                                 type='boolean', method=True),

                'currency_id':fields.many2one('res.currency', 'Currency', \
                                 required=True, select=True, \
                                 help='Currency of Plan Indicator.'),

                'measuring_unit':fields.related('plan_id', 'measuring_unit', \
                                    type='char', string="Measuring unit"),

                'is_base_currency':fields.function(_function_is_base_currency,\
                         type='boolean', fnct_search=\
                         _function_search_is_base_currency, method=True),

                'is_current_user_company':fields.function(\
                         _function_is_current_user_company, \
                         type='boolean', method='True', \
                         fnct_search=_function_search_is_current_user_company),

                'decimal_precision': fields.related('plan_id', \
                                    'decimal_precision', type='integer', \
                                    string="Decimal precision"),
    }
    _order = 'parent_left'
    _rec_name = 'indicator_name'
    _defaults = {
                 'january': 0.0,
                 'february': 0.0,
                 'march': 0.0,
                 'april': 0.0,
                 'may': 0.0,
                 'june': 0.0,
                 'july': 0.0,
                 'august': 0.0,
                 'september': 0.0,
                 'october': 0.0,
                 'november': 0.0,
                 'december': 0.0,
                 'total_annual': 0.0,
    }

df_budget_plan_indicator()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
