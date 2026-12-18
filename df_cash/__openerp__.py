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
    "name": "Finance - Cash",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Finance - Cash""",
    'website': 'http://www.desoft.cu',
    'images': [],
    'init_xml': ['data/details_cash_data.xml',
                 'data/cash_fund_data.xml'],
    "depends": ['df_finance'],
    'update_xml': [
                   'security/df_cash_security.xml',
                   'security/ir.model.access.csv',
                   'view/df_cash_main_menu.xml',
                   'view/df_cash_config_view.xml',
                   'view/df_cash_check_view.xml',
                   'view/df_cash_fund_view.xml',
                   'view/df_other_value_view.xml',
                   'view/df_cash_count_view.xml',
                   'view/df_cash_document_view.xml',
                   'view/df_reimbursement_view.xml',
                   'view/df_cash_deposit_view.xml',
                   'view/df_check_deposit_view.xml',
                   'view/df_petty_payment_voucher_view.xml',
                   'view/df_advanced_petty_payment_view.xml',
                   'view/df_advanced_traveler_payment_view.xml',
                   'view/df_check_income_receipt_view.xml',
                   'view/df_cash_income_receipt_view.xml',
                   'view/df_cash_talonary_view.xml',
                   'view/df_finance_document_view.xml',
                   'view/df_cash_close_view.xml',
                   'workflow/df_cash_document_workflow.xml',
                   'wizard/df_cash_fund_cancel_view.xml',
                   'wizard/df_cash_document_line_update.xml',
                   'report/report_cash_document.xml',
                   'report/report_cash_count.xml',
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False,

}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
