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
    "name" : "Energy Electricity",
    "version" : "1.0",
    "author" : "Desoft Villa Clara",
    "category": 'Energy',
    'complexity': "easy",
    "description": """""",
    'website': 'http://www.vcl.desoft.cu',
    
    'images' : [],
    'init_xml': [],
    "depends" : [
        'df_energy_base'
    ],
    'update_xml': [
        'security/ir.model.access.csv',
        'wizard/df_electricity_plan_view.xml',
        'wizard/df_electricity_report_consume_view.xml',
        'wizard/df_electricity_report_planvsreal_view.xml',
        'wizard/df_electricity_report_part_diary_view.xml',
        'wizard/df_electricity_report_realvsobe_view.xml',
        'report/df_electricity_report.xml',
		'view/df_electricity_view.xml',
        'view/df_electricity_menu.xml',
        #'data/electricity_configuration_data.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False,
    'application': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
