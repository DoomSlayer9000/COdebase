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
#
#	Sales Charge
#
##############################################################################
{
    "name" : "Comercial - Purchase Voucher Report",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'Desoft - Comercial',
    'complexity': "easy",
    "description": """This module update Purchase Report""",
    'website': 'http://www.desoft.cu',
    'images': [
     ],
    'init_xml': [
     ],
    "depends" : [
        'df_purchase',
        'df_voucher',
    ],
    'update_xml': [
        'report/report_plan_purchase_voucher_view.xml',
        'view/main_menu.xml',
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'installable': True,
    'auto_install': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
