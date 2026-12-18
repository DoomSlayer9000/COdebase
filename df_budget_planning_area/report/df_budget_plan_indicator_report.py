from osv import fields,osv
from tools import float_round,drop_view_if_exists
from df_indicator.df_constant import INDICATOR_TYPE
from df_budget_planning.df_constant import PLAN_LEVEL


class df_budget_plan_indicator_report(osv.osv):

    """
    Class for Analytic Report of Budget Execution.

    This Analytic Report display Plan-Real by indicators.
    This Analytic Report get the data from a view over the tables:
    df_budget_plan, df_budget_plan_indicator and df_indicator

    :param company_id: Company of plan.
    :type company_id: many2one (res.company)

    :param code: Code that identifies the plan, must be unique and supports a
                 alphanumeric character string.
    :type code: char(85)

    :param analytic_account_id: Cost center, are analytic accounts representing
                               departments, projects or other structures within
                               the company. Only when the plan is for
                               Cost center.
    :type analytic_account_id: many2one (account.analytic.account)

    :param partner_id: Customer or supplier. Only when the plan is for a
                      Customer or supplier.
    :type partner_id: many2one (res.partner)

    :param entity: Budget concept: Company, cost center or client / supplier
                  that owns the budget.
    :type entity: char(100)

    :param level: Budget Plan or General Budget Plan.
                 Allowed values:
                               [('budget_plan', 'Budget Plan'),
                                ('general_budget_plan', 'General Budget Plan')]
    :type level: selection

    :param year: Year of budget plan.
                 Allowed values: string to represent a valid year
    :type year: char

    :param currency_id: Currency of budget plan.
    :type currency_id: many2one (res.currency)

    :param indicator_id: An indicator of plan.
    :type indicator_id: many2one (df.indicator)

    :param plan_id: Budget Plan.
    :type plan_id: many2one (df.budget.plan)

    :param january: Budget in january.
    :type january: char(16)

    :param february: Budget in february.
    :type february: char(16)

    :param march: Budget in march.
    :type march: char(16)

    :param april: Budget in april.
    :type april: char(16)

    :param may: Budget in may.
    :type may: char(16)

    :param june: Budget in june.
    :type june: char(16)

    :param july: Budget in july.
    :type july: char(16)

    :param august: Budget in august.
    :type august: char(16)

    :param september: Budget in september.
    :type september: char(16)

    :param october: Budget in october.
    :type october: char(16)

    :param november: Budget in november.
    :type november: char(16)

    :param december: Budget in december.
    :type december: char(16)

    :param total_annual: Budget in total annual.
    :type total_annual: char(16)

    :param real_january: Execution of budget in january.
    :type real_january: char(16)

    :param real_february: Execution of budget in february.
    :type real_february: char(16)

    :param real_march: Execution of budget in march.
    :type real_march: char(16)

    :param real_april: Execution of budget in april.
    :type real_april: char(16)

    :param real_may: Execution of budget in may.
    :type real_may: char(16)

    :param real_june: Execution of budget in june.
    :type real_june: char(16)

    :param real_july: Execution of budget in july.
    :type real_july: char(16)

    :param real_august: Execution of budget in august.
    :type real_august: char(16)

    :param real_september: Execution of budget in september.
    :type real_september: char(16)

    :param real_october: Execution of budget in october.
    :type real_october: char(16)

    :param real_november: Execution of budget in november.
    :type real_november: char(16)

    :param real_december: Execution of budget in december.
    :type real_december: char(16)

    :param real_total_annual: Execution of budget in the year.
    :type real_total_annual: char(16)

    :param type: Select the type of indicator. Normal: The indicator is leaf,
                 can not have children and can be associated with products and
                 planned in the budget. View: The indicator is not leaf and can
                not be associated with products. Have children associated.
               Allowed values: [('view','View'), ('normal','Normal')]
    :type type: selection

    :param controllable_budget: To warn when the execution of indicator exceeds
                               the budget.
    :type controllable_budget: boolean

    :param income: True if the indicator is income else False.
    :type income: boolean

    :param outcome: True if the indicator is outcome else False.
    :type outcome: boolean

    :param overdrawn: Get value 1 if indicator is overdrawn else 0.
                     If the indicator is overdrawn the Real > Plan.
                     Allowed values: 1 or 0
    :type overdrawn: integer

    Related views:
      View:
        Name: df.plan.ind.real.report.tree.view
        Type: tree
        Redefines:
        Type redefinition:

    """

    _name = "df.budget.plan.indicator.report"
    _description = "Analytic Report of Budget-Real Execution"
    _auto = False

    def read_group(self, cr, uid, domain, fields, groupby, offset=0, \
                                      limit=None, context=None, orderby=False):
        """
        Overwrite read_group method of of BaseModel.

        For to add domain by company_id and order by year descendent.

        Please see the description of the :py:meth:`~BaseModel.read_group`.

        """
        # if first group only get company of user
        if groupby == ['year', 'currency_id', 'entity', 'code']:
            user_company_id = self.pool.get('res.users').browse(cr, uid, uid).\
                                      company_id.id
            domain.append(('company_id', '=', user_company_id))
        orderby = 'year desc'
        res = super(df_budget_plan_indicator_report, self).read_group(cr, uid,\
                      domain, fields, groupby, offset, limit, context, orderby)

        return res

    def read(self, cr, uid, ids, fields=None, context=None, \
                                                         load='_classic_read'):
        """
        Overwrite read method of BaseModel. Please see the description of the
        :py:meth:`~BaseModel.read`.

        It is to read values of execution from the different modules or areas
        such as:
        * Contracting
        * Sales
        * Purchase
        * Invoice
        * Finance
        * Payroll
        * Accounting.

        This method call to get_real_indicators to get the real of executions
        of indicators from areas.

        """
        if context is None:
            context = {}
        res = super(df_budget_plan_indicator_report, self).read(cr, uid, ids, \
                                                               fields, context)
        group_by = context.get('group_by')
        if group_by is not None and len(group_by) == 0:  # no group
            #push in the context the year and currency and analitic account
            args = context.get('domain_plan_real')
            for arg in args:
                if arg[0] == 'currency_id':
                    context['currency_id_for_real'] = arg[2]
                elif arg[0] == 'year':
                    context['year'] = arg[2]

            if res[0]['analytic_account_id']:  # Es para una cuenta analitica
                context['analytic_account_id'] = res[0]['analytic_account_id'][0]
            elif res[0]['partner_id']:  # Es para un Cliente/Proveedor
                context['partner_id'] = res[0]['partner_id'][0]
            context['company_id'] = res[0]['company_id'][0]

            obj = self.pool.get('df.budget.plan.indicator')
            res_real = obj.get_real_indicators(cr, uid, ids, context)

            id_plan = res[0]['plan_id'][0]
            plan = self.pool.get('df.budget.plan').browse(cr, uid, id_plan)
            precision = plan.decimal_precision
            f_dp = '{0:.' + str(precision) + 'f}'

            for ind in res:
                id_ind = ind['id']
                res_real_value = res_real[id_ind]

                if(res_real_value['real_january'] > ind['january'] or \
                   res_real_value['real_february'] > ind['february'] or \
                   res_real_value['real_march'] > ind['march'] or \
                   res_real_value['real_april'] > ind['april'] or \
                   res_real_value['real_may'] > ind['may'] or \
                   res_real_value['real_june'] > ind['june'] or \
                   res_real_value['real_july'] > ind['july'] or \
                   res_real_value['real_august'] > ind['august'] or \
                   res_real_value['real_september'] > ind['september'] or \
                   res_real_value['real_october'] > ind['october'] or \
                   res_real_value['real_november'] > ind['november'] or \
                   res_real_value['real_december'] > ind['december'] or \
                   res_real_value['real_total_annual'] > ind['total_annual']):
                    ind['overdrawn'] = 1
                else:
                    ind['overdrawn'] = 0

                ind['real_january'] = f_dp.format(float_round(res_real_value['real_january'], precision))
                ind['real_february'] = f_dp.format(float_round(res_real_value['real_february'],precision))
                ind['real_march'] = f_dp.format(float_round(res_real_value['real_march'],precision))
                ind['real_april'] = f_dp.format(float_round(res_real_value['real_april'],precision))
                ind['real_may'] = f_dp.format(float_round(res_real_value['real_may'],precision))
                ind['real_june'] = f_dp.format(float_round(res_real_value['real_june'],precision))
                ind['real_july'] = f_dp.format(float_round(res_real_value['real_july'],precision))
                ind['real_august'] = f_dp.format(float_round(res_real_value['real_august'],precision))
                ind['real_september'] = f_dp.format(float_round(res_real_value['real_september'],precision))
                ind['real_october'] = f_dp.format(float_round(res_real_value['real_october'],precision))
                ind['real_november'] = f_dp.format(float_round(res_real_value['real_november'],precision))
                ind['real_december'] = f_dp.format(float_round(res_real_value['real_december'],precision))
                ind['real_total_annual'] = f_dp.format(float_round(res_real_value['real_total_annual'],precision))

                ind['january'] = f_dp.format(float_round(ind['january'],precision))
                ind['february'] = f_dp.format(float_round(ind['february'],precision))
                ind['march'] = f_dp.format(float_round(ind['march'],precision))
                ind['april'] = f_dp.format(float_round(ind['april'],precision))
                ind['may'] = f_dp.format(float_round(ind['may'],precision))
                ind['june'] = f_dp.format(float_round(ind['june'],precision))
                ind['july'] = f_dp.format(float_round(ind['july'],precision))
                ind['august'] = f_dp.format(float_round(ind['august'],precision))
                ind['september'] = f_dp.format(float_round(ind['september'],precision))
                ind['october'] = f_dp.format(float_round(ind['october'],precision))
                ind['november'] = f_dp.format(float_round(ind['november'],precision))
                ind['december'] = f_dp.format(float_round(ind['december'],precision))
                ind['total_annual'] = f_dp.format(float_round(ind['total_annual'],precision))

        return res

    def search(self, cr, uid, args, offset=0, limit=None, order=None, \
                                                    context=None, count=False):
        """
        Overwrite search method of BaseModel. Please see the description of the
        :py:meth:`~BaseModel.search`.

        It is to add in the context the arguments for search.This arguments are
        used in read method.

        """
        if context is None:
            context = {}
        context['domain_plan_real'] = args
        res = super(df_budget_plan_indicator_report, self).search(cr, uid, \
                                    args, offset, limit, order, context, count)
        return res

    _columns = {
        'company_id': fields.many2one('res.company', 'Company', \
                                  help='Company', readonly=True, select=True),
        'code': fields.char('Code', size=85, required=True, \
                                help='Code that identifies the plan, must be '\
                                'unique and supports a alphanumeric character'\
                                ' string.'),
        'analytic_account_id': fields.many2one('account.analytic.account', \
                                'Cost center', select=True,\
                                help='Analytic accounts representing '\
                                'departments, projects or other structures '\
                                'within the company.'),
        'partner_id': fields.many2one('res.partner',\
                                'Customer/Supplier', select=True,\
                                 help='Customer/Supplier.'),
        'entity': fields.char('Year', size=100, readonly=True, \
                             help='Budget concept: Company, cost'\
                                  ' center or client / supplier that '\
                                  'owns the budget.'),
        'level': fields.selection(PLAN_LEVEL, 'Type', required=True,\
                              help='Type: Budget Plan or General Budget Plan'),
        'year': fields.char('Year', size=4, readonly=True, help='Year'),
        'currency_id': fields.many2one('res.currency', 'Currency', \
                                  help='Currency', readonly=True, select=True),
        'indicator_id': fields.many2one('df.indicator', 'Indicator', \
                                 readonly=True, select=True, help='Indicator'),
        'plan_id': fields.many2one('df.budget.plan', 'Plan', \
                                 readonly=True, select=True, help='Plan'),
        'january': fields.char('January', size=16, readonly=True),
        'february': fields.char('February', size=16, readonly=True),
        'march': fields.char('March', size=16, readonly=True),
        'april': fields.char('April', size=16, readonly=True),
        'may': fields.char('May', size=16, readonly=True),
        'june': fields.char('June', size=16, readonly=True),
        'july': fields.char('July', size=16, readonly=True),
        'august': fields.char('August', size=16, readonly=True),
        'september': fields.char('September', size=16, readonly=True),
        'october': fields.char('October', size=16, readonly=True),
        'november': fields.char('November', size=16, readonly=True),
        'december': fields.char('December', size=16, readonly=True),
        'total_annual': fields.char('Total', size=16, readonly=True),

        'real_january': fields.char('R.JAN', size=16, readonly=True),
        'real_february': fields.char('R.FEB', size=16, readonly=True),
        'real_march': fields.char('R.MAR', size=16, readonly=True),
        'real_april': fields.char('R.APR', size=16, readonly=True),
        'real_may':  fields.char('R.MAY', size=16, readonly=True),
        'real_june': fields.char('R.JUN', size=16, readonly=True),
        'real_july': fields.char('R.JUL', size=16, readonly=True),
        'real_august': fields.char('R.AUG', size=16, readonly=True),
        'real_september': fields.char('R.SEP', size=16, readonly=True),
        'real_october': fields.char('R.OCT', size=16, readonly=True),
        'real_november': fields.char('R.NOV', size=16, readonly=True),
        'real_december': fields.char('R.DEC', size=16, readonly=True),
        'real_total_annual': fields.char('R.ANNUAL', size=16, readonly=True),

        'parent_left': fields.integer('Parent left', readonly=False),
        'type': fields.selection(INDICATOR_TYPE, 'Type', readonly=True, \
                        help='Normal: The indicator is leaf, can not have'\
                        ' children and can be associated with products and'\
                        ' planned in the budget. View: The indicator is not'\
                        ' leaf and can not be associated with products. Have'\
                        ' children associated.'),
        'controllable_budget': fields.boolean('Controllable', readonly=True, \
                        help='To warn when the execution of indicator '\
                        'exceeds the budget'),
        'income': fields.boolean('Income', readonly=True, \
                        help='Select whether the indicator is income'),
        'outcome': fields.boolean('Outcome', readonly=True, \
                        help='Select whether the indicator is outcome'),
        'overdrawn': fields.integer('Overdrawn', size=1, readonly=True),
    }

    _order = 'parent_left'

    def init(self, cr):
        drop_view_if_exists(cr, 'df_budget_plan_indicator_report')
        cr.execute("""
            create or replace view df_budget_plan_indicator_report as (
                select
                    min(bpi.id) as id,
                    bp.company_id,
                    bp.code,
                    bp.analytic_account_id,
                    bp.partner_id,
                    bp.entity,
                    bp.level,
                    bp.year,
                    bpi.currency_id,
                    bpi.indicator_id,
                    bpi.plan_id,
                    bpi.january,
                    0.00 as real_january,
                    bpi.february,
                    0.00 as real_february,
                    bpi.march,
                    0.00 as real_march,
                    bpi.april,
                    0.00 as real_april,
                    bpi.may,
                    0.00 as real_may,
                    bpi.june,
                    0.00 as real_june,
                    bpi.july,
                    0.00 as real_july,
                    bpi.august,
                    0.00 as real_august,
                    bpi.september,
                    0.00 as real_september,
                    bpi.october,
                    0.00 as real_october,
                    bpi.november,
                    0.00 as real_november,
                    bpi.december,
                    0.00 as real_december,
                    bpi.total_annual,
                    0.00 as real_total_annual,
                    bpi.parent_left,
                    ind.type,
                    ind.controllable_budget,
                    ind.income,
                    ind.outcome,
                    0 as overdrawn
                from (df_budget_plan bp inner join df_budget_plan_indicator bpi
                      on (bp.id=bpi.plan_id)) inner join df_indicator ind 
                      on (bpi.indicator_id=ind.id)
                where bp.state = 'approved' 
                group by
                    bp.company_id,
                    bp.code,
                    bp.analytic_account_id,
                    bp.partner_id,
                    bp.entity,
                    bp.level,
                    bp.year,
                    bpi.currency_id,
                    bpi.indicator_id,
                    bpi.plan_id,
                    bpi.january,
                    bpi.february,
                    bpi.march,
                    bpi.april,
                    bpi.may,
                    bpi.june,
                    bpi.july,
                    bpi.august,
                    bpi.september,
                    bpi.october,
                    bpi.november,
                    bpi.december,
                    bpi.total_annual,
                    bpi.parent_left,
                    ind.type,
                    ind.controllable_budget,
                    ind.income,
                    ind.outcome
                order by bpi.parent_left
            )
        """)
df_budget_plan_indicator_report()
