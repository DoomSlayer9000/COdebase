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
    "name" : "Comercial - Purchase",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'Desoft - Comercial',
    'complexity': "easy",
    "description": """""",
    'website': 'http://www.desoft.cu',
    'images': [
     ],
    'init_xml': [
        'security/df_purchase_security.xml',
     ],
    "depends" : [
        'df_hr_base',
        'df_invoice',
        'purchase',
        'df_stock',
		'df_procurement'
    ],
    'update_xml': [
        'view/df_purchase_board_view.xml',
        'view/df_purchase_order_view.xml',
        'view/df_res_partner_view.xml',
        'view/df_purchase_need_view.xml',
        'workflow/df_purchase_need_workflow.xml',
        'workflow/df_purchase_workflow.xml',
        'data/df_purchase_need_data.xml',
        'data/df_purchase_need_sequence.xml',
        'wizard/df_purchase_invoice_view.xml',
		'security/ir.model.access.csv',  
		'report/report_plan_view.xml',
		'purchase_report.xml',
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
