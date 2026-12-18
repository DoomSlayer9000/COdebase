# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

import time
from osv import fields, osv
import decimal_precision as dp
from tools.translate import _
from df_budget_planning.df_constant import PLAN_LEVEL, PLAN_STATE, PERIOD,\
 MEASURING_UNIT

class df_budget_plan_historic_change_state(osv.osv):
    """
    Class for budget planning historic change state.

    Represent information concerning state changes through which passes a
    budget plan in budget management.

    :param datetime: Date and time of the state change
    :type datetime: datetime

    :param state: State.
                      Allowed values: ['model','draft','displayed','approved','rejected']
    :type state: selection

    :param plan_id: Budget Plan.
    :type plan_id: many2one

    :param user_id: User changes state plan.
    :type user_id: many2one

    :param code: Code of Plan.
                Allowed values: Numeric characters
    :type code: related

    :param entity: Budget concept: Company, cost center or client supplier
                   that owns the budget.
                   Allowed values: Company, cost center or client supplier
    :type entity: function

    :param company_id: Company.
    :type company_id: related

    :param plan_level: Type.
                       Allowed values: ['budget_plan', 'general_budget_plan'].
    :type plan_level: related

    Related views:
      View:
        Name: df.budget.plan.historic.change.state.form.view
        Type: form
        Redefines:
        Type redefinition:
      View:
        Name: df.budget.plan.historic.change.state.tree.view
        Type: tree
        Redefines:
        Type redefinition:
      View:
        Name: df.budget.plan.historic.change.state.search.view
        Type: search
        Redefines:
        Type redefinition:
    """

    _name = 'df.budget.plan.historic.change.state'
    _description = 'Change State Historic'

    def _function_get_level_desc(self, cr, uid, ids, field, arg, context=None):
        """
        Obtain the Type Plan: Budget Plan or General Budget Plan.

        :param ids: List id to which they will get the description of the level.
        :type ids: List of integers

        :param field: Name of the field that is applied to the function.
        :type field: char

        :param arg: Arguments that are passed as parameters to the function
                    for calculating.
        :type arg: list

        :return: Dictionary with the identifiers passed as parameter with
                 their respective values. The structure is as follows:
                 {1: 'Budget Plan'
                 2: 'General Budget Plan'}.
        :rtype: dictionary

        """
        res = {}
        for historic in self.browse(cr, uid, ids, context=context):
            level_plan = historic.plan_id.level
            level_desc = [level[1] for level in PLAN_LEVEL if \
                                                 level[0] == level_plan]
            level_desc_trasl = _(level_desc[0])
            res[historic.id] = level_desc_trasl
        return res

    def _function_get_name_entity(self, cr, uid, ids, field, arg, context=None):
        """
        Obtain the Entity name: Company, cost center or client supplier.

        :param ids: List id to which they will get the description of the entity.
        :type ids: List of integers.

        :param field: Name of the field that is applied to the function.
        :type field: char

        :param arg: Arguments that are passed as parameters to the function
                    for calculating.
        :type arg: list

        :return: Dictionary with the identifiers passed as parameter with
                     their respective values. The structure is as follows:
                     {1: 'Entity Name 1'
                      2: 'Entity Name 2'}
        :rtype: dictionary

        """
        res = {}
        for historic in self.browse(cr, uid, ids, context=context):
            plan = historic.plan_id
            entity_type = ''
            if plan.partner_id:
                entity_type = 'partner_id'
            elif plan.analytic_account_id:
                entity_type = 'analytic_account_id'
            elif plan.company_id:
                entity_type = 'company_id'
            res[historic.id] = plan[entity_type][plan[entity_type]['_rec_name']]
        return res

    _columns = {
                'datetime': fields.datetime(string='Date', required=True,
                     readonly=True, help='Date and time of the state change'),

                'state': fields.selection(PLAN_STATE, 'State', required=True,
                                          readonly=True, help='State'),

                'plan_id': fields.many2one('df.budget.plan', 'Budget Plan',
                            select=True, required=True, help='Budget Plan', \
                            ondelete='cascade'),

                'user_id': fields.many2one('res.users', 'User', required=True,
                                readonly=True, help='User changes state plan'),

                'code': fields.related('plan_id', 'code', type='char', \
                        string="Code", store=True, help="Code of Plan"),

                'entity': fields.function(_function_get_name_entity,
                           string='Concept', type='char', method='True', \
                           store=True, help='Budget concept: Company, cost '\
                          'center or client / supplier that owns the budget.'),
                'company_id': fields.related('plan_id', 'company_id',\
                                    type='many2one', relation='res.company',\
                                    string="Company"),
                'plan_level': fields.related('plan_id', 'level',\
                                    type='char', store=True, string="Type"),
                'plan_level_dec': fields.function(_function_get_level_desc, \
                              method=True, type='char', string='Type', \
                              help='Type: Budget Plan or General Budget Plan'),
    }
    _order = 'code desc,datetime desc'
    _rec_name = 'code'
    _defaults = {
                 'datetime': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
                 'user_id': lambda s, cr, u, c: u,
    }

