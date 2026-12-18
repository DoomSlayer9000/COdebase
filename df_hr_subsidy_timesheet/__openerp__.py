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
    'name': 'Subsidy & Timesheet',
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png'],
    'depends': ['df_hr_subsidy','df_hr_timesheet'],
    'description': """
    
  Holidays and Timesheet.
  ====================================

  Integration module between holidays and timesheet.
  --------------------------------------------
    
  Module responsible for generating the incidents from the subsidy module 
  attendance card.
                   """ ,
    "init_xml": ['data/df_hr_incidence_reason_data.xml'],
    "update_xml": ['view/df_hr_subsidy_timesheet_view.xml','view/df_hr_subsidy_timesheet_menu.xml'],
    'demo_xml': [],
    'test':[],
    'installable': True,
    'active': True,
    'auto_install': True,
    'application': False
}

