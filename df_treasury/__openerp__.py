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
    "name": "Finance - Treasury",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Finance - Treasury""",
    'website': 'http://www.desoft.cu',
    'images': [],
    'init_xml': [],
    "depends": [
        'df_finance',
    ],
    'update_xml': [
                   'security/df_treasury_security.xml',
                   'security/ir.model.access.csv',
                   'view/df_treasury_main_menu.xml',
                   'view/df_treasury_view.xml',
#                   'data/df_treasury_effect_sequence.xml',
                   'view/df_treasury_check_view.xml',
                   'view/df_treasury_transfer_view.xml',
                   'view/df_treasury_onat_model_view.xml',
                   'view/df_treasury_liquidity_letter_view.xml',
                   'wizard/df_treasury_payment_schedule_view.xml',
                   'wizard/df_treasury_re_schedule_view.xml',
                   'view/df_treasury_credit_letter_view.xml',
                   'view/df_treasury_effect_view.xml',
                   'view/df_treasury_talonary_view.xml',
                   'view/df_treasury_change_letter_view.xml',
                   'view/df_treasury_be_payment_view.xml',
                   'wizard/df_treasury_statement_view.xml',
                   'view/df_partner_view.xml',
#                   'workflow/df_treasury_credit_letter_workflow.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
