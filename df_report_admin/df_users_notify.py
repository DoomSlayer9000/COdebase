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


class df_users_notify(osv.osv):
    _name = "df.users.notify"
    _description = "External receivers of automatic report sending"
    _columns = {
                'name': fields.char('Name', size=100, required=True),
                'email_address': fields.char('Email', size=100, required=True)
               }


    def _check_email(self, cr, uid, ids):
         for item in self.browse(cr, uid, ids):
             regex = re.match("^[a-zA-Z0-9\\-\\.\\_]+\\@(\\[?)[a-zA-Z0-9\\-\\.]+\\.([a-zA-Z]{2,3}|[0-9]{1,3\})(\\]?)$", item.email_address)
             if regex:
                return True
             else:
                return False


    _sql_constraints = [('email_uniq', 'unique(email_address)', _('The Email must be unique!'))]
    _constraints = [(_check_email, _('Please verify your email address!'), ['email_address'])]

df_users_notify()
