# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
import time, netsvc
from tools.translate import _
from df_budget_planning.df_constant import MONTH
from df_budget_planning_area.df_budget_planning_area import _get_budget_areas


class df_budget_plan_area_wizard(osv.osv_memory):

    """
    Wizard to create a plan from the budget-related areas.

    The plan is create from the real of execution of the indicators in these
    areas in one year.

    :param area: To select the area. Are the integration modules of
                budget-related areas installed. Is the area from which will get
                the real of execution.
                Allowed values: [('df.budget.plan.contract','Contracting'),
                             ('df.budget.plan.purchase','Purchases'),
                             ('df.budget.plan.sales','Sales'),
                             ('df.budget.plan.invoice','Invoicing'),
                             ('df.budget.plan.finance','Finance'),
                             ('df.budget.plan.accounting','Accounting')]
    :type area: selection

    :param code: Code that identifies the plan, must be unique and supports
                a alphanumeric character string.
    :type code: char

    :param year: Year to get Execution(Real).
    :type year: char

    :param year_plan: Year for plan that is created.
    :type year_plan: char

    :param currency: Currency to get Execution(Real). Is the same currency for
                     the plan that is created.
    :type currency: many2one(res.currency)

    :param partner_id: Customer/Provieder. Select if the plan is for a customer
                      or a supplier.
    :type partner_id: many2one(res.partner)

    :param analytic_account_id: Cost center. Select if the plan is for a cost
                               center, are analytic accounts representing
                               departments, projects or other structures within
                               the company.
    :type analytic_account_id: many2one(account.analytic.account)

    :param indicator_ids: Indicators to use in the plan to create. For this
                         indicators is to get the Execution(Real) from
                         budget-related areas.
    :type indicator_ids: many2many(df.indicator)

    Related views:
      View:
        Name: df.budget.plan.area.wizard.form.view
        Type: form
        Redefines:
        Type redefinition:

    """
    _name = 'df.budget.plan.area.wizard'
    _description = 'Budget plan from areas'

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

    def onchange_area(self, cr, uid, ids, area, context=None):
        """
        Function to call when change area for overwrite the domain of
        fields partner_id and indicator_ids.

        :param area: Area selected.
        :type area: string

        :return: Dictionary with values and domain for partner_id and
                indicator_ids. The structure is the following:
                {'value': {'partner_id': ''},
                 'domain': {'partner_id': [('customer', '=', True),
                                           ('supplier', '=', False)],
                            'indicator_ids': [('type', '=', 'normal'),
                                                 ('active', '=', True)]}
                }
        :rtype: Dictionary

        """
        if context is None:
            context = {}
        domain_ind = [('type', '=', 'normal'), ('active', '=', True)]
        if area == 'df.budget.plan.sales':
            domain_ind.append(('income', '=', True))
            return {'value': {'partner_id': ''},
                    'domain': {'partner_id': [('customer', '=', True),
                                                    ('supplier', '=', False)],
                               'indicator_ids': domain_ind}
                 }
        elif area == 'df.budget.plan.purchase':
            domain_ind.append(('outcome', '=', True))
            return {'value': {'partner_id': ''},
                    'domain': {'partner_id': [('supplier', '=', True),
                                                    ('customer', '=', False)],
                               'indicator_ids': domain_ind}
                 }
        elif area == 'df.budget.plan.payroll':
            domain_ind.append(('outcome', '=', True))
            return {'value': {'partner_id': ''},
                    'domain': {'partner_id': ['|', ('customer', '=', True),
                                                      ('supplier', '=', True)],
                               'indicator_ids': domain_ind}
                 }
        else:
            return {'value': {'partner_id': ''},
                    'domain': {'partner_id': ['|', ('customer', '=', True),
                                                      ('supplier', '=', True)],
                               'indicator_ids': domain_ind}
                 }

    def onchange_year_valid(self, cr, uid, ids, year, context=None):
        """
        Function to call when change year and year_plan field.

        This function is to validate that value correspond to valid year.

        :param year: Year introduce by the user, that must be validate.
        :type year: integer

        """
        if len(year) != 4:
            raise osv.except_osv(_('ATTENTION:'),
                             _('The year is not valid, only supports 4-digit '\
                       'numbers. Ex. %d, %d.') % (2000, 2004))

    def create_budget_plan(self, cr, uid, ids, context=None):
        """
        Create a plan from the real of execution of the indicators in one
        area.

        From wizard come the values of area, year, currency, partner and
        analytic account and indicators for get real of execution. After create
        the plan then show the form view with the created budget plan in draft
        state.

        :return: Dictionary that represent the action of type
                ir.actions.act_window to launch the form view of budget plan.
        :rtype: Dictionary

        """
        if context is None:
            context = {}
        wizard_form = self.browse(cr, uid, ids[0], context)

        area = wizard_form.area
        #area = 'df.budget.plan.area'

        year = wizard_form.year
        year_plan = wizard_form.year_plan
        currency_id = wizard_form.currency.id
        partner_id = wizard_form.partner_id.id if wizard_form.partner_id.id \
                                                                      else None
        analytic_account_id = wizard_form.analytic_account_id.id if \
                                  wizard_form.analytic_account_id.id else None
        code = wizard_form.code
        indicators = wizard_form.indicator_ids
        indicators_ids = [indicator.id for indicator in indicators]
        if len(indicators_ids) == 0:
            raise osv.except_osv(_('ATTENTION:'), _('Select at least one '\
                                                                'indicators.'))

        result = self.pool.get('df.budget.plan').search(cr, uid,
                                                         [('code', '=', code)])
        if len(result) > 0:
            raise osv.except_osv(_('ATTENTION:'),
                         _('There is already a plan with the code: %s') % code)

        company_id = self.pool.get('res.company')._company_default_get(cr, \
                                        uid, 'df.budget.plan', context=context)

        leaft_indicators = self.pool.get(area).get_real_values_to_plan(cr, \
                                     uid, int(year), currency_id, company_id, \
                                     indicators_ids, \
                                     analytic_account_id=analytic_account_id, \
                                     partner_id=partner_id, context=context)

        new_tree = self.pool.get('df.budget.plan').associate_indicators(cr, \
                              uid, indicators_ids, False, currency_id, context)

        if len(new_tree) == 0:
            raise osv.except_osv(_('ATTENTION:'),
                                         _('Select at least one indicators.'))

        for indicator in leaft_indicators:
            for intree in new_tree:
                if intree[2]['indicator_id'] == indicator:
                    for m in MONTH:
                        intree[2][m] = leaft_indicators[indicator][m]

        context['form'] = 'plan'
        context['level'] = 'budget_plan'
        view = 'df_budget_plan_form_view'

        context['action_clonar'] = True
        create_plan = self.pool.get('df.budget.plan').create(cr, uid,
        {'tight': False,
         'period': 'monthly',
         'code': code,
         'year': year_plan,
         'currency': currency_id,
         'description': "",
         'bunched': False,
         'disaggregate': False,
         'level': 'budget_plan',
         'plan_indicator_ids': new_tree,
         'indicator_ids': [(6, 0, indicators_ids)],
         'company_id': company_id,
         'partner_id': partner_id if partner_id else None,
         'analytic_account_id': analytic_account_id if analytic_account_id\
                                                                     else None
         }, context)

        wf_service = netsvc.LocalService("workflow")
        wf_service.trg_validate(uid, 'df.budget.plan', create_plan, \
                                                       'budget_plan_draft', cr)

        self.pool.get('df.budget.plan').calculate_indicators(cr, uid,
                                                        [create_plan], context)
        return dict({
            'view_type': 'form',
            'res_id': create_plan,
            'view_mode': 'tree,form',
            'res_model': 'df.budget.plan',
            'type': 'ir.actions.act_window',
            'nodestroy': True,
        },
        context={'form': context['form']},
        domain=[('level', '=', context['level'])],
        views=[(self.pool.get('ir.model.data').get_object_reference(cr, uid,
                     'df_budget_planning', view)[1], 'form'), (False, 'tree')])

    _defaults = {
        'year': time.strftime('%Y'),
        'year_plan': str(int(time.strftime('%Y')) + 1),
        'currency': lambda self, cr, uid, context: self.\
                        pool.get('res.company').browse(cr, uid, self.pool.\
                        get('res.users').browse(cr, uid, uid).company_id._id).\
                        currency_id._id
    }

    _columns = {
            'area': fields.selection(_get_areas, 'Area', required=True,
                                help='Area from which will get the real'\
                                      ' executed'),
            'code': fields.char('Code', size=85, required=True, \
                                help='Code that identifies the plan, must be '\
                                'unique and supports a alphanumeric character'\
                                ' string.'),
            'year': fields.char('Year for real', size=4, required=True, \
                                            help='Year for get real executed'),
            'year_plan': fields.char('Year for plan', size=4, required=True, \
                                                         help='Year for plan'),
            'currency': fields.many2one('res.currency', 'Currency',
                        required=True),
            'partner_id': fields.many2one('res.partner', 'Customer/Provider',
                               select=True, help='Select whether the plan is '\
                               'for a customer or a supplier.'),
            'analytic_account_id': fields.many2one('account.analytic.account',
                               'Cost center', select=True, \
                               help='Select whether the plan is for a cost '\
                               'center, are analytic accounts representing '\
                               'departments, projects or other structures '\
                               'within the company.'),
            'indicator_ids': fields.many2many('df.indicator',\
                              'df_budget_plan_area_wizard_indicator_rel',\
                              'df_budget_plan_area_wizard_id', 'indicator_id',\
                              'Indicators', help='Indicators'),
    }

df_budget_plan_area_wizard()
