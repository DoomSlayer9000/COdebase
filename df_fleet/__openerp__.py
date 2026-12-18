# -*- encoding: utf-8 -*-
##############################################################################
#
#    Avanzosc - Avanced Open Source Consulting
#    Copyright (C) 2011 - 2012 Avanzosc <http://www.avanzosc.com>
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
#    along with this program.  If not, see http://www.gnu.org/licenses/.
#
##############################################################################


{
    "name" : "Fleet",
    "version" : "1.0",
    "author" : "Desoft Villa Clara",
    "category": 'Fleet',
    'complexity': "easy",
    "description": """""",
    'website': 'http://www.vcl.desoft.cu',
    
    'depends': ['df_hr_base', 'df_account', 'df_stock', 'df_energy_base'],
    'init_xml': [],
    'update_xml': [
                   'security/ir.model.access.csv',
                   'wizard/df_fleet_report_kms_view.xml',
                   'wizard/df_fleet_report_plan_vs_real_view.xml',
                   'wizard/df_fleet_report_consumption_index_view.xml',
                   'wizard/df_fleet_report_expiry_ficav_view.xml',
                   'wizard/df_fleet_report_delivery_control_hr_view.xml',
                   'report/df_fleet_report.xml',
                   'view/df_fleet_view.xml',
                   'view/df_fleet_menu.xml',
                   'workflow/df_fleet_routing_sheet_workflow.xml',
                   #'data/fleet_configuration_data.xml',
                   ],
    'demo_xml': [],
    'installable': True,
    'active': False,
    'application': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
