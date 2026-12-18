# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_recruitment module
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
#    You should have received a copy of the GNU Affero General Public Licensed
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

{
    'name': 'Recruitment Process',
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "easy",
    'website': 'http://www.desoft.cu',
    'description': """ 
Manages the recruitment process.
====================================
This module allow creates and publish the call for candidates. It's also register the applicants's data.

This module is integrated with the mail gateway to automatically tracks email
sent to yours recruitment sources and applicants.
------------------------------------
Configure 
 * Course
 * Events
Usability 
* Call for candidates
* Applicants

""",
    'depends': ['df_hr','hr_recruitment','df_crm'],
    'init_xml': [],
    'update_xml': [
        'security/df_hr_recruitment_security.xml',
		'security/ir.model.access.csv',
        'view/df_hr_recruitment_report_view.xml',        
        'view/df_hr_recruitment_view.xml',
        'view/df_hr_recruitment_menu.xml',
        'wizard/df_hr_recruitment_contract_candidate_view.xml',
        'report/df_hr_recruitment_call.xml',
    ],
    'demo_xml': [
		'demo/df_hr_recruitment_demo.xml'
    ],
    'test': [],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False,
    'images': [
        'images/desoft.png',
        'images/desoft-hover.png'
    ]
}
