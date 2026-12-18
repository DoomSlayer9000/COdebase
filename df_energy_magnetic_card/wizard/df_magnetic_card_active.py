# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
from tools.translate import _
import pooler


class df_magnetic_card_active(osv.osv_memory):
    """
    
    """
    _name = "df.magnetic.card.active"
    _description = ""
    
        
    def confirm(self, cr, uid, ids, context=None):
        
        if context is None:
            context = {}
        
        
        cant_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr, uid, [('id', 'in', context['active_ids']), ('current_balance', '!=', 0)], count = True)
                
        if cant_magnetic_card != 0:
            raise osv.except_osv(_("Warning !"), _("You can not disable card with balance greater than 0."))
        else:
            self.pool.get('df.magnetic.card').write(cr, uid, context['active_ids'], {'active': False}, context)
        return {'type': 'ir.actions.act_window_close'}
        
df_magnetic_card_active()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: