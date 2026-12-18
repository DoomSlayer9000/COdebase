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
    "name" : "Invoice Stock Contract",
    "version" : "1.0",
    "author" : "Desoft",
    "category": 'DesoftERP - Invoice',
    'complexity': "easy",
    "description": """Integration Module of Invoice, Stock and Contract""",
    'website': 'http://www.desoft.cu',
    'images' : [
    ],
    'init_xml': [
     ],
    "depends" : [
         'df_invoice_stock',
         'df_invoice_contract'
     ],
    'update_xml': [
#        'view/df_account_invoice_view.xml',
#        'wizard/df_invoice_stock_check_contract_view.xml',
     ],
    'demo_xml': [
     ],
    'test': [
     ],
    'installable': False,
    'application': False,
    'auto_install': False,
    'active'      : False,
    
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
