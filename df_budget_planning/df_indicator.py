# -*- coding: utf-8 -*-

from osv import fields, osv


class df_indicator_indicator(osv.osv):

    """
    Inheritance of model df.indicator in df_budget_planning module.

    This inheritance is for to add controllable_budget field. When this field
    is True indicate that is necessary to warn when the execution of indicator
    exceeds the budget.

    Inheritances:
      Type of inheritance: Traditional
      Inherited model: df.indicator

    :param controllable_budget: To warn when the execution of indicator exceeds
                               the budget.
    :type controllable_budget: boolean

    Related views:
      View:
        Name: df.budget.indicator.form.inherit.view
        Type: form
        Redefines: df.indicator.form.view in df_indicator module
        Type redefinition: Add. (replace, add, modify)
      View:
        Name: df.budget.indicator.tree.inherit.view
        Type: tree
        Redefines: df.indicator.tree.view in df_indicator module
        Type redefinition: Add. (replace, add, modify)
      View:
        Name: df.budget.indicator.search.inherit.view
        Type: search
        Redefines: df.indicator.search.view in df_indicator module
        Type redefinition: Add. (replace, add, modify)

    """

    _name = "df.indicator"
    _inherit = 'df.indicator'

    _columns = {
        'controllable_budget': fields.boolean('Controllable', required=True, \
                        help='To warn when the execution of indicator '\
                        'exceeds the budget'),
    }

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
