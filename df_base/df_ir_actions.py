# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2011 OpenERP S.A. <http://www.openerp.com>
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

from osv import fields,osv

class act_window(osv.osv):
    _inherit = 'ir.actions.act_window'

    _columns = {
        'domain': fields.char('Domain Value', size=300,
            help="Optional domain filtering of the destination data, as a Python expression"),
    }
    
    def create(self, cr, user, vals, context=None):
        if 'name' in vals and vals['name'] is None:
            vals['name'] = eval("''")
        return super(act_window, self).create(cr, user, vals, context=context)

    def write(self, cr, user, ids, vals, context=None):
        if 'name' in vals and vals['name'] is None:
            vals['name'] = eval("''")
        return super(act_window, self).write(cr, user, ids, vals, context=context)
    
act_window()
