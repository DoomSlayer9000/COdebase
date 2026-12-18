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
    "name" : "df_production_substitute",
    "version" : "1.0",
    "author" : "Desoft Cuba",
    "website" : "",
    "category" : "Manufacturing",
    'complexity': "expert",
    "description": """
This is the base module to manage the production process in OpenERP.
=======================================================================
    """,
    "depends" : ['df_production_base'],
    "init_xml" : [ ],
    "demo_xml" : [ ],
    "update_xml" : [
		'view/df_production_substitute_view.xml',
		'report/df_production_substitute_report.xml'
    ],
    "installable": True,
    'application': False,
    'auto_install': False,
}
