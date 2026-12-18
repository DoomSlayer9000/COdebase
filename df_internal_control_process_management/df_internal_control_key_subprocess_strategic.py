'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields
from tools.translate import _


class df_internal_control_key_subprocess_strategic(osv.osv):
    """Key Subprocess Strategic"""

    _name = 'df.internal.control.key.subprocess.strategic'
    _description = 'Key Subprocess Strategic'

    _columns = {
        'value':
            fields.float('Value'),
        'objectivestrategic_id':
            fields.many2one('df.internal.control.objective.strategic',
                            'Strategic Objective', required=True),
        'key_subprocess_id':
            fields.many2one('df.internal.control.key.subprocess',
                            'Key Subprocess', ondelete='cascade'),
    }

    def onchange_check_value(self, cr, uid, ids, value, context=None):
        values = {}
        print value
        if value < 0 or value > 10:
            values = {
                'value': {
                    'value': 0.0
                },
                'warning': {
                        'title': _('Warning'),
                        'message': _('The value should be between 0 and 10')
                }
            }

        return values

    _sql_constraints = [('objective_uniq',
                         'unique (objectivestrategic_id, key_subprocess_id)',
                         'The Strategic Objective must be unique per Key Subprocess!')]

df_internal_control_key_subprocess_strategic()
