'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields


class df_internal_control_objective_strategic(osv.osv):
    """Strategic Objective"""
    _name = 'df.internal.control.objective.strategic'
    _inherit = 'df.internal.control.objective'
    _description = 'Strategic Objective'
    _columns = {
        'objectivegeneral_ids':
            fields.one2many('df.internal.control.objectivegeneral',
                            'objectivestrategic_id',
                            'Annuals Objectives'),
    }

    def _move_to_historical(self, cr, uid, move_ids, context=None):
        self.write(cr, uid, move_ids, {'historical': True}, context)

df_internal_control_objective_strategic()
