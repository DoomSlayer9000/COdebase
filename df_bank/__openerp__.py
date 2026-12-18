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
    "name": "Finance - Bank",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Finance - Bank""",
    'website': 'http://www.desoft.cu',
    'images': [],
    'init_xml': [],
    "depends": [
                'df_treasury',
                'account_bank_statement_extensions',
    ],
    'update_xml': [
                   'security/df_bank_security.xml',
                   'security/ir.model.access.csv',
                   'view/df_bank_main_menu.xml',
                   'data/df_statement_sequence.xml',
                   'view/df_bank_transaction_view.xml',
                   'view/df_bank_statements_view.xml',
                   'view/df_adjustment_bank_view.xml',
                   'view/df_automatic_bank_charges_view.xml',
                   'view/df_automatic_payments_view.xml',
                   'view/df_bank_commission_view.xml',
                   'view/df_bank_surcharge_view.xml',
                   'view/df_select_document_memory_view.xml',
                   'view/df_bank_account_from_statement_view.xml',
                   'view/df_bank_conciliation_view.xml',
                   'view/df_see_conciliation_view.xml',
                   'report/report_conciliation.xml',
                   'report/report_conciliation_expenses_in_transit.xml',
                   'report/report_bank_conciliation_transit_revenue.xml',
                   'report/report_bank_conciliation_canceled_expenses.xml',
                   'report/report_bank_conciliation_revenue_canceled.xml',
                   'report/report_bank_conciliation_expenses_cast.xml',
                   'report/report_bank_conciliation_issued_income.xml',
                   'report/report_account_statement.xml',
                   'view/df_see_document_memory_view.xml',
                   'view/df_see_document_memory_expenses_view.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False,
}
#jsdjjdjdjdjdjdjdjdjdjdjd
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
