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
    'name': 'Subsidies',
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png'],
    'depends': ['df_hr',],
    'description': """
  
  Subsidies.
  ====================================

  Module for managing subsidies that covers:
  --------------------------------------------
  
  Maternity Licenses
  Medical Certificates
  
  Creates a dashboard for human capital specialists that includes:
--------------------------------------------------
* Current employees with medical certificates
* Current employees with maternity license                          
                   """ ,
    "init_xml": [],
    "update_xml": ['view/df_hr_subsidy_view.xml',
                   'view/df_hr_subsidy_menu.xml',
                   'view/df_hr_subsidy_board_view.xml',
                   'data/df_hr_subsidy_data.xml',
                   'security/ir.model.access.csv',
                   'security/ir_rule.xml',
                   'report/df_hr_not_sc_4_04.xml',
                   'report/df_hr_sc4_04_lm.xml'],
    'demo_xml': [],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False
}

