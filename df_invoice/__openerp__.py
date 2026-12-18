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
    "name": "Invoice",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Invoice',
    'complexity': "easy",
    "description": """Invoice Module""",
    'website': 'http://www.desoft.cu',
    'images': [
    ],
    'init_xml': [
         'security/df_invoice_security.xml'
     ],
    "depends": [
         'df_base',
         'df_account'
     ],
    'update_xml': [
        'view/df_account_invoice_view.xml',
#        'view/df_invoice_board_view.xml',
        'view/df_invoice_sale_board_view.xml',
        'view/df_invoice_purchase_board_view.xml',
        'view/df_account_report.xml',
        'view/main_menu.xml',
        'view/df_indicator_view.xml',
        'workflow/df_account_advance_workflow.xml',
        'wizard/df_account_partner_invoice_report_view.xml',
#        'wizard/df_invoice_close_period_view.xml'
#		'wizard/df_account_partner_invoice_gral_report_view.xml',
        'security/ir.model.access.csv'
     ],
    'demo_xml': [
     ],
    'test': [
     ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
