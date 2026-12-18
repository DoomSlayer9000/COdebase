# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_evaluation module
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
#,'security/ir.model.access.csv'
##############################################################################


{
    'name': 'Employee evaluation',
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png',],
    "depends": ['df_hr','hr_evaluation',],
    "description": """ 
Module to manage the evaluation process.
====================================

Before start the evaluation process must be configured
-Ordinal domain
-Evaluation model: the evaluation models define the indicators to evaluate for each evaluation.  
-Evaluators: define the evaluation tree of the company
-Appraisal plans: define the time between each evaluation process. 
After start the evaluation process the system create the evaluations by plan.
The evaluators give it opinion about evaluated.
The HR officer review and close the evaluations.
Implements a statistical analysis for Evaluations.

  
""",
    "init_xml": [
                'data/df_hr_evaluation_data.xml'
                 ],
    "update_xml": [ 
                   'security/df_hr_evaluation_security.xml',
                   'security/ir.model.access.csv',  
                   'view/df_hr_evaluation_view.xml',
                   'wizard/df_hr_evaluation_define_evaluator_wzd.xml',
                   'wizard/df_hr_evaluation_employee_hierarchy_wzd.xml',                   
                   'view/df_hr_evaluation_report_view.xml',
                   'view/df_hr_evaluation_menu.xml',                  
                   'report/df_hr_evaluation_report.xml',
                  ],
    'demo_xml': [
                 'demo/df_hr_evaluation_demo.xml'
                 ],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False
}