df_budget_plan_historic_change_state()

class df_budget_plan_historic_rejected(osv.osv):

    """
    Class for budget planning historic rejected.

    Represent information relating to the history of schemes rejected,when it
    rejects a plan saves a version in the historic.

    :param tight: A tight plan only has generic indicators and no tight
                  can have all indicators.
                  Allowed values: True and False
    :type tight: boolean

    :param code: Code that identifies the plan, must be unique and
                        supports a alphanumeric character string.
                 Allowed values: Alphanumeric character string.
    :type code: char

    :param year: Year of budget plan.
                 Allowed values: Valid year
    :type year: char

    :param description: Description of budget plan.
    :type description: text

    :param bunched: Indicates whether the plan has grouped the sons plans.
                    When sons plans are grouped the budget of plan is
                    formed by the summation of the sons plans.
                Allowed values: True or False
    :type bunched: boolean

    :param disaggregate: In an disaggregated plan begins to be budgeted for the
                        first level indicators, whose budget is disaggregated
                        in the last level indicators. In an not disaggregated
                        the budget of last level indicators consolidates or
                        group at higher levels, is the reverse process.
                        Allowed values: True or False
    :type disaggregate: boolean

    :param datetime: Date and time that the plan is rejected.
                     Allowed values: Date and Time.
    :type datetime: datetime

    :param period: Monthly: budget is planned by indicators in each of the
                        months of the year. Annual: The budget is planned
                        annually.
                   Allowed values: [monthly, annual]
    :type period: selection

    :param measuring_unit: Measuring unit in which the budget says.
                           Allowed values: [$, thousands, millions]
    :type measuring_unit: selection

    :param level: Type: Budget Plan or General Budget Plan.
                  Allowed values: [budget_plan, general_budget_plan]
    :type level: selection

    :param historic_plan_indicator_ids: Plan Indicators.
    :type historic_plan_indicator_ids: one2many

    :param plan_id: Budget Plan.
    :type plan_id: many2one

    :param currency_id: Currency of budget plan.
    :type currency_id: many2one

    :param company_id: Company for the plan, is always the company of user who
                        is logged.
    :type company_id: many2one

    :param analytic_account_id: Select whether the plan is for a cost center, are
                        analytic accounts representing departments, projects or
                        other structures within the company.
    :type analytic_account_id: many2one

    :param partner_id: Select whether the plan is for a customer or a supplier.
    :type partner_id: many2one

    :param user_id: User rejects the plan.
    :type user_id: many2one

    :param entity: Budget concept: Company, cost center or client /
                   supplier that owns the budget.
    :type entity: function

    Related views:
      View:
        Name: df.budget.plan.historic.rejected.form.view
        Type: form
        Redefines:
        Type redefinition:
      View:
        Name: df.budget.plan.historic.rejected.tree.view
        Type: tree
        Redefines:
        Type redefinition:
      View:
        Name: df.budget.plan.historic.rejected.search.view
        Type: search
        Redefines:
        Type redefinition:
    """

    def _function_get_name_entity(self, cr, uid, ids, field, arg,context=None):
        """
        Obtain the Entity name: Company, cost center or client supplier.

        :param ids: List id to which they will get the description of the entity.
        :type ids: List of integers.

        :param field: Name of the field that is applied to the function.
        :type field: char

        :param arg: Arguments that are passed as parameters to the function
                    for calculating.
        :type arg: list

        :return: Dictionary with the identifiers passed as parameter with
                     their respective values. The structure is as follows:
                     {1: 'Entity Name 1'
                      2: 'Entity Name 2'}
        :rtype: dictionary

        """
        res = {}
        for plan in self.browse(cr, uid, ids, context=context):
            entity_type = ''
            if plan.partner_id:
                entity_type = 'partner_id'
            elif plan.company_id:
                entity_type = 'company_id'
            res[plan.id] = plan[entity_type][plan[entity_type]['_rec_name']]
        return res

    _name = 'df.budget.plan.historic.rejected'
    _description = 'Historic Rejected Plan'
    _rec_name = 'code'
    _columns = {
                'tight': fields.boolean('Tight', required=True,
                                        help='A tight plan only has generic'\
                                        ' indicators and no tight can have'\
                                        ' all indicators'),

                'code': fields.char('Code', size=85, required=True,\
                                help='Code that identifies the plan, must be '\
                                'unique and supports a alphanumeric character'\
                                ' string.'),

                'year': fields.char('Year', size=4, required=True,\
                                help='Year of budget plan.'),

                'description': fields.text('Description',
                                help='Description of budget plan.'),

                'bunched': fields.boolean('Bunched', required=True,
                                help='Indicates whether the plan has grouped'\
                                ' the sons plans. When sons plans are grouped'\
                                ' the budget of plan is formed by the '\
                                'summation of the sons plans.'),

                'disaggregate': fields.boolean('Disaggregate', required=True,
                                help='In an disaggregated plan begins to be '\
                                'budgeted for the first level indicators, '\
                                'whose budget is disaggregated in the last '\
                                'level indicators. In an not disaggregated '\
                                'the budget of last level indicators '\
                                'consolidates or group at higher levels, is '\
                                'the reverse process.'),

                'datetime': fields.datetime(string='Date', required=True,
                                readonly=True, help='Date and time that the '\
                                'plan is rejected'),

                'period': fields.selection(PERIOD, 'Period', required=True,
                                help='Monthly: budget is planned by '\
                                'indicators in each of the months of the '\
                                'year. Annual: The budget is planned '\
                                'annually.'),

                'measuring_unit': fields.selection(MEASURING_UNIT, \
                                'Measuring unit', required=True, \
                                help='Measuring unit in which the budget '\
                                    'says.'),

                'level': fields.selection(PLAN_LEVEL, 'Type', required=True,
                              help='Type: Budget Plan or General Budget Plan'),

                'historic_plan_indicator_ids':
                  fields.one2many('df.budget.plan.historic.rejected.indicator',
                              'plan_historic_rejected_id', \
                              'Indicators', help='Plan Indicators', \
                                                  ondelete='cascade',\
                                                  context={'currency':'base'}),

                'historic_indicator_ids':fields.many2many('df.indicator', \
                                     'df_budget_plan_historic_indicator_rel', \
                                     'plan_id', 'indicator_id', 'Indicators', \
                                     help='Indicators'),

                'plan_id': fields.many2one('df.budget.plan', 'Budget Plan',
                                             select=True, ondelete='set null'),

                'currency':fields.many2one('res.currency', 'Currency',
                               required=True, select=True, \
                               help='Currency of budget plan.'),

                'company_id': fields.many2one('res.company', 'Company',
                                select=True, \
                                help='Company for the plan, is always the '\
                                 'company of user who is logged.'),

                'analytic_account_id': fields.many2one(\
                                'account.analytic.account', 'Cost center', \
                                select=True,
                                help='Select whether the plan is for a cost '\
                                'center, are analytic accounts representing '\
                                'departments, projects or other structures '\
                                'within the company.'),

                'partner_id': fields.many2one('res.partner', \
                                'Customer/Provider', select=True, \
                                help='Select whether the plan is for a '\
                                 'customer or a supplier.'),

                'user_id': fields.many2one('res.users', 'User', required=True,
                                readonly=True, help='User rejects the plan'),

                'entity': fields.function(_function_get_name_entity, \
                                string='Concept', type='char', method='True', \
                                store=True, help='Budget concept: Company, '\
                                'cost center or client / supplier that owns '\
                                'the budget.'),

    }

    _defaults = {
                 'datetime': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
                 'user_id': lambda s, cr, u, c: u,
    }
    _order = 'datetime desc,code desc'

