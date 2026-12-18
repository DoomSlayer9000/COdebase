'''
Created on Sep 30, 2013

@author: adre
'''

from osv import osv


class df_internal_control_move_objective_historical(osv.osv_memory):

    _name = 'df.internal.control.move.objective.historical'
    _description = 'Move Objective to Historical'

    def action_move_historical(self, cr, uid, ids, context=None):
        obj_objective = self.pool.get('df.internal.control.objectivegeneral')
        if context is None:
            context = {}
        if context.get('active_ids', False):
            obj_objective._move_to_historical(cr, uid, context['active_ids'], context=context)

        return {'type': 'ir.actions.act_window_close'}

df_internal_control_move_objective_historical()
