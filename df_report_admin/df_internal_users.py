# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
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

from osv import osv
from osv import fields
import sys
import re
from tools.translate import _


class res_users(osv.osv):
    _name = "res.users"
    _description = "Internal receivers of automatic report sending"
    _inherit = 'res.users'
    _columns = {
                
               }
    
    def _validate_fields(self, cr, uid, values, context):
        if values.get('user_email', False):
            regex = re.match("^[a-zA-Z0-9\\-\\.\\_]+\\@(\\[?)[a-zA-Z0-9\\-\\.]+\\.([a-zA-Z]{2,3}|[0-9]{1,3\})(\\]?)$", values['user_email'])
            if not regex:
                raise osv.except_osv(_('Error'), _("Please verify your email address!"))
        return True
    
    
    def create(self, cr, uid, values, context=None):
        self._validate_fields(cr, uid, values, context)
        return super(res_users, self).create(cr, uid, values, context=None)

res_users()
