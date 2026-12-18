'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields
from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_operation(osv.osv):
    """Operation"""
    _name = 'df.internal.control.operation'
    _inherit = 'df.internal.control.operation'
    _description = 'Operation'
    _columns = {
        'activity_id':
            fields.many2one('df.internal.control.activity', 'Activity',
                            required=True),
        'risk_ids':
            fields.many2many('df.internal.control.risk',
                             'df_internal_control_operation_risk_rel',
                             'operation_id', 'risk_id', 'Risks'),
    }

    _constraints = [(upper._check_unique_insesitive,
                     'The name of the Operation must be unique !',
                     ['name'])]

df_internal_control_operation()
