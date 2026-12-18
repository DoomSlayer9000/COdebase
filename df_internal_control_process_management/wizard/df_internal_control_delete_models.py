'''
Created on Mar 24, 2014

@author: adre
'''

from osv import osv


class df_internal_control_delete_models(osv.osv_memory):
    _name = 'df.internal.control.delete.models'
    _description = 'Deleting models'

    def action_delete_models(self, cr, uid, ids, context=None):
        pass

df_internal_control_delete_models()
