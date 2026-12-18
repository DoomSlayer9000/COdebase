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
#     ============================================================================
#
#         name: Accounting
#         parent menu: None
#         action: None
#         update or delete: Updates the "open_board_account" action
#         description: Menu to access to Account Module
#         ------------------------------------------------------------------------
#         name: Journal Entries
#         parent menu: account.menu_finance
#         action: None
#         update or delete: None
#         description: Menu to access to Journal Entries
#         ------------------------------------------------------------------------
#         name: Journal Items
#         parent menu: account.menu_finance_entries
#         action: None
#         update or delete: None
#         description: Menu to access to Journal Items
#         ------------------------------------------------------------------------
#         name: Journal Items
#         parent menu: account.menu_action_account_moves_all
#         action: account.action_account_moves_all_a
#         update or delete: None
#         description: Menu to access to Journal Items
#         ------------------------------------------------------------------------ 
#         name: Reconciliation: Go to Next Partner
#         parent menu: account.menu_action_account_moves_all
#         action: account.ir_actions_server_action_wizard_reconcile_partner_process
#         update or delete: None
#         description: Menu to access to Reconciliation: Go to Next Partner
#         ------------------------------------------------------------------------ 
#         name: Journal Entries
#         parent menu: account.menu_finance_entries
#         action: account.action_move_journal_line
#         update or delete: None
#         description: Menu to access to Journal Entries
#         ------------------------------------------------------------------------
#         name: Analytic Journal Items
#         parent menu: account.menu_finance_entries
#         action: account.action_account_analytic_journal_open_form
#         update or delete: None
#         description: Menu to access to Analytic Journal Items
#         ------------------------------------------------------------------------
#         name: Charts
#         parent menu: account.menu_finance
#         action: None
#         update or delete: None
#         description: Menu to access to Charts
#         ------------------------------------------------------------------------
#         name: Chart of Accounts
#         parent menu: account.menu_finance_charts
#         action: account.action_account_chart
#         update or delete: None
#         description: Menu to access to Chart of Accounts
#         ------------------------------------------------------------------------
#         name: Chart of Analytic Accounts
#         parent menu: account.menu_finance_charts
#         action: account.action_account_analytic_chart
#         update or delete: None
#         description: Menu to access to Chart of Analytic Accounts
#         ------------------------------------------------------------------------
#         name: Chart of Taxes
#         parent menu: account.menu_finance_charts
#         action: account.action_account_tax_chart
#         update or delete: None
#         description: Menu to access to Chart of Taxes
#         ------------------------------------------------------------------------
#         name: Periodical Processing
#         parent menu: account.menu_finance
#         action: None
#         update or delete: None
#         description: Menu to access to Periodical Processing
#         ------------------------------------------------------------------------
#         name: Draft Entries
#         parent menu: account.menu_finance_periodical_processing
#         action: None
#         update or delete: None
#         description: Menu to access to Draft Entries
#         ------------------------------------------------------------------------
#         name: Post Journal Entries
#         parent menu: account.periodical_processing_journal_entries_validation
#         action: account.action_validate_account_move
#         update or delete: None
#         description: Menu to access to Post Journal Entries
#         ------------------------------------------------------------------------
#         name: Reconciliation
#         parent menu: account.menu_finance_periodical_processing
#         action: None
#         update or delete: None
#         description: Menu to access to Reconciliation
#         ------------------------------------------------------------------------
#         name: Manual Reconciliation
#         parent menu: account.periodical_processing_reconciliation
#         action: account.action_account_manual_reconcile
#         update or delete: None
#         description: Menu to access to Manual Reconciliation
#         ------------------------------------------------------------------------
#         name: Automatic Reconciliation
#         parent menu: account.periodical_processing_reconciliation
#         action: account.action_account_automatic_reconcile
#         update or delete: None
#         description: Menu to access to Automatic Reconciliation
#         ------------------------------------------------------------------------
#         name: Recurring Entries
#         parent menu: account.menu_finance_periodical_processing
#         action: None
#         update or delete: None
#         description: Menu to access to Recurring Entries
#         ------------------------------------------------------------------------
#         name: Define Recurring Entries
#         parent account.menu_finance_recurrent_entries
#         action: account.action_subscription_form
#         update or delete: None
#         description: Menu to access to Define Recurring Entries
#         ------------------------------------------------------------------------
#         name: Generate Entries
#         parent account.menu_finance_recurrent_entries
#         action: account.action_account_subscription_generate
#         update or delete: None
#         description: Menu to access to Generate Entries
#         ------------------------------------------------------------------------
#         name: Manual Recurring
#         parent account.menu_finance_recurrent_entries
#         action: account.action_view_account_use_model
#         update or delete: None
#         description: Menu to access to Manual Recurring
#         ------------------------------------------------------------------------
#         name: End of Period
#         parent menu: account.menu_finance_periodical_processing
#         action: None
#         update or delete: None
#         description: Menu to access to End of Period
#         ------------------------------------------------------------------------
#         name: Close a Period
#         parent menu: account.menu_account_end_year_treatments
#         action: account.action_account_period_tree
#         update or delete: None
#         description: Menu to access to Close a Period
#         ------------------------------------------------------------------------
#         name: Generate nominal close
#         parent menu: account.menu_account_end_year_treatments
#         action: df_account.action_account_fiscalyear_close_nominal
#         update or delete: Updates the "df_account.action_account_fiscalyear_close_nominal" action
#         description: Menu to access to Generate nominal close
#         ------------------------------------------------------------------------
#         name: Generate account adjust
#         parent menu: account.menu_account_end_year_treatments
#         action: account.action_account_fiscalyear_close_adjust
#         update or delete: Updates the "account.action_account_fiscalyear_close_adjust" action
#         description: Menu to access to Generate account adjust
#         ------------------------------------------------------------------------
#         name: Generate Opening Entries
#         parent menu: account.menu_account_end_year_treatments
#         action: account.action_account_fiscalyear_close
#         update or delete: None
#         description: Menu to access to Generate Opening Entries
#         ------------------------------------------------------------------------
#         name: Cancel Opening Entries
#         parent menu: account.menu_account_end_year_treatments
#         action: account.action_account_open_closed_fiscalyear
#         update or delete: None
#         description: Menu to access to Cancel Opening Entries
#         ------------------------------------------------------------------------
#         name: Close a Fiscal Year
#         parent menu: account.menu_account_end_year_treatments
#         action: account.action_account_fiscalyear_close_state
#         update or delete: None
#         description: Menu to access to Close a Fiscal Year
#         ------------------------------------------------------------------------
#         name: Reporting
#         parent menu: account.menu_finance
#         action: None
#         update or delete: None
#         description: Menu to access to Reporting
#         ------------------------------------------------------------------------
#         name: Dashboard
#         parent menu: account.menu_finance_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Dashboard
#         ------------------------------------------------------------------------
#         name: Accounting Dashboard
#         parent menu: account.menu_finance_reporting
#         action: account.open_board_account
#         update or delete: None
#         description: Menu to access to Accounting Dashboard
#         ------------------------------------------------------------------------
#         name: Legal Reports
#         parent menu: account.menu_finance_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Legal Reports
#         ------------------------------------------------------------------------
#         name: Accounting Reports
#         parent menu: account.menu_finance_legal_statement
#         action: None
#         update or delete: None
#         description: Menu to access to Accounting Reports
#         ------------------------------------------------------------------------
#         name: General Ledger
#         parent menu: account.final_accounting_reports
#         action: action_df_general_ledger_menu
#         update or delete: None
#         description: Menu to access to General Journals Wizard
#         ------------------------------------------------------------------------
#         name: Operational Voucher
#         parent menu: account.final_accounting_reports
#         action: action_account_operational_voucher
#         update or delete: None
#         description: Menu to access to Operational Voucher Wizard
#         ------------------------------------------------------------------------
#         name: Analysis Report
#         parent menu: account.final_accounting_reports
#         action: action_df_cost_analysis_menu
#         update or delete: None
#         description: Menu to access to Analysis Report Wizard
#         ------------------------------------------------------------------------
#         name: Financial Report
#         parent menu: account.final_accounting_reports
#         action: action_financial_accounting_report
#         update or delete: None
#         description: Menu to access to Financial Report Wizard
#         ------------------------------------------------------------------------
#         name: Trial Balance
#         parent menu: account.final_accounting_reports
#         action: df_account_action_account_balance_menu
#         update or delete: None
#         description: Menu to access to Trial Balance Wizard
#         ------------------------------------------------------------------------
#         name: Journals
#         parent menu: account.menu_finance_legal_statement
#         action: None
#         update or delete: None
#         description: Menu to access to Journals
#         ------------------------------------------------------------------------
#         name: Sale/Purchase Journals
#         parent menu: account.menu_journals_report
#         action: account.action_account_print_sale_purchase_journal
#         update or delete: Updates the "account.menu_account_print_sale_purchase_journal" menu
#         description: Menu to access to Sale/Purchase Journals Report Wizard
#         ------------------------------------------------------------------------
#         name: Journals
#         parent menu: account.menu_journals_report
#         action: account.action_account_print_journal
#         update or delete: Updates the "account.menu_account_print_journal" menu
#         description: Menu to access to Journals Report Wizard
#         ------------------------------------------------------------------------
#         name: General Journals
#         parent menu: account.menu_journals_report
#         action: account.action_account_general_journal
#         update or delete: Updates the "account.menu_account_general_journal" menu
#         description: Menu to access to General Journals Wizard
#         ------------------------------------------------------------------------
#         name: Centralizing Journal
#         parent menu: account.menu_journals_report
#         action: account.action_account_central_journal
#         update or delete: Updates the "account.menu_account_central_journal" menu 
#         description: Menu to access to Aged Partner Balance Wizard
#         ------------------------------------------------------------------------
#         name: Generic Reporting
#         parent menu: account.menu_finance_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Generic Reporting
#         ------------------------------------------------------------------------
#         name: Partners
#         parent menu: account.menu_finance_generic_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Partners
#         ------------------------------------------------------------------------
#         name: Partner Balance
#         parent menu: account.next_id_22
#         action: account.action_account_partner_balance
#         update or delete: None
#         description: Menu to access to Partner Balance
#         ------------------------------------------------------------------------
#         name: Aged Partner Balance
#         parent menu: account.next_id_22
#         action: df_account_action_account_aged_balance_view
#         update or delete: Updates the "account.menu_aged_trial_balance" menu 
#         description: Menu to access to Aged Partner Balance Wizard
#         ------------------------------------------------------------------------
#         name: Partner Ledger
#         parent menu: account.next_id_22
#         action: df_account_action_account_partner_ledger
#         update or delete: Updates the "account.menu_account_partner_ledger" menu
#         description: Menu to access to Partner Ledger Wizard
#         ------------------------------------------------------------------------
#         name: Taxes
#         parent menu: account.menu_finance_generic_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Taxes
#         ------------------------------------------------------------------------
#         name: Taxes Report
#         parent menu: account.menu_tax_report
#         action: account.action_account_vat_declaration
#         update or delete: None
#         description: Menu to access to Taxes Report
#         ------------------------------------------------------------------------
#         name: Analytic
#         parent menu: account.menu_finance_generic_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Analytic
#         ------------------------------------------------------------------------
#         name: Print Analytic Journals
#         parent menu: account.next_id_40
#         action: account.action_account_analytic_journal_tree
#         update or delete: None
#         description: Menu to access to Print Analytic Journals
#         ------------------------------------------------------------------------
#         name: Multi-Currencies
#         parent menu: account.menu_finance_generic_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Multi-Currencies
#         ------------------------------------------------------------------------
#         name: Unrealized Gain or Loss
#         parent menu: account.menu_multi_currency
#         action: account.action_account_gain_loss
#         update or delete: None
#         description: Menu to access to Unrealized Gain or Loss
#         ------------------------------------------------------------------------
#         name: Statistic Reports
#         parent menu: account.menu_finance_reporting
#         action: None
#         update or delete: None
#         description: Menu to access to Statistic Reports
#         ------------------------------------------------------------------------
#         name: Entries Analysis
#         parent menu: account.menu_finance_statistic_report_statement
#         action: account.action_account_entries_report_all
#         update or delete: None
#         description: Menu to access to Entries Analysis
#         ------------------------------------------------------------------------
#         name: Statistic ReportsAnalytic Entries Analysis
#         parent menu: account.menu_finance_statistic_report_statement
#         action: account.action_analytic_entries_report
#         update or delete: None
#         description: Menu to access to Analytic Entries Analysis
#         ------------------------------------------------------------------------
#         name: Configuration
#         parent menu: account.menu_finance
#         action: None
#         update or delete: None
#         description: Menu to access to Configuration
#         ------------------------------------------------------------------------
#         name: Accounting Information
#         parent menu: account.menu_finance_configuration
#         action: None
#         update or delete: Update the name in the menu
#         description: Menu to access to Accounting Information
#         ------------------------------------------------------------------------
#         name: New Company Financial Setting
#         parent menu: account.menu_finance_accounting
#         action: account.ir_actions_server_action_wizard_multi_chart
#         update or delete: None
#         description: Menu to access to New Company Financial Setting
#         ------------------------------------------------------------------------
#         name: Period
#         parent menu: account.menu_finance_accounting
#         action: None
#         update or delete: None
#         description: Menu to access to Period
#         ------------------------------------------------------------------------
#         name: Fiscal Years
#         parent menu: account.next_id_23
#         action: account.action_account_fiscalyear_form
#         update or delete: None
#         description: Menu to access to Fiscal Years
#         ------------------------------------------------------------------------
#         name: Periods
#         parent menu: account.next_id_23
#         action: account.action_account_period_form
#         update or delete: None
#         description: Menu to access to Periods
#         ------------------------------------------------------------------------
#         name: Journals
#         parent menu: account.menu_finance_accounting
#         action: None
#         update or delete: None
#         description: Menu to access to Journals
#         ------------------------------------------------------------------------
#         name: Journals
#         parent menu: account.menu_journals
#         action: account.action_account_journal_form
#         update or delete: None
#         description: Menu to access to Journals
#         ------------------------------------------------------------------------
#         name: Journal Views
#         parent menu: account.menu_journals
#         action: account.action_account_journal_view
#         update or delete: None
#         description: Menu to access to Journal Views
#         ------------------------------------------------------------------------
#         name: Accounts
#         parent menu: account.menu_finance_accounting
#         action: None
#         update or delete: None
#         description: Menu to access to Accounts
#         ------------------------------------------------------------------------
#         name: Accounts
#         parent menu: account.account_account_menu
#         action: account.action_account_form
#         update or delete: None
#         description: Menu to access to Accounts
#         ------------------------------------------------------------------------
#         name: Account Format
#         parent menu: account.account_account_menu
#         action: None
#         update or delete: None
#         description: Menu to access to Account Format
#         ------------------------------------------------------------------------
#         name: Format
#         parent menu: account.menu_action_account_format
#         action: df_account.action_account_format
#         update or delete: None
#         description: Menu to access to Format
#         ------------------------------------------------------------------------
#         name: Format Lines
#         parent menu: account.menu_action_account_format
#         action: account.action_account_format_line
#         update or delete: None
#         description: Menu to access to Format Lines
#         ------------------------------------------------------------------------
#         name: Account Types
#         parent menu: account.account_account_menu
#         action: account.action_account_type_form
#         update or delete: None
#         description: Menu to access to Account Types
#         ------------------------------------------------------------------------
#         name: Taxes
#         parent menu: account.menu_finance_accounting
#         action: None
#         update or delete: None
#         description: Menu to access to Taxes
#         ------------------------------------------------------------------------
#         name: Taxes
#         parent menu: account.next_id_27
#         action: account.action_tax_form
#         update or delete: None
#         description: Menu to access to Taxes
#         ------------------------------------------------------------------------
#         name: Tax codes
#         parent menu: account.next_id_27
#         action: account.action_tax_code_list
#         update or delete: None
#         description: Menu to access to Tax codes
#         ------------------------------------------------------------------------
#         name: Fiscal Positions
#         parent menu: account.next_id_27
#         action: account.action_account_fiscal_position_form
#         update or delete: None
#         description: Menu to access to Fiscal Positions
#         ------------------------------------------------------------------------
#         name: Financial Reports
#         parent menu: account.menu_finance_accounting
#         action: None
#         update or delete: None
#         description: Menu to access to Financial Reports
#         ------------------------------------------------------------------------
#         name: Financial Reports
#         parent menu: account.menu_account_reports
#         action: account.action_account_financial_report_tree
#         update or delete: None
#         description: Menu to access to Financial Reports
#         ------------------------------------------------------------------------
#         name: Account Reports Hierarchy
#         parent menu: account.menu_account_reports
#         action: account.action_account_report_tree_hierarchy
#         update or delete: None
#         description: Menu to access to Account Reports Hierarchy
#         ------------------------------------------------------------------------
#         name: Analytic Accounting
#         parent menu: account.menu_finance_configuration
#         action: None
#         update or delete: None
#         description: Menu to access to Analytic Accounting
#         ------------------------------------------------------------------------
#         name: Analytic Journals
#         parent menu: account.menu_analytic_accounting
#         action: account.action_account_analytic_journal_form
#         update or delete: None
#         description: Menu to access to Analytic Journals
#         ------------------------------------------------------------------------
#         name: Analytic Accounts
#         parent menu: account.menu_analytic_accounting
#         action: account.action_account_analytic_account_form
#         update or delete: None
#         description: Menu to access to Analytic Accounts
#         ------------------------------------------------------------------------
#         name: Miscellaneous
#         parent menu: account.menu_finance_configuration
#         action: None
#         update or delete: None
#         description: Menu to access to Miscellaneous
#         ------------------------------------------------------------------------
#         name: Recurring Models
#         parent menu: account.menu_configuration_misc
#         action: account.action_model_form
#         update or delete: None
#         description: Menu to access to Recurring Models
#         ------------------------------------------------------------------------
#         name: Payment Terms
#         parent menu: account.menu_configuration_misc
#         action: account.action_payment_term_form
#         update or delete: None
#         description: Menu to access to Payment Terms
#         ------------------------------------------------------------------------
#         name: Currencies
#         parent menu: account.menu_configuration_misc
#         action: base.action_currency_form
#         update or delete: None
#         description: Menu to access to Currencies
#         ------------------------------------------------------------------------
#         name: Email Templates
#         parent menu: account.action_email_templates
#         action: account.action_payment_term_form
#         update or delete: None
#         description: Menu to access to Email Templates
#         ------------------------------------------------------------------------
#         
#     ACTIONS
#     ============================================================================
#         name: Journal Entries
#         type: ir.actions.act_window
#         description: Action to access to Journal Items across its menu 
#         model: account.move
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Analytic Journal Items
#         type: ir.actions.act_window
#         description: Action to access to Analytic Journal Items across its menu 
#         model: account.analytic.line
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Journal Items
#         type: ir.actions.act_window
#         description: Action to access to Journal Items across its menu 
#         model: account.move.line
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Reconciliation: Go to Next Partner
#         type: ir.actions.act_window
#         description: Action to access to Reconciliation: Go to Next Partner aanalytic.entries.reportcross its menu 
#         model: account.partner.reconcile.process
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Chart of Accounts
#         type: ir.actions.act_window
#         description: Action to access to Chart of Accounts across its menu 
#         model: account.chart
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Chart of Analytic Accounts
#         type: ir.actions.act_window
#         description: Action to access to Chart of Analytic Accounts across its menu 
#         model: account.analytic.chart
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Chart of Taxes
#         type: ir.actions.act_window
#         description: Action to access to Chart of Taxes across its menu 
#         model: account.tax.chart
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Post Journal Entries
#         type: ir.actions.act_window
#         description: Action to access to Post Journal Entries across its menu 
#         model: validate.account.move.lines
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Journal Items
#         type: ir.actions.act_window
#         description: Action to access to Journal Items across its menu 
#         model: account.move.line
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Account Automatic Reconcile
#         type: ir.actions.act_window
#         description: Action to access to Account Automatic Reconcile across its menu 
#         model: account.automatic.reconcile
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Recurring Lines
#         type: ir.actions.act_window
#         description: Action to access to Recurring Lines across its menu 
#         model: account.subscription
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Manual Recurring
#         type: ir.actions.act_window
#         description: Action to access to Manual Recurring across its menu 
#         model: account.use.model
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Generate Entries
#         type: ir.actions.act_window
#         description: Action to access to Generate Entries across its menu 
#         model: account.subscription.generate
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Close a Period
#         type: ir.actions.act_window
#         description: Action to access to Close a Period across its menu 
#         model: account.period
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Generate nominal close
#         type: ir.actions.act_window
#         description: Action to access to Generate nominal close across its menu 
#         model: account.fiscalyear.close
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Generate Opening Entries
#         type: ir.actions.act_window
#         description: Action to access to Generate Opening Entries across its menu 
#         model: account.fiscalyear.close
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Cancel Opening Entries
#         type: ir.actions.act_window
#         description: Action to access to Cancel Opening Entries across its menu 
#         model: account.open.closed.fiscalyear
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Close a Fiscal Year
#         type: ir.actions.act_window
#         description: Action to access to Close a Fiscal Year across its menu 
#         model: account.fiscalyear.close.state
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Accounting Dashboard
#         type: ir.actions.act_window
#         description: Action to access to Accounting Dashboard across its menu 
#         model: board.board
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: General Ledger Report
#         type: ir.actions.act_window
#         description: Action to access to General Ledger Wizard across its menu 
#         model: df_account.report.general.ledger
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Operational Voucher Report
#         type: ir.actions.act_window
#         description: Action to access to Operational Voucher Wizard across its menu 
#         model: df_account.operational.voucher
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Analysis Report
#         type: ir.actions.act_window
#         description: Action to access to Analysis Report Wizard across its menu 
#         model: df_account.report.cost.analysis
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Financial Report
#         type: ir.actions.act_window
#         description: Action to access to Financial Report Wizard across its menu 
#         model: df_account.financial.accounting.report
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Trial Balance
#         type: ir.actions.act_window
#         description: Action to access to Trial Balance Wizard across its menu 
#         model: df_account.report.account.balance
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Print Sale/Purchase Journal
#         type: ir.actions.act_window
#         description: Action to access to Sale/Purchase Journals Report Wizard across its menu 
#         model: account.print.journal
#         update or delete: Updates the "account.action_account_print_sale_purchase_journal" action
#         ------------------------------------------------------------------------
#         name: Account Print Journal
#         type: ir.actions.act_window
#         description: Action to access to Journals Report Wizard across its menu 
#         model: account.print.journal
#         update or delete: Updates the "account.action_account_print_journal" action
#         ------------------------------------------------------------------------
#         name: Account General Journal
#         type: ir.actions.act_window
#         description: Action to access to Account General Journal Wizard across its menu 
#         model: account.general.journal
#         update or delete: Updates the "account.action_account_general_journal" action
#         ------------------------------------------------------------------------
#         name: Account Central Journal
#         type: ir.actions.act_window
#         description: Action to access to Account Central Journal Wizard across its menu 
#         model: account.central.journal
#         update or delete: Updates the "account.action_account_central_journal" action
#         ------------------------------------------------------------------------
#         name: Partner Balance
#         type: ir.actions.act_window
#         description: Action to access to Partner Balance across its menu 
#         model: account.partner.balance
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Aged Partner Balance
#         type: ir.actions.act_window
#         description: Action to access to Aged Partner Balance Wizard across its menu 
#         model: account.aged.trial.balance
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Select Period
#         type: ir.actions.act_window
#         description: Action to access to Partner Ledger Wizard across its menu 
#         model: account.partner.ledger
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Account Vat Declaration
#         type: ir.actions.act_window
#         description: Action to access to Account Vat Declaration across its menu 
#         model: account.vat.declaration
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Print Analytic Journals
#         type: ir.actions.act_window
#         description: Action to access to Print Analytic Journals across its menu 
#         model: account.analytic.journal
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Unrealized Gain or Loss
#         type: ir.actions.act_window
#         description: Action to access to Unrealized Gain or Loss across its menu 
#         model: account.account
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Entries Analysis
#         type: ir.actions.act_window
#         description: Action to access to Entries Analysis across its menu 
#         model: account.entries.report
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Analytic Entries Analysis
#         type: ir.actions.act_window
#         description: Action to access to Analytic Entries Analysis across its menu 
#         model: analytic.entries.report
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: New Company Financial Setting
#         type: ir.actions.act_window
#         description: Action to access to New Company Financial Setting across its menu 
#         model: base.model_ir_actions_tod
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Fiscal Years
#         type: ir.actions.act_window
#         description: Action to access to New Company Financial Setting across its menu 
#         model: account.fiscal.years
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Periods
#         type: ir.actions.act_window
#         description: Action to access to Periods across its menu 
#         model: account.period
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Journals
#         type: ir.actions.act_window
#         description: Action to access to Journals across its menu 
#         model: account.journal
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Journal Views
#         type: ir.actions.act_window
#         description: Action to access to Journal Views across its menu 
#         model: account.journal.vie
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Accounts
#         type: ir.actions.act_window
#         description: Action to access to Accounts across its menu 
#         model: account.account
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Account Format
#         type: ir.actions.act_window
#         description: Action to access to Account Format across its menu 
#         model: df.format
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Account Format Line
#         type: ir.actions.act_window
#         description: Action to access to Account Format Line across its menu 
#         model: df.format.line
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Account Types
#         type: ir.actions.act_window
#         description: Action to access to Account Types across its menu 
#         model: account.account.type
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Taxes
#         type: ir.actions.act_window
#         description: Action to access to Taxes across its menu 
#         model: account.tax
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Tax codes
#         type: ir.actions.act_window
#         description: Action to access to Tax codes across its menu 
#         model: account.tax.code
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Fiscal Positions
#         type: ir.actions.act_window
#         description: Action to access to Fiscal Positions across its menu 
#         model: account.fiscal.position
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Financial Reports
#         type: ir.actions.act_window
#         description: Action to access to Financial Reports across its menu 
#         model: account.financial.report
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Financial Reports Hierarchy
#         type: ir.actions.act_window
#         description: Action to access to Financial Reports Hierarchy across its menu 
#         model: account.financial.report
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Analytic Journals
#         type: ir.actions.act_window
#         description: Action to access to Analytic Journals across its menu 
#         model: account.analytic.journal
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Analytic Accounts
#         type: ir.actions.act_window
#         description: Action to access to Analytic Accounts across its menu 
#         model: account.analytic.account
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Recurring Models
#         type: ir.actions.act_window
#         description: Action to access to Recurring Models across its menu 
#         model: account.model
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Payment Terms
#         type: ir.actions.act_window
#         description: Action to access to Payment Terms across its menu 
#         model: account.payment.term
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Email Templates
#         type: ir.actions.act_window
#         description: Action to access to Email Templates across its menu 
#         model: email.template
#         update or delete: None
#         ------------------------------------------------------------------------
#         name: Currencies
#         type: ir.actions.act_window
#         description: Action to access to Currencies across its menu 
#         model: res.currency
#         update or delete: None
#         ------------------------------------------------------------------------
#         
#     GLOBAL RULES
#     ============================================================================
#         Rule:
#         name: Account Entry
#         model: account.move
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Entry lines
#         model: account.move.line
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Journal Period
#         model: account.journal.period
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Journal multi-company
#         model: account.journal
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Analytic journal multi-company
#         model: account.analytic.journal
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Period multi-company
#         model: account.period
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Fiscal year multi-company
#         model: account.fiscalyear
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Account multi-company
#         model: account.account
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Tax multi-company
#         model: account.tax
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Tax code multi-company
#         model: account.tax.code
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Invoice multi-company
#         model: account.invoice
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Invoice Analysis multi-company
#         model: account.invoice.report
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Account fiscal Mapping company rule
#         model: account.fiscal.position
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Account model company rule
#         model: account.model
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Invoice Line company rule
#         model: account.invoice.line
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Account bank statement company rule
#         model: account.bank.statement
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         Rule:
#         name: Account bank statement line company rule
#         model: account.bank.statement.line
#         rule expression: ['|',('company_id','=',False),
#                               ('company_id','child_of',[user.company_id.id])]
#         ------------------------------------------------------------------------
#         
#     SECURITY ROLES
#     ============================================================================
#         Rol:
#         Name: Invoicing & Payments
#         Inherited: None
#         Purpose: Users with this role only have Read permissions on Accounting.
#                  Also have permission to manage the Invoicing & Payments

