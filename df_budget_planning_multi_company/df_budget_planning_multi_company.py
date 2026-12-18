# -*- coding: utf-8 -*-
from osv import fields, osv


class df_budget_plan(osv.osv):

    """
    Class for inheritance of model df.budget.plan.
    To add fields for work in Multi Company environment in budget planning.

    Inheritances:
      Type of inheritance: Traditional
      Inherited model: df.budget.plan

    :param consolidated: If set to true in a general budget plan indicate
                        grouping or consolidation of the General Budget Plans
                        of the base units or childs companies.
                        If set to false then indicate grouping or consolidation
                        of the plans of same company.
    :type consolidated: boolean

    :param domain_general_plans_multi_company: String in list form with ids of
                 plans. This field is use in a domain to select the plans to
                 group or consolidate in the general budget plan.
    :type domain_general_plans_multi_company: function-> string

    Related views:
      View:
        Name: df.general.budget.plan.form.view.inherit
        Type: form
        Redefines: df.general.budget.plan.form.view in df_budget_planning
                  module
        Type redefinition: Add
      View:
        Name: df.general.budget.plan.search.view.inherit
        Type: form
        Redefines: df.general.budget.plan.search.view in df_budget_planning
                  module.
        Type redefinition: Add
    """

    def _function_get_domain_general_plans_multi_company(self, cr, uid, ids, \
                                                     field, arg, context=None):
        """
        Determines that plans can be children of other general budget plan.

        :param ids: List of id of general plans for get his possible
                   childs plans.
        :type ids: List

        :param field: Name of field of function type that uses the function to
                     be calculated.
        :type field: List

        :param arg: Arguments send from the field to the function.
        :type arg: List

        :return: Dictionary with the identifiers(ids) of the plans
                and for each one a string in list form with ids of
                plans. The structure is the following:
                {10: '[12,14,15]'
                 15: '[16,18]'}
        :rtype: dictionary

        """

        if ids:
            mod = self.pool.get('df.budget.plan')
            res = {}
            for plan in self.browse(cr, uid, ids, context=context):

                plan_ids = mod.search(cr, uid, [('id', '!=', plan._id), ('level', '=', 'general_budget_plan' if plan.consolidated else 'budget_plan'),
                                                ('currency', '=', plan.currency._id), ('tight', '=', plan.tight),
                                                ('year', '=', plan.year), ('period', '=', plan.period), ('state', '=', 'approved'), ('partner_id','=',False)])

                p_childs = []
                for pchild in self.browse(cr, uid, plan_ids, context=context):
                    if not plan.consolidated:
                        if (plan.company_id._id == pchild.company_id._id and self._can_be_child(pchild)):
                            p_childs.append(pchild._id)
                    else:
                        if (plan.company_id._id == pchild.company_id.parent_id._id and self._can_be_child(pchild)):
                            p_childs.append(pchild._id)

                res[plan.id] = str(p_childs)

            return res

    _name = 'df.budget.plan'
    _inherit = 'df.budget.plan'

    _columns = {
                'consolidated': fields.boolean('Consolidated', required=False, help='A General Budget Plan consolidated group General Budget Plans of child companies. No consolidated group Budget Plans of self company'),
                'domain_general_plans_multi_company':fields.function(_function_get_domain_general_plans_multi_company, string='Domain_General_Plans', type='char', method='True')           
    }

df_budget_plan()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
