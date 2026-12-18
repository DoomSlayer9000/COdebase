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
    "name" : "Energy Base",
    "version" : "1.0",
    "author" : "Desoft Villa Clara",
    "category": 'Energy',
    'complexity': "easy",
    "description": """""",
    'website': 'http://www.vcl.desoft.cu',
    
    'images' : [],
    'init_xml': [],
    "depends" : [
        'df_base', 'product', 'df_account'
    ],
    'update_xml': [
        'security/df_energy_base_security.xml',
        'security/ir.model.access.csv',
        'view/df_energy_base_view.xml',
        'wizard/df_energy_magnetic_card_done_view.xml',
        'view/main_menu.xml',        
		'data/configuration_data.xml',
    ],
	'demo_xml': [
		'demo/energy_source_demo.xml'
     ],
    'test': [],
    'installable': True,
    'auto_install': False,
    'application': True,    
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
