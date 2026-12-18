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

from tools.translate import _
from osv import osv, fields
from lxml import etree


class df_account_indicator(osv.osv):
    """
    Class purpose:
        - Desoft solution to use indicator.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the indicator of OpenERP.

    Inherited model:
        - df.indicator

    Model Fields:
        - move_line_ids: { type: (one2many), help: (Move Line of the Indicator) }

        - analytic_line_ids: { type: (one2many), help: (Move Analytic Lines) }

        - account_entrie_report_ids: { type: (one2many), help: (nalytic Entries Statistics) }

        - account_taxes: { type: (one2many), help: (Tax) }

        - account_model_id: { type: (one2many), help: (Account Model Entries) }

    Related Views: none

    """
    _inherit = "df.indicator"

    _columns = {
                'move_line_ids': fields.one2many('account.move.line',
                                                'indicator_id', 'Move Lines'),
                'analytic_line_ids': fields.one2many('account.analytic.line',
                                     'indicator_id', 'Move Analytic Lines'),
                'account_entrie_report_ids': fields.\
                        one2many('analytic.entries.report', 'indicator_id',
                                 'Analytic Entries Statistics'),
                'account_taxes': fields.one2many('account.tax', 'indicator_id',
                                                 'Tax'),
                'account_model_id': fields.one2many('account.model.line',
                                                'indicator_id',
                                                'Account Model Entries'),
   }

df_account_indicator()
