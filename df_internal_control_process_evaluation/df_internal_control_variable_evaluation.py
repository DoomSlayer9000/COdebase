'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields
from tools.translate import _

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_variable_evaluation(osv.osv):
    """Variable of Evaluation"""
    _name = 'df.internal.control.variable.evaluation'
    _inherit = 'df.internal.control.variable.evaluation'
    _description = 'Variable of Evaluation'

    def _function_get_all_data(self, cr, uid, ids, field_name=None, arg=False, context=None):
        if not len(ids):
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['subprocess_id'])
        for read in reads:
            search_values_ids = self.\
                    onchange_subprocess_search(cr, uid, ids, read['subprocess_id'][0], context)
            res[read['id']] = {
               'objective_specific_ids': search_values_ids['value']['objective_specific_ids'],
               'activities_ids': search_values_ids['value']['activities_ids'],
               'variable_evaluation_ids': search_values_ids['value']['variable_evaluation_ids']
            }

        return res

    _columns = {
        'weighting':
            fields.float('Relative Importance', required=True,
                         help='The relative importance must be less than 100.'),
        'option_evaluation_ids':
            fields.one2many('df.internal.control.option.evaluation',
                            'variable_evaluation_id', 'Options Evaluations', required=True),
        'objective_specific_ids':
            fields.function(_function_get_all_data, type='one2many',
                            string='Objectives Tasks', multi='var_eval',
                            relation='df.internal.control.objectivespecific'),
        'variable_evaluation_ids':
            fields.function(_function_get_all_data, type='one2many',
                            string='Variables Evaluations', multi='var_eval',
                            relation='df.internal.control.variable.evaluation'),
        'activities_ids':
            fields.function(_function_get_all_data, type='one2many',
                            string='Activities', multi='var_eval', relation='df.internal.control.activity')
    }

#     def fields_view_get(self, cr, uid, view_id=None, view_type='form',
#                             context=None, toolbar=False, submenu=False):
#         res = super(df_internal_control_variable_evaluation, self).fields_view_get(cr, uid,
#         view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
# 
#         if view_type == 'form':
#             print 'res', res
#             print 'fields', res['fields']
#             print 'view_type', view_type
# 
#         return res

    def unlink(self, cr, uid, ids, context=None):
        if not len(ids):
            return False

        for var_evaluation_id in self.browse(cr, uid, ids):
            evaluation_ids = self.pool.get('df.internal.control.evaluation').\
                  search(cr, uid, [('variable_evaluation_id', '=', var_evaluation_id.id)])
            self.pool.get('df.internal.control.evaluation').unlink(cr, uid, evaluation_ids)
            option_evaluation_ids = self.pool.\
                get('df.internal.control.option.evaluation').search(cr, uid,
                    [('id', 'in', [idx.id for idx in var_evaluation_id.option_evaluation_ids])])
            self.pool.get('df.internal.control.option.evaluation').unlink(cr, uid, option_evaluation_ids)
        return super(df_internal_control_variable_evaluation, self).unlink(cr, uid, ids, context=context)

    def onchange_subprocess_search(self, cr, uid, ids, subprocess_id,
                                                                context=None):
        values = {}
        subprocess_obj = self.pool.get('df.internal.control.subprocess').browse(cr, uid, subprocess_id)

        values['objective_specific_ids'] = [objective.id
                                            for objective in subprocess_obj.objectivespecific_ids]
        values['activities_ids'] = [activity.id
                                    for activity in subprocess_obj.activity_ids]
        values['variable_evaluation_ids'] = [variable.id
                                             for variable in subprocess_obj.variable_evaluation_ids
                                                if variable.id not in ids]
        return {
            'value': values
        }

    def onchange_isweighting(self, cr, uid, ids, weighting, context=None):
        if weighting > 100 or weighting < 0:
            return {
                'value': {
                    'weighting': 0.00
                },
                'warning': {
                    'title': _('ATTENTION'),
                    'message': _("The relative importance must be between 0 and 100!")
                }
            }

    def _check_weighting(self, cr, uid, ids):
        reads = self.read(cr, uid, ids, ['weighting', 'subprocess_id'])
        for read in reads:
            if read['weighting'] > 100 or read['weighting'] < 0:
                return False

            subprocess_id = read['subprocess_id'][0]
            subprocess_obj = self.pool.get('df.internal.control.subprocess').browse(cr, uid, subprocess_id)
            weighting_sum = 0
            for variable_evaluation in subprocess_obj.variable_evaluation_ids:
                weighting_sum += variable_evaluation.weighting

            if weighting_sum > 100:
                return False
        return True

    def _check_subprocess_count(self, cr, uid, ids):
        reads = self.read(cr, uid, ids[0], ['subprocess_id'])
        subprocess_count_ids = self.search(cr, uid, [('subprocess_id', '=', reads['subprocess_id'][0])])
        return len(subprocess_count_ids) <= 10

    _constraints = [(_check_weighting, 'The sum of all relative importance for each \
                                    subprocess must be less or equal than 100',
                     ['weighting']),
                    (_check_subprocess_count,
                     'Each subprocess must have 10 variables evaluation how maximum',
                     ['subprocess_id'])]

    _sql_constraints = [('name_uniq', 'unique (name, subprocess_id)',
                         'The variable must be unique per subprocess'),
                        ]

df_internal_control_variable_evaluation()
