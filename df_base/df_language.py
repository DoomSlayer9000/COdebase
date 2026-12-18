# -*- coding: utf-8 -*-

import tools
from osv import osv, fields
from tools.translate import _

class base_language_import(osv.osv_memory):
    
    _inherit = "base.language.import"
    
    _columns = {
        'file_name': fields.char('File Name',size=256),
    } 
    
    def import_lang(self, cr, uid, ids, context=None):
        """
            Import Language
            @param cr: the current row, from the database cursor.
            @param uid: the current user’s ID for security checks.
            @param ids: the ID or list of IDs
            @param context: A standard dictionary
        """
        import_data = self.browse(cr, uid, ids)[0]
        if not import_data.data:
            raise osv.except_osv(_('Error'), _("Select a file!"))
        sub = import_data.file_name.split('.')  
        ext = sub[len(sub)-1]
        if ext != 'csv' and ext != 'po':
            raise osv.except_osv(_('Error'), _("Incorrect File Format!"))
        return super(base_language_import, self).import_lang( cr, uid, ids, context=None)
            

base_language_import()