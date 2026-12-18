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

from osv import fields
from osv import osv
from tools.translate import _


class df_account_analytic_line(osv.osv):
    """
    Class purpose:
        - Desoft solution to the account analytic line.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of account analytic line.

    Inherited model:
        - account.analytic.line

    Model Fields:
        - indicator_id: { type: (many2one), help: (Expense Element) }

    Related Views:
        - df_account_analytic_line_tree_view_inherit: {type : (tree), inherit_id : (account.view_account_analytic_line_tree), redefinition_type: (before, attributes) }
        
        - df_account_analytic_line_tree_form_inherit: {type : (form), inherit_id : (account.view_account_analytic_line_form), redefinition_type: (attributes) }

    """
    _name = 'account.analytic.line'
    _inherit = 'account.analytic.line'
    _description = 'Analytic Line'
    _columns = {
        'indicator_id': fields.many2one('df.indicator', 'Expense Element'),
        }


df_account_analytic_line()
