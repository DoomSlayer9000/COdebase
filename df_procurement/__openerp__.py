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
    "name" : "Stock Procurement",
    "version" : "1.0",
    "author" : "Desoft Cuba.",
    'complexity': 'easy',
    "website": "http://www.desoft.cu",
    "category" : "Warehouse Management",
    "depends" : ["procurement", "df_stock"],
    "description": "",
    'init_xml': [],
    'update_xml': [
        #'sequence/df_stock_manage_supply_sequence.xml',
        #'workflow/df_stock_request_workflow.xml',
        'view/df_procurement_view.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': True,
    'application': False
    
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
