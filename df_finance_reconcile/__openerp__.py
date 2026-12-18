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
    "name": "Finance - Invoice Reconcile Payment",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Finance Commercial Integration""",
    'website': 'http://www.desoft.cu',
    'images': [
        ],
    'init_xml': [
#        'data/document_type_data.xml',
#        'data/module_data.xml',
        ],
    "depends": [
        'df_base_web',
        'df_finance',
        'df_invoice',
        ],
    'update_xml': [
#        'security/df_finance_security.xml',
#        'security/ir.model.access.csv',
        'view/df_account_invoice_view.xml',
        'view/df_finance_document_view.xml',
        'wizard/df_finance_reconcile_view.xml',
#        'workflow/df_treasury_finance_document_workflow.xml',
#        'data/demo.xml',
        ],
    'demo_xml': [
        ],
    'test': [
        ],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
