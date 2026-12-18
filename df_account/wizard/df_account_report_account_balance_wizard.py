from osv import fields, osv


class df_account_report_account_balance(osv.osv_memory):
    """
    Class purpose:
        - Solution accounting class "df_account.report.account.balance" to filter 
          and configure the operational voucher options.

    Type of inheritances used:
        - Prototype Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of Trial Balance Report class (account.balance.report).

    Inherited model:
        - account.balance.report

    Model Fields:
        - journal_ids: { type: (many2many), help: (List of journal to print its account balances) }
    Related Views: "df_account_report_balance_view"

    """
    _inherit = "account.balance.report"
    _name = "df_account.report.account.balance"
    _description = 'Trial Balance Report For DF_ACCOUNT'

    _columns = {
        'journal_ids': fields.many2many('account.journal',
                        'df_account_balance_report_journal_rel', 'account_id',
                        'journal_id', 'Journals', required=True),
    }

    _defaults = {
        'journal_ids': [],
    }

    def _print_report(self, cr, uid, ids, data, context=None):
        '''
        Function _print_report: Returns a dictionary to print a PDF report.
        @param data: the form arguments from view like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a dictionary.
                type: dictionary
        ''' 
        data = self.pre_print_report(cr, uid, ids, data, context=context)
        return {'type': 'ir.actions.report.xml',
                'report_name': 'df_account_balance_report', 'datas': data}

df_account_report_account_balance()
