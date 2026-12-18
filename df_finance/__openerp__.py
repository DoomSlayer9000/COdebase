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


#     MENUS
#     =========================================================================
#
#         name: General
#         parent menu: df_base.df_finance_top_menu
#         action: None
#         update or delete: None
#         description: Menu to access to Finance Module
#         ---------------------------------------------------------------------
#
#         name: General
#         parent menu: df_base.df_finance_report_group_menu
#         action: None
#         update or delete: None
#         description: Menu to access to Finance Report
#         ---------------------------------------------------------------------
#
#         name: General
#         parent menu: df_base.df_finance_conf_group_menu
#         action: None
#         update or delete: None
#         description: Menu to access to Finance Configuration
#         ---------------------------------------------------------------------
#
#         name: Checkbooks
#         parent menu: df_base.df_finance_conf_group_menu
#         action: None
#         update or delete: None
#         description: Menu to access to Finance Checkbooks
#
#
#     GLOBAL RULES
#     =========================================================================
#         Rule:
#         name: Document category multi-company
#         model: df.finance.document.category
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',
#                                             [user.company_id.id])]
#         ---------------------------------------------------------------------
#         Rule:
#         name: Document Talonary multi-company
#         model: df.finance.talonary
#         rule expression: ['|',('company_talonary_id','=',False),
#                               ('company_talonary_id','child_of',
#                                            [user.company_id.id])]
#         ---------------------------------------------------------------------
#
#     SECURITY ROLES
#     =========================================================================
#         Rol:
#         Name: User - Read only
#         Inherited: None
#         Purpose: Users with this role only have ALL permissions in the
#                  Finance Configuration.
#

#         Access Control List:
#                    df.finance.document.category: read, write, create, unlink,
#                    df.finance.document.type: read, write,
#                    df.finance.document: read,
#                    df.finance.document.line: read,
#                    df.finance.state.historic: read,
#                    account.period: read,
#                    account.journal: read,
#                    account.journal.view: read,
#                    account.journal.column: read,
#                    account.journal.period: read,
#                    df.indicator: read, write, create,
#                    df.finance.talonary: read, write, create, unlink,
#                    df.concept: read, write, create, unlink,
#                    res.partner.bank: read, write, create, unlink,
#                    res.partner: read, write, create, unlink,
#                    res.partner.address: read,
#                    res.users: read,
#                    res.partner.category: read,
#                    product.pricelist: read,
#                    res.bank: read, write, create, unlink,
#                    res.partner.bank.type: read, write, create, unlink,
#                    account.account: read,
#                    account.move.line: read,
#                    account.fiscalyear: read,
#                    account.tax: read,
#                    account.account.type: read,
#                    account.move: read, write, create,
#                    account.sequence.fiscalyear: read,
#                    account.analytic.line: read,
#                    product.product: read,
#                    account.bank.statement: read,
#                    ir.property: read,
#                    df.change.state.step: read,

#
#         Menus which has access:
#                      Finance(df_base.df_finance_top_menu)
#                      Finance Reports(df_finance.df_finance_report_group_menu)
#                      Finance(df_finance.df_sequence_group_menu)
#
#         Rules associated to the role: none
#         --------------------------------------------------------------------
#         Rol:
#         Name: Manager
#         Inherited: None
#         Purpose: Users with this role have ALL permissions in the
#                  Finance Module and only read permissions in the
#                  model relationship.
#

#         Access Control List:
#                    df.finance.document.category: read, write, create, unlink,
#                    df.finance.document.type: read, write,
#                    df.finance.document: read, write, create, unlink,
#                    df.finance.document.line: read, write, create, unlink,
#                    df.finance.state.historic: read, write, create, unlink,
#                    account.period: read,
#                    account.journal: read,
#                    account.journal.view: read,
#                    account.journal.column: read,
#                    account.journal.period: read,
#                    df.indicator: read, write, create,
#                    df.finance.talonary: read, write, create, unlink,
#                    df.concept: read, write, create, unlink,
#                    res.partner.bank: read, write, create, unlink,
#                    res.partner: read, write, create, unlink,
#                    res.partner.address: read, write, create, unlink,
#                    res.users: read,
#                    res.partner.category: read,
#                    product.pricelist: read,
#                    res.bank: read, write, create, unlink,
#                    res.partner.bank.type: read, write, create, unlink,
#                    account.account: read,
#                    account.move.line: read, write, create,
#                    account.fiscalyear: read,
#                    account.tax: read,
#                    account.account.type: read,
#                    account.move: read, write, create,
#                    account.sequence.fiscalyear: read,
#                    account.analytic.line: read,
#                    product.product: read,
#                    account.bank.statement: read, write, create, unlink,
#                    ir.property: read, write, create, unlink,
#                    df.change.state.step: read, write, create, unlink,

#
#         Menus which has access:
#                      Finance(df_base.df_finance_top_menu)
#                      Finance Reports(df_finance.df_finance_report_group_menu)
#                      Finance(df_finance.df_sequence_group_menu)
#
#         Rules associated to the role: none
#         --------------------------------------------------------------------

{
    "name": "Finance - Base",
    "version": "1.0",
    "author": "Desoft",
    "category": 'DesoftERP - Finance',
    'complexity': "easy",
    "description": """Finance Base Module""",
    'website': 'http://www.desoft.cu',
    'images': [
    ],
    'init_xml': [
                 'data/document_type_data.xml',
                 'data/module_data.xml',
                 'data/demo.xml',
    ],
    "depends": [
                'df_hr_base',
                'df_indicator',
                'df_account',
    ],
    'update_xml': [
                   'security/df_finance_security.xml',
                   'security/ir.model.access.csv',
                   'view/df_finance_main_menu.xml',
                   'view/df_indicator_view.xml',
                   'view/df_finance_document_view.xml',
                   'view/df_finance_document_line_view.xml',
                   'view/df_finance_document_general_view.xml',
                   'view/df_finance_document_type_view.xml',
                   'view/df_finance_document_category_view.xml',
                   'view/df_finance_talonary_view.xml',
                   'view/df_finance_operation_view.xml',
                   'view/df_partner_inherit_view.xml',
                   'wizard/df_finance_state_historic_view.xml',
                   'wizard/df_finance_document_line_update.xml',
    #              'workflow/df_treasury_finance_document_workflow.xml',
                   'wizard/df_finance_report_wizard_view.xml',
#                   'wizard/df_finance_report_wizard_ext_view.xml',
                   'report/df_finance_reports.xml'
    ],
    'demo_xml': [
    ],
    'test': [
    ],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
