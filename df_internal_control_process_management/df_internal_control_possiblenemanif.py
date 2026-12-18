'''
Created on July 10, 2012

@author: soporte
'''
from osv import osv, fields

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_possiblenemanif(osv.osv):
    """Possible Negative Manifestation"""
    _name = 'df.internal.control.possiblenemanif'
    _inherit = 'df.internal.control.possiblenemanif'
    _description = 'Possible Negative Manifestation'
    _columns = {
        'risk_ids':
            fields.many2many('df.internal.control.risk',
                             'df_internal_control_possiblenemanif_risk_rel',
                             'possiblenemanif_id', 'risk_id', 'Risks'),
    }

    _constraints = [(upper._check_unique_insesitive,
                     'The name of the Possible Negative Manifestation must be unique !',
                     ['name'])]

df_internal_control_possiblenemanif()
