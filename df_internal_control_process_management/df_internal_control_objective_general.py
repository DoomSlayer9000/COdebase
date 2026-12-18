'''
Created on July 10, 2012

@author: adre
'''

from osv import osv, fields


class df_internal_control_objectivegeneral(osv.osv):
    """Annual Objective"""
    _name = 'df.internal.control.objectivegeneral'
    _inherit = 'df.internal.control.objective'
    _description = 'Annual Objective'
    _order = 'objectivestrategic_id'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
        'objectivestrategic_id':
            fields.many2one('df.internal.control.objective.strategic',
                            'Strategic Objective'),
        'objectivespecific_ids':
            fields.one2many('df.internal.control.objectivespecific',
                            'objectivegeneral_id',
                            'Tasks Objectives'),
        'historical':
            fields.boolean('Historical'),
    }

    _defaults = {
        'historical': False,
    }

    def _move_to_historical(self, cr, uid, move_ids, context=None):
        update_gral = self.write(cr, uid, move_ids,
                                 {'historical': True}, context=context)
        if update_gral:
            specific_obj = self.pool.get('df.internal.control.objectivespecific')

            for gral_obj in self.browse(cr, uid, move_ids):
                specific_obj.write(cr, uid,
                                   [objspecific_id.id
                                    for objspecific_id in gral_obj.objectivespecific_ids],
                                   {'active': False}, context=context)
        return True

df_internal_control_objectivegeneral()