#         Access Control List:
#                             account.tax.code: read
#                             account.tax: read
#                             account.invoice: read, write, create, unlink
#                             account.invoice.line: read, write, create, unlink
#                             account.invoice.tax: read, write, create, unlink
#                             account.move: read, write, create, unlink
#                             account.move.line: read, write, create, unlink
#                             account.move.reconcile: read, write, create, unlink
#                             account.journal.period: read, write, create, unlink
#                             account.journal: read
#                             account.period: read
#                             account.fiscalyear.invoice: read
#                             account.entries.report: read
#                             account.journal.view: read, write, create, unlink
#                             account.journal.column: read, write, create, unlink
#                             account.analytic.line: read, write, create, unlink
#                             account.account: read, write, create, unlink
#                             res.partner.address: read, write, create, unlink
#                             account.account.type: read, write, create, unlink
#                             report.account.receivable: read, write, create, unlink
#                             account.sequence.fiscalyear: read, write, create, unlink
#                             account.financial.report: read
#                             df_format: read, write, create, unlink
#                             df_format.line: read, write, create, unlink

#         
#         Menus which has access:
#                                 Accounting(account.menu_finance)
#         
#         Rules associated to the role: none
#         ------------------------------------------------------------------------
#         Rol:
#         Name: Accountant
#         Inherited: Invoicing & Payments
#         Purpose: Users with this role only have Read permissions on Accounting.
#                  Also have permission to manage the Invoicing & Payments

