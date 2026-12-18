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
    "name" : "Energy Magnetic Card",
    "version" : "1.0",
    "author" : "Desoft Villa Clara",
    "category": 'Energy',
    'complexity': "easy",
    "description": """""",
    'website': 'http://www.vcl.desoft.cu',
    
    'images' : [],
    'init_xml': [],
    "depends" : [
        'df_energy_base', 'df_magnetic_card', 'df_fleet', 'df_account'
    ],
    'update_xml': [
        'security/ir.model.access.csv',
        'workflow/df_magnetic_card_load_workflow.xml',
        'workflow/df_magnetic_card_transfer_dependence_workflow.xml',
        'workflow/df_magnetic_card_consume_workflow.xml',
        'workflow/df_magnetic_card_deliver_workflow.xml',
        'workflow/df_magnetic_card_adjustment_workflow.xml',
        'workflow/energy_magnetic_card_workflow.xml',
        'report/df_magnetic_card_report.xml',
        'wizard/df_card_change_energy_view.xml',
        'wizard/df_magnetic_card_active_view.xml',
        'wizard/df_magnetic_card_report_balance_view.xml',
        'wizard/df_magnetic_card_report_view.xml',
        'wizard/df_magnetic_card_general_ledger_view.xml',
        'wizard/df_magnetic_card_state_view.xml',
        'wizard/df_magnetic_card_report_existence_view.xml',
        'wizard/df_magnetic_card_report_expiry_view.xml',
        'wizard/df_magnetic_card_load_confirm_view.xml',
        'wizard/df_magnetic_card_consume_confirm_view.xml',
        'wizard/df_magnetic_card_transfer_dependence_confirm_view.xml',
        'wizard/df_magnetic_card_adjustment_amount_confirm_view.xml',
        'wizard/df_magnetic_card_deliver_confirm_view.xml',
        'wizard/df_magnetic_card_deliver_waiting_view.xml',
        'wizard/df_magnetic_card_confirm_transfer_view.xml',
        'view/df_magnetic_card_view.xml',
        'view/df_magnetic_card_menu.xml',
        'data/energy_magnetic_configuration_data.xml',		
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False,
    'application': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
