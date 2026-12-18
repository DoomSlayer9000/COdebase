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
    "name": "Distribution - Base",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Distribution',
    'complexity': "easy",
    "description": """Distribution module""",
    'website': 'http://www.desoft.cu',
    'images': [
    ],
    'init_xml': [
    ],
    "depends": [
                'df_payment_order_treasury',
    ],
    'update_xml': [
                   'security/ir.model.access.csv',
                   'view/df_distribution_view.xml',
                   'view/df_distribution_menu.xml',
                   'view/df_distribution_ext_view.xml',
                   'view/df_distribution_update_order_line_ext_view.xml',
                   'view/df_distribution_order_line_ext.xml',
                   'workflow/df_distribution_workflow.xml',
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
