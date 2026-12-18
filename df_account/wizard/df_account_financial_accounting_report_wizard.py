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

from osv import fields, osv


class df_account_financial_accounting_report_wizard(osv.osv_memory):
    """
    Class purpose:
        - Solution accounting class "df_account.financial.accounting.report" to filter 
          and configure the financial accounting report options.

    Type of inheritances used:
        - Prototype Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of Accounting Report class (accounting.report).

    Inherited model:
        - accounting.report

    Model Fields:
        - enable_filter: { type: (boolean), help: (Enables the comparison if it is checked) }
        - account_report_id: { type: (many2one), help: (List of Account Financial Report to select one) }
        - label_filter: { type: (char), help: (Label with the column name to show the comparison in PDF report if "enable_filter" field is checked) }
        - fiscalyear_id_cmp: { type: (many2one), help: (Fiscal Year to compare its data if "enable_filter" field is checked ) }
        - filter_cmp: { type: (select), help: (Field to enable the filters to compare if "enable_filter" field is checked) }
        - period_from_cmp: { type: (many2one), help: (Initial period to compare if "enable_filter" field is checked) }
        - period_to_cmp: { type: (many2one), help: (Final period to compare if "enable_filter" field is checked) }
        - date_from_cmp: { type: (date), help: (Initial date to compare if "enable_filter" field is checked) }
        - date_to_cmp: { type: (date), help: (Final date to compare if "enable_filter" field is checked) }
        - debit_credit: { type: (boolean), help: (This option allow you to get more details about your the way your balances are computed. Because it is space consumming, we do not allow to use it while doing a comparison) }
    Related Views: "df_account_financial_accounting_report_view"

    """
    _name = "df_account.financial.accounting.report"
    _inherit = "accounting.report"
    _description = "Accounting Report"

    _columns = {
        'enable_filter': fields.boolean('Enable Comparison'),
        'account_report_id': fields.many2one('account.financial.report',
                                             'Account Reports', required=True),
        'label_filter': fields.char('Column Label', size=32,
            help="This label will be displayed on report to show the balance"
            "computed for the given comparison filter."),
        'fiscalyear_id_cmp': fields.many2one('account.fiscalyear', 'Fiscal \
        Year', help='Keep empty for all open fiscal year'),
        'filter_cmp': fields.selection([('filter_no', 'No Filters'),
                    ('filter_date', 'Date'), ('filter_period', 'Periods')],
                    "Filter by", required=True),
        'period_from_cmp': fields.many2one('account.period', 'Start Period'),
        'period_to_cmp': fields.many2one('account.period', 'End Period'),
        'date_from_cmp': fields.date("Start Date"),
        'date_to_cmp': fields.date("End Date"),
        'debit_credit': fields.boolean('Display Debit/Credit Columns',
            help="This option allow you to get more details about your the"\
            "way your balances are computed. Because it is space consumming,"\
            "we do not allow to use it while doing a comparison"),
    }

    def _build_comparison_context(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['fiscalyear'] = 'fiscalyear_id_cmp' in data['form'] and\
                                data['form']['fiscalyear_id_cmp'] or False
        result['journal_ids'] = 'journal_ids' in data['form'] and \
                                data['form']['journal_ids'] or False
        result['chart_account_id'] = 'chart_account_id' in data['form']\
                                and data['form']['chart_account_id'] or False
        if data['form']['filter_cmp'] == 'filter_date':
            result['date_from'] = data['form']['date_from_cmp']
            result['date_to'] = data['form']['date_to_cmp']
        elif data['form']['filter_cmp'] == 'filter_period':
            if not data['form']['period_from_cmp'] or not\
                                                data['form']['period_to_cmp']:
                raise osv.except_osv(_('Error'),
                                 _('Select a starting and an ending period'))
            result['period_from'] = data['form']['period_from_cmp']
            result['period_to'] = data['form']['period_to_cmp']
        return result

    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        res = super(df_account_financial_accounting_report_wizard, self).\
                                check_report(cr, uid, ids, context=context)
        data = {}
        data['form'] = self.read(cr, uid, ids, ['account_report_id',
                        'date_from_cmp',  'date_to_cmp',  'fiscalyear_id_cmp',
                        'journal_ids', 'period_from_cmp', 'period_to_cmp',
                        'filter_cmp',  'chart_account_id', 'target_move'],
                         context=context)[0]
        for field in ['fiscalyear_id_cmp', 'chart_account_id',
                      'period_from_cmp', 'period_to_cmp',
                      'account_report_id']:
            if isinstance(data['form'][field], tuple):
                data['form'][field] = data['form'][field][0]
        comparison_context = self._build_comparison_context(cr, uid, ids, data,
                                                            context=context)
        res['datas']['form']['comparison_context'] = comparison_context
        return res


    def _print_report(self, cr, uid, ids, data, context=None):
        data['form'].update(self.read(cr, uid, ids, ['date_from_cmp',
                         'debit_credit', 'date_to_cmp', 'fiscalyear_id_cmp',
                         'period_from_cmp', 'period_to_cmp',  'filter_cmp',
                         'account_report_id', 'enable_filter', 'label_filter'],
                          context=context)[0])
        return {

            'type': 'ir.actions.report.xml',
            'report_name': 'df_account_financial_accounting_report',
            'datas': data,
        }

df_account_financial_accounting_report_wizard()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
