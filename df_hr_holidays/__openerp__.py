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
    'name': 'Holidays',
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png',],
    "depends": ['df_hr','hr_holidays'],
    "description": """     

  Holidays.
  ====================================

  Module for managing holidays that covers:
  --------------------------------------------  
  
  Subsidiary ledger
  Vacation planning
  Vacation request
  
  Creates a dashboard for human capital specialists that includes:
--------------------------------------------------
* Current employees with holidays
* Employees with overpassed or about to averpass in the next month the maximun of days to accumulate for holidays
    
    """,
    
    "init_xml": ['data/df_hr_holidays_data.xml'],
    "update_xml": ['security/df_hr_holidays_groups.xml', 
                   'view/df_hr_holidays_view.xml', 
                   'workflow/df_hr_holidays_workflow_request.xml',
                   'wizard/df_hr_init_config.xml',
                   'wizard/df_hr_holidays_cancel_contract_wzd_view.xml',
                   'view/df_hr_holiday_board_view.xml',
                   'view/df_hr_holidays_menu.xml',                   
                   'security/ir_rule.xml',         
                   'security/ir.model.access.csv',
                   'report/df_hr_sc4_04_vac.xml',                   
                   ],
    'demo_xml': ['demo/df_hr_holiday_demo.xml'],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False
}


