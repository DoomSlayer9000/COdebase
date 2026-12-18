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
#	prueba
#
##############################################################################
{
    "name" : "Comercial - Purchase Stock",
    "version" : "1.0",
    "author" : "Desoft VCl, Desoft HAB",
    "category": 'Integration',
    'complexity': "easy",
    "description": """ Integration module between df_invoice & df_stock""",
    'website': 'http://www.desoft.cu',
    'images': [
     ],
    'init_xml': [
     ],
    "depends" : [
        'df_stock',
        'df_invoice',
    ],
    'update_xml': [
        'view/df_account_invoice_view.xml',
        'workflow/df_account_invoice_workflow.xml',
        'security/ir.model.access.csv'
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'installable': True,
    'application': False,
    'auto_install': True,
    'active'      : True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
