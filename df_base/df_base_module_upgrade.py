# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _

class df_base_module_upgrade(osv.osv_memory):
    """ Module Upgrade """

    _inherit = "base.module.upgrade"

    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        """ Changes the view dynamically
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return: New arch of view.
        """
        res = super(df_base_module_upgrade, self).fields_view_get(cr, uid, view_id=view_id, view_type=view_type, context=context, toolbar=toolbar,submenu=False)
        if view_type != 'form':
            return res

        record_id = context and context.get('active_id', False) or False
        active_model = context.get('active_model')
        if (not record_id) or (not active_model):
            return res

        ids = self.get_module_list(cr, uid, context=context)
        if not ids:
            res['arch'] = '''<form string="Apply Scheduled Upgrades">
                                <separator string="'''+_('System update completed')+'''" colspan="4"/>
                                <label align="0.0" string="'''+_('The selected modules have been updated / installed !')+'''" colspan="4"/>
                                <label align="0.0" string="'''+_('We suggest to reload the menu tab to see the new menus (Ctrl+T then Ctrl+R).')+'''" colspan="4"/>
                                 <separator string="" colspan="4"/>
                                <newline/>
                                <button special="cancel" string="'''+_('Close')+'''" icon="gtk-cancel"/>
                                <button name="config" string="'''+_('Start configuration')+'''" type="object" icon="gtk-ok"/>
                             </form>'''

        return res

df_base_module_upgrade()
