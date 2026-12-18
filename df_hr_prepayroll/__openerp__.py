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
#    You should have received a copy     of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


{
    'name': 'Prepayroll',
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png',],
    "depends": ['df_hr_timesheet','hr_payroll'],
    "description": """ 
    
  Prepayroll.
  ====================================

  Module covers:
  --------------------------------------------
  
  Adjust Values
  Reclamations in time and amounts
  Repayments
  Prepayroll close
  Analysis of indicators
  
  The module generates prepayroll closing and is performed breakdown of 
  worked and notworked time for each employee by cost center, 
  considering the payroll movements made in the period.
    
    """,
    
    "init_xml": ['data/df_hr_prepayroll_data.xml'],
    "update_xml": [
         'security/ir.model.access.csv',
         'security/ir_rule.xml',
         'view/df_hr_prepayroll_view.xml',
         'view/df_hr_prepayroll_reclamation_view.xml',
         'view/df_hr_prepayroll_menu.xml',
         'view/df_hr_prepayroll_reclamation_menu.xml',
         'view/df_hr_incidence_adjusting_view.xml',
         'view/df_hr_incidence_adjusting_menu.xml',
         'view/df_hr_analysis_indicators_view.xml',
         'view/df_hr_analysis_indicators_menu.xml',         
         'view/df_hr_analysis_indicators_report.xml',
         'view/df_hr_prepayroll_report_config_view.xml',
         'view/df_hr_prepayroll_report_wizard.xml',
         'wizard/df_hr_prepayroll_configuration_view.xml',
         'wizard/df_hr_analysis_indicators_configuration_view.xml',       
         'workflow/df_hr_prepayroll_workflow.xml',
         'workflow/df_hr_analysis_indicators_workflow.xml'
	],
    'demo_xml': ['demo/df_hr_prepayroll_demo.xml'],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False
}

