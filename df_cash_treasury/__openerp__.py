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
{
    "name": "Cash - Treasury",
    "version": "1.0",
    "author": "Desoft",
    "category": 'Hidden',
    'complexity': "easy",
    "description": """Cash - Treasury""",
    'website': 'http://www.desoft.cu',
    'images': [],
    'init_xml': [],
    "depends": ['df_cash', 'df_treasury'],
    'update_xml': [
                   'view/df_check_view.xml',
                   'view/df_finance_document_line_view.xml',
                   'view/df_cash_fund_view_inherit.xml',
                   'wizard/df_finance_document_line_update2.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': True,

}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
