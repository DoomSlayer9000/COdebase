'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields


class df_internal_control_activity(osv.osv):
    """Activity"""

    _name = 'df.internal.control.activity'
    _inherit = 'df.internal.control.activity'
    _description = 'Activity'
    _order = 'subprocess_id'

    _columns = {
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            required=True),
        'organizational_unit_ids':
            fields.many2many('df.internal.control.organizational.unit',
                     'df_internal_control_organizational_unit_activity_rel',
                     'activity_id', 'organizational_unit_id',
                     'Organizational Units'),
        'risk_ids':
            fields.many2many('df.internal.control.risk',
                             'df_internal_control_activity_risk_rel',
                             'activity_id', 'risk_id', 'Risks'),
        'operation_ids':
            fields.one2many('df.internal.control.operation',
                            'activity_id',
                            'Operations'),
    }

df_internal_control_activity()
