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
    "name" : "df_production_cost",
    "version" : "1.0",
    "author" : "Manuel Martorell Gonzalez",
    "maintainer" : "Desoft Holguin",
    "website" : "",
    "category" : "Manufacturing",
    'complexity': "expert",
    "description": """
    This module computes the estimate cost and real cost for each production order.
    ==============================================================================
    """,
    "depends" : [
		'df_hr',
        'df_production_assets',
        'df_work_order'
    ],
    "init_xml" : [ ],
    "demo_xml" : [ ],
    "update_xml" : [
        'view/df_mrp_cost_view.xml',
        'security/ir.model.access.csv',
    ],
    "installable": True,
    'application': False,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
