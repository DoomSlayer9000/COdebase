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
import datetime
from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import tools
import re


class df_account_analytic_journal(osv.osv):
    """
    Class purpose:
        - Solution accounting class accounts analytic journal of the Company Desoft,
          by extension class that inherits from the class of original bills 
          OpenERP.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of account analytic journal.

    Inherited model:
        - account.analytic.journal

    Model Fields:
        - type: { type: (selection), help: (Gives the type of the analytic journal. When it needs for
                                            a document(eg: an invoice) to create analytic entries, OpenERP
                                            will look for a matching journal of the same type.) }

    Related Views: none

    """
    _name = 'account.analytic.journal'
    _inherit = 'account.analytic.journal'
    _description = "Desoft account solution for Cuba companies"

    _columns = {
       'type': fields.selection([
                     ('sale','Sale'), 
                     ('purchase','Purchase'), 
                     ('cash','Cash'), 
                     ('general','General'), 
                     ('situation','Situation'),
                     ('payroll', 'Payroll'),
                     ('asset', 'Fixed Asset'),
                     ('stock', 'Stock'),],
            'Type', size=32, required=True,
            help="Gives the type of the analytic journal. When it needs for "\
            "a document(eg: an invoice) to create analytic entries, OpenERP "\
            " will look for a matching journal of the same type."),
        }



df_account_analytic_journal()