#         Access Control List:
#                             account.bank.statement.line: read, write, create, unlink
#                             product.product.account.user: read 
#                             account.payment.term.line: read
#                             account.account.type: read
#                             account.account: read
#                             account.journal.view: read
#                             account.journal.column: read
#                             account.model: read, write, create, unlink
#                             account.model.line: read, write, create, unlink
#                             account.subscription: read, write, create, unlink
#                             account.subscription.line: read, write, create, unlink
#                             account.bank.statement: read, write, create, unlink
#                             account.payment.term: read
#                             account.analytic.journal: read
#                             account.invoice: read
#                             account.tax.code: read, write, create, unlink
#                             account.cashbox.line: read, write, create, unlink
#                             account.invoice.tax: read
#                             account.invoice.line: read
#                             res.partner.address: read 
#                             account.analytic.account: read, write, create, unlink
#                             account.financial.report: read, write, create, unlink
#                             df.format: read
#                             df.format_line: read
#                             
#         
#         Menus which has access:
#                                 Accounting(account.menu_finance)
#                                 Periodical Processing (account.menu_finance_periodical_processing)
#                                 Charts (account.menu_finance_charts)
#                                 Budgets (account.menu_finance_reporting_budgets)
#                                 Journal Entries (account.menu_finance_entries)
#                                 Journals (account.menu_journals_report)
#                                 Taxes (account.menu_tax_report)
#                                 Dashboard (account.menu_dashboard_acc)
#                                 Unrealized Gain or Loss (account.menu_unrealized_gains_losses)
#                                 Journal Entries (account.menu_action_move_journal_line_form)
#                                 Journal Items (df_account.df_menu_action_account_moves_all)
#         
#         Rules associated to the role: none
#         ------------------------------------------------------------------------
#         Rol:
#         name: Manager
#         Inherited: Accountant
#         Purpose:  Users with this role They handle the accounting management. 
#                   Have permission to read, create, modify and delete.

