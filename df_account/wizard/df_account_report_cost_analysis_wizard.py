from osv import fields, osv


class df_account_report_cost_analysis(osv.osv_memory):
    _inherit = "account.report.general.ledger"
    _name = "df_account.report.cost.analysis"
    _description = "Cost Analysis Report"

    _columns = {
        'journal_ids': fields.many2many('account.journal',
                    'df_account_report_general_cost_analysis_rel',
                    'account_id', 'journal_id', 'Journals', required=True),
        'period_from': fields.many2one('account.period', 'Period',
                                       required=True),
        'display_account': fields.selection([('all', 'All'),
                                         ('movement', 'With movements'),
                                         ('not_zero',
                                          'With balance is not equal to 0')],
                                          'Display Accounts', required=True),
        'account_type': fields.selection([('income', 'Income'),
                                         ('expense', 'Expense'),
                                         ('all','All')],
                                          'Account Types', required=True),
    }

    _defaults = {
         'display_account': 'all',
         'account_type': 'all',
    }

    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data = self.pre_print_report(cr, uid, ids, data, context=context)
        data['form'].update(self.read(cr, uid, ids, ['landscape',
                         'initial_balance', 'amount_currency', 'sortby', 'account_type' ])[0])
        if not data['form']['fiscalyear_id']:
            data['form'].update({'initial_balance': False})
        if data['form']['landscape']:
            return {
                'type': 'ir.actions.report.xml',
                'report_name': 'df_account_cost_analysis_report',
                'datas': data
                    }
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_account_cost_analysis_report',
            'datas': data
                }

df_account_report_cost_analysis()
