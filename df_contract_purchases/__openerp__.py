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
    "name" : "Comercial - Contract-Purchases",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'Desoft - Comercial',
    'complexity': "easy",
    "description": """""",
    'website': 'http://www.desoft.cu',
    'images': [
     ],
    'init_xml': [
     ],
    "depends" : [
		'df_contract',
		'df_purchase',
    ],
    'update_xml': [         
        'wizard/df_contract_purchases_order_to_proform_view.xml',       
        'view/df_contract_purchases_view.xml',
        'view/df_invoice_contract_view.xml',
        'wizard/df_contract_make_purchase_order_view.xml', 
        'wizard/df_purchase_make_contract_view.xml',
        'security/ir.model.access.csv',
		'report/report_plan_contract_purchase_view.xml'
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'installable': True,
    'application': False,
    'auto_install': True,
    'active': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