#         Access Control List:
#                             account.fiscal.position.tax.template: read, write, create, unlink
#                             account.journal.period: read
#                             account.subscription.line: read
#                             account.account.template: read, write, create, unlink
#                             account.tax.code.template: read, write, create, unlink
#                             account.chart.template: read, write, create, unlink
#                             account.tax.template: read, write, create, unlink
#                             account.analytic.line: read
#                             account.payment.term: read, write, create, unlink
#                             account.payment.term.line: read, write, create, unlink
#                             account.tax: read, write, create, unlink
#                             account.journal: read, write, create, unlink
#                             account.period: read, write, create, unlink
#                             account.analytic.journal: read, write, create, unlink
#                             account.fiscalyear: read, write, create, unlink
#                             res.currency: read, write, create, unlink
#                             res.currency.rate: read, write, create, unlink
#                             res.currency.rate.type: read, write, create, unlink
#                             account.fiscal.position: read, write, create, unlink
#                             account.fiscal.position.tax: read, write, create, unlink
#                             account.fiscal.position: read, write, create, unlink
#                             account.fiscal.position.template: read, write, create, unlink
#                             account.subscription: read
#                             account.account.template: read, write, create, unlink
#                             report.aged.receivable: read, write, create, unlink
#                             report.invoice.created: read, write, create, unlink
#                             report.account_type.sales: read, write, create, unlink
#                             report.account.sales: read, write, create, unlink
#                             account.invoice.report: read, write, create, unlink
#                             res_partner: read
#                             account.move.line: read
#                             account.move: read
#                             account.entries.report: read, write, create, unlink
#                             analytic.entries.report: read
#                             account.move.reconcile: read
#                             account.treasury.report.manager: read
#                             df.format: read, write, create, unlink
#                             df.format.line: read, write, create, unlink
#                             df.subsystem: read, write, create, unlink
#                             account.period.close: read, write, create, unlink
#                             account.journal.analysis: read, write, create, unlink
#                             account.journal.analysis.type.internal: read
#                             account.journal.analysis.analytic.account: read, write, create, unlink
#         
#         Menus which has access:
#                                 Accounting(menu_finance)
#                                 Periodical Processing (menu_finance_periodical_processing)
#                                 Configuration (menu_finance_configuration)
#                                 Journals (menu_journals)
#                                 Journal Entries (menu_finance_entries)
#                                 Journals (menu_journals_report)
#                                 Taxes (menu_tax_report)
#                                 Dashboard (menu_dashboard_acc)
#                                 Journal Items (menu_eaction_account_moves_sale)
#                                 Journal Items (menu_action_account_moves_bank)
#                                 Journal Items (menu_eaction_account_moves_purchase)
#                                 General Ledger (menu_general_ledger)
#                                 Partner Ledger (menu_account_partner_ledger)
#                                 Chart of Taxes (menu_action_tax_code_tree)
#                                 Entries Analysis (menu_action_account_entries_report_all)
#                                 Monthly Turnover (act_account_invoice_partner_relation)
#                                 Treasury Analysis (menu_action_account_treasury_report_all)
#         
#         Rules associated to the role: none
#         ------------------------------------------------------------------------

