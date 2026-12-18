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
    "name": "Cash-Payment Order",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Finance - Cash-Payment Order""",
    'website': 'http://www.desoft.cu',
    'images': [],
    'init_xml': [],
    "depends": [
        'df_cash',
        'df_payment_order',
     ],
    'update_xml': [
        'security/ir.model.access.csv',
        'view/df_reimbursement_payment_order_view.xml',
        'view/df_payment_order_cash_view.xml',
        'wizard/df_reimbursement2po_view.xml',
    ],
    'demo_xml': [],
    'test': [],
    'active': True,
    'installable': True,
    'auto_install': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
