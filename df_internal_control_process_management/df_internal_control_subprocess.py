'''
Created on July 10, 2012

@author: adre
'''
from osv import osv, fields

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_subprocess(osv.osv):
    """Subprocess"""
    _name = 'df.internal.control.subprocess'
    _inherit = 'df.internal.control.subprocess'
    _description = 'Subprocess'
    _order = 'process_id'

    def _function_get_activities(self, cr, uid, ids, field_name, args, context=None):
        if not ids:
            return {}
        res = {}
        reads = self.read(cr, uid, ids, ['activity_ids'])
        for read in reads:
            res[read['id']] = True if read['activity_ids'] else False
        return res

    def _function_get_activity(self, cr, uid, ids, context=None):
        res = {}
        activities = self.pool.get('df.internal.control.activity').\
                            browse(cr, uid, ids, context=context)
        for activity in activities:
            res[activity.subprocess_id.id] = True
        return res.keys()

    _columns = {
        'process_id':
            fields.many2one('df.internal.control.process',
                            'Process'),
        'activity_ids':
            fields.one2many('df.internal.control.activity',
                             'subprocess_id', 'Activities'),
        'unit_subprocess_responsible_ids':
            fields.one2many('df.internal.control.unit.subprocess.responsible',
                            'subprocess_id', 'Unit and Responsible'),
        'objectivespecific_ids':
            fields.one2many('df.internal.control.objectivespecific',
                             'subprocess_id', 'Specific Objectives'),
        'risk_ids':
            fields.many2many('df.internal.control.risk',
                             'df_internal_control_subprocess_risk_rel',
                             'subprocess_id', 'risk_id', 'Risks'),
        'variable_evaluation_ids':
            fields.one2many('df.internal.control.variable.evaluation',
                            'subprocess_id', 'Variable Evaluations '),
        'evaluation_plan_ids':
            fields.many2many('df.internal.control.evaluation.plan',
                             'df_internal_control_subprocess_eval_plan_rel',
                             'subprocess_id', 'evaluation_plan_id',
                             'Evaluations plan'),
        'security_subprocess_access_id':
            fields.many2one('df.internal.control.security.subprocess.access',
                            'Subprocess Access'),
        'responsible_state':
            fields.function(_function_get_activities,
                            string='Responsible State', type='boolean',
                            store={
                                'df.internal.control.activity':
                                (_function_get_activity, [], 20),
                                'df.internal.control.subprocess':
                                (lambda self, cr, uid, ids, context=None: ids, ['activity_ids'], 10)
                            }),
    }

    _defaults = {
        'responsible_state': lambda *a: False,
    }

    _constraints = [(upper._check_unique_insesitive,
                     'The name of the Subprocess must be unique !', ['name'])]

df_internal_control_subprocess()