{
    "name": "Account - Base",
    "version": "1.0",
    "author": "Desoft'",
    "category": 'DesoftERP - Account',
    'complexity': "easy",
    "description": """Account Base Module""",
    'website': 'http://www.desoft.cu',
    'images': [],
    'init_xml': [],
    "depends": ["df_base", "account_accountant", "df_indicator"],
    'update_xml': [
        'security/account_security.xml',
        'security/ir.model.access.csv',
        'view/df_account_format_view.xml',
        'view/df_account_view.xml',
        'view/df_account_journal_view.xml',
        'view/df_account_wizard_multi_chart.xml',
        'view/df_account_installer.xml',
        'view/df_bank_account_menu.xml',
        'view/df_bank_account_view.xml',
        'view/df_account_partner_view.xml',
        'view/df_account_financial_report_view.xml',
        'view/df_account_model_view.xml',
        'view/df_hide_menu.xml',
        'view/df_account_partner_view.xml',
        'view/df_account_move_view.xml',
        'view/df_account_tax_view.xml',
        'view/df_account_analytic_line_view.xml',
        'wizard/df_account_report_general_ledger_view.xml',
        'wizard/df_account_operational_voucher_view.xml',
        'wizard/df_account_report_cost_analysis_view.xml',
        'wizard/df_account_report_print_journal_view.xml',
        'wizard/df_account_report_general_journal_view.xml',
        'wizard/df_account_report_central_journal_view.xml',
        'report/df_account_analytic_entries_report_view.xml',
        'view/df_partner_view.xml',
        'view/df_company_view.xml',
        'wizard/df_account_financial_accounting_report_view.xml',
        'wizard/df_account_report_account_balance_view.xml',
        'wizard/df_account_report_partner_ledger_view.xml',
        'wizard/df_account_fiscalyear_close_view.xml',
        'wizard/df_account_report_aged_partner_balance_view.xml',
        'view/df_account_period_close_view.xml',
        'data/df_account_res_partner_bank.xml',
        'data/df_account_data.xml',
        'data/df_account_tax_data.xml',
        'view/df_account_delete_menu.xml',
        'view/df_account_analytic_view.xml',
        'view/df_account_board_account_view.xml',
        'view/df_account_unreconcile_view.xml',
        'view/df_account_validate_move_view.xml',
        'view/df_account_payment_term_view.xml',
        'view/df_account_fiscal_year_view.xml',
        'view/df_account_chart_view.xml',
        'view/df_account_gain_loss_view.xml',
        'view/df_account_product_view.xml',
        'view/df_reconcile_partner_process_view.xml',
        
    ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'auto_install': False,
    'application': True,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
