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
    "name": "Treasury - Approval",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Treasury approval module""",
    'website': 'http://www.desoft.cu',
    'images': [
    ],
    'init_xml': [
    ],
    "depends": [
                'df_treasury',
    ],
    'update_xml': [
                   'security/ir.model.access.csv',
                   'view/df_finance_document_inherit_view.xml',
                   'view/df_treasury_credit_letter_inherit_view.xml',
                   'view/df_treasury_effect_inherit_view.xml',
                   'view/df_document_approval_config_view.xml',
                   'view/df_document_approval_member_view.xml',
                   'wizard/df_document_approval_member_wizard_view.xml',
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