df_budget_plan_historic_rejected()

class df_budget_plan_historic_rejected_indicator(osv.osv):

    """
    Class for budget plan historic rejected indicator.

    Represent information on the monthly values ​​and Annual indicators that make
    up a Plan History.

    :param january: Budget of january month.
    :type january: float

    :param february: Budget of february month.
    :type february: float

    :param march: Budget of march month.
    :type march: float

    :param april: Budget of april month.
    :type april: float

    :param may: Budget of may month.
    :type may: float

    :param june: Budget of june month.
    :type june: float

    :param july: Budget of july month.
    :type july: float

    :param august: Budget of august month.
    :type august: float

    :param september: Budget of september month.
    :type september: float

    :param october: Budget of october month.
    :type october: float

    :param november: Budget of november month.
    :type november: float

    :param december: Budget of december month.
    :type december: float

    :param total_annual: Budget annual.
    :type total_annual: float

    :param plan_historic_rejected_id: Rejected Plan.
    :type plan_historic_rejected_id: many2one

    :param indicator_id: Indicator.
    :type indicator_id: many2one

    :param type: Type of indicator.
    :type type: related

    :param currency_id: Currency of Historic Plan Indicator
    :type currency_id: many2one
    """

    _name = 'df.budget.plan.historic.rejected.indicator'
    _description = 'Plan Indicators'
    _columns = {
                'january': fields.float('January', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of january month'),

                'february': fields.float('February', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of february month'),

                'march': fields.float('March', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of march month'),

                'april': fields.float('April', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of april month'),

                'may': fields.float('May', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of may month'),

                'june': fields.float('June', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of june month'),

                'july': fields.float('July', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of july month'),

                'august': fields.float('August', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of august month'),

                'september': fields.float('September', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of september month'),

                'october': fields.float('October', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of october month'),

                'november': fields.float('November', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of november month'),

                'december': fields.float('December', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget of december month'),

                'total_annual': fields.float('Total', \
                          digits_compute=dp.get_precision('Budget Planning'), \
                          help='Budget annual'),

                'plan_historic_rejected_id': fields.many2one(\
                        'df.budget.plan.historic.rejected', 'Rejected Plan', \
                        select=True, required=True, ondelete='cascade'),

                'indicator_id': fields.many2one('df.indicator', 'Indicator',
                                                   select=True, required=True),
                'type': fields.related('indicator_id', 'type',\
                                      relation='df.indicator', type='char',\
                                      string="Type of indicator"),
                'currency_id': fields.many2one('res.currency', 'Currency', \
                                 required=True, select=True, \
                                 help='Currency of Historic Plan Indicator.'),

    }
df_budget_plan_historic_rejected_indicator()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
