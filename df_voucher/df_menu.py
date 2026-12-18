# -*- coding: utf-8 -*-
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

from datetime import datetime, timedelta, date
from base_calendar import base_calendar
from osv import fields, osv
from tools.translate import _
import tools

class ir_ui_menu(osv.osv):
    _name = 'ir.ui.menu'
    _inherit = 'ir.ui.menu'
    
    def delete_bad_menus(self, cr, uid, context=None):
        imd_obj = self.pool.get('ir.model.data')
        m_ids = imd_obj.search(cr, uid, [('name', 'in', ('menu_action_sale_receipt','menu_action_purchase_receipt'))], context=context)
        if m_ids:
            for menu in m_ids:
                res_id = imd_obj.read(cr, uid, menu, ['res_id'], context)['res_id']
                self.unlink(cr, uid, res_id, context)
    
ir_ui_menu()
        