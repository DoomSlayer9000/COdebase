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

from osv import osv, fields
from tools.translate import _
import openerp


class df_journal_analysis_type_internal(openerp.osv.osv.osv):
    """
    Class purpose:
        - Desoft solution to a account analysis type internal used in the journal analysis.

    Model Fields:
        - code: { type: (char), help: (Used to code in account analysis type internal) }

        - name: { type: (char), help: (Used to name in account analysis type internal) }

    Related Views: none

    """
    _name = 'journal.analysis.type.internal'
    _rec_name = 'name'
    _columns = {
        'code': fields.char('Code', size=20, required=True),
        'name': fields.char('Internal Type', size=20, required=True, translate=True),
    }

df_journal_analysis_type_internal()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
