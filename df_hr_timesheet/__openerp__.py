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
    'name': "Employee's Timesheet",
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human resources',
    'complexity': "normal",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png',],
    "depends": ['df_hr',
                'hr_timesheet',
                'hr_timesheet_sheet',
                'hr_attendance',
                'df_account',
                ],
    "description": """ OpenErp Application to manage Employee Timesheet on Cuban perspective
                        You can manage:
                        *Incidences
                        *Extra hours
                        *Nocturnal reports
                        *Shift changes
                    """,
    "init_xml": ['data/df_hr_timesheet_data.xml'],
    "update_xml": [ 
                    'view/df_hr_classifier_view.xml',
                    'view/df_hr_classifier_menu.xml',
                    'view/df_hr_timesheet_view.xml',
                    'view/df_hr_timesheet_menu.xml',
                    'view/df_hr_timesheet_account_view.xml',
                    'view/df_hr_company_conf_view.xml',
                    'view/df_hr_timesheet_working_schedule_change_view.xml',
                    'wizard/df_hr_timesheet_incidence_for_all_view.xml',
                    'wizard/df_hr_timesheet_shift_change_wzd_view.xml',
                    'wizard/df_hr_timesheet_attendance_wzd_view.xml',
                    'wizard/df_hr_timesheet_incidence_wzd_view.xml',
                    'wizard/df_hr_nocturnal_report_wzd_view.xml',
                    'wizard/df_hr_extra_hour_wzd_view.xml', 
                    'wizard/df_hr_import_file.xml',
                    'wizard/df_hr_init_config.xml',
                    'security/df_hr_timesheet_security.xml',
                    'security/ir.model.access.csv',
                  ],
    'demo_xml': ['demo/df_hr_timesheet_demo.xml'],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False
}
