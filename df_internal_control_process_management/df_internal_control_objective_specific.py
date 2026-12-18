'''
Created on July 10, 2012

@author: adre
'''

from osv import osv, fields


class df_internal_control_objectivespecific(osv.osv):
    """Task Objective"""
    _name = 'df.internal.control.objectivespecific'
    _inherit = 'df.internal.control.objective'
    _description = 'Task Objective'
    _order = 'objectivegeneral_id'

    def _function_get_order_number(self, cr, uid, ids, field_name,
                                                            arg, context=None):
        if not len(ids):
            return {}

        res = {}
        for my_index, my_id in enumerate(ids):
            res[my_id] = my_index + 1
        return res

    _columns = {
        'objectivegeneral_id':
            fields.many2one('df.internal.control.objectivegeneral',
                            'Annual Objective'),
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            required=True),
        'risk_ids':
            fields.many2many('df.internal.control.risk',
                             'df_internal_control_objectivespecific_risk_rel',
                             'objectivespecific_id', 'risk_id', 'Risks'),
        'order_number':
            fields.function(_function_get_order_number, type='integer',
                            string='No'),
        'active':
            fields.boolean('Active')
    }

    _defaults = {
        'active': lambda *a: True,
    }

df_internal_control_objectivespecific()
