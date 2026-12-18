# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _


class df_budget_plan_restore_historic_rejected(osv.osv_memory):

    """
    Restore from historic rejected budget plan.

    :param code: New Code
                 Allowed values: Alphanumeric character string
    :type code: char

    :param state: State.
                  Allowed values: ('restore')
    :type state: selection

    Related views:
      View:
        Name: df.budget.plan.restore.historic.rejected.form
        Type: form
        Redefines:
        Type redefinition:
    """
    _name = 'df.budget.plan.restore.historic.rejected'
    _description = "Restore Budget Plan rejected"

    def restore_plan(self, cr, uid, ids, context=None):

        """
        Restores a plan from the historic.

        :param ids: The plan ids to restore.
        :type ids: list

        :return: Dictionary with the action to executed by openerp.
                 The structure is as follows:

                 { 'view_type': 'form',
                   'res_id': restore_plan_id,
                   'view_mode': 'tree,form',
                   'res_model': 'df.budget.plan',
                   'type': 'ir.actions.act_window',
                   'nodestroy': True}
        :rtype: dictionary

        """
        code = self.browse(cr, uid, ids, context)[0].code
        result = self.pool.get('df.budget.plan').search(cr, uid,
                                                         [('code', '=', code)])
        if len(result) > 0:
            raise osv.except_osv(_('ATTENTION:'),
                         _('There is already a plan with the code: %s') % code)
        plan = self.pool.get('df.budget.plan.historic.rejected').browse(cr,uid,
                                         context['active_ids'], context)[0]
        indicator_ids = []
        indicator_value_ids = []
        for indicator in plan.historic_plan_indicator_ids:
            if indicator.indicator_id.type == 'normal':
                indicator_ids.append(indicator.indicator_id.id)
            indicator_value_ids.append((0, 0, {
                        'indicator_id': indicator.indicator_id.id,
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
                        'total_annual': indicator.total_annual}))

        indicator_ids = [(6, 0, indicator_ids)]

        context['form'] = 'plan'
        context['level'] = 'budget_plan'
        view = 'df_budget_plan_form_view'
        context['action_clonar'] = True

        restore_plan_id = self.pool.get('df.budget.plan').create(cr, uid,
                        {'tight': plan.tight,
                         'period': plan.period,
                         'code': code,
                         'year': plan.year,
                         'currency': plan.currency._id,
                         'description': plan.description,
                         'bunched': plan.bunched,
                         'disaggregate': plan.disaggregate,
                         'level': plan.level,
                         'plan_indicator_ids': indicator_value_ids,
                         'indicator_ids': indicator_ids,
                         'company_id': plan.company_id._id,
                         'analytic_account_id': plan.analytic_account_id._id,
                         'partner_id': plan.partner_id._id
                         }, context)

        action = dict({
            'view_type': 'form',
            'res_id': restore_plan_id,
            'view_mode': 'tree,form',
            'res_model': 'df.budget.plan',
            'type': 'ir.actions.act_window',
            'nodestroy': True
        })

        action.update(context={'form': context['form']})
        action.update(domain=[('level', '=', context['level'])])
        view_id = self.pool.get('ir.model.data').get_object_reference(cr, uid,
                                               'df_budget_planning', view)[1]
        action.update(views=[(view_id, 'form'), (False, 'tree')])
        return action

    _columns = {
        'code': fields.char('Code', size=85, required=True, help='New Code'),
        'state': fields.selection([('restore', 'Restore')], 'state',
                                                                 readonly=True)
    }

    _defaults = {
        'state': lambda *a: 'restore',
    }

df_budget_plan_restore_historic_rejected()
