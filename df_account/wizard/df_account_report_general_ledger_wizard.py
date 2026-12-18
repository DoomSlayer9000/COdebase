from osv import fields, osv
from tools.translate import _


class df_account_report_general_ledger(osv.osv_memory):
    _inherit = "account.report.general.ledger"
    _name = "df_account.report.general.ledger"
    _description = "General Ledger Report"

    def _level_max(self, cr, uid, context=None):
        level = 0
        account_ids = self.pool.get('account.account').search(cr, uid, [])
        for cuenta in self.pool.get('account.account').browse(cr, uid,
                                              account_ids, context=context):
            if cuenta.level > level:
                level = cuenta.level
        res = []
        while level > 0:
            res.append((level, level))
            level = level - 1
        res.sort()
        return res

    _columns = {
        'levels_count': fields.selection(_level_max, 'Detail Levels',
                                         required=True),
        'journal_ids': fields.many2many('account.journal',
                            'df_account_report_general_ledger_journal_rel',
                            'account_id', 'journal_id', 'Journals',
                            required=True),
         'account_ids': fields.many2many('account.account',
                            'df_account_report_general_ledger_account_rel',
                            'general_ledger_id', 'account_id', 'Journals',
                            required=True),  
        
        'amount_currency': fields.boolean("With Currency",
                          help="It adds the currency column if the currency"\
                               "is different then the company currency"),
        'display_account': fields.selection([('all', 'All'),
                             ('movement', 'With movements'),
                             ('not_zero', 'With balance is not equal to 0'),
                             ('specific_accounts', 'Specifics')],
                             'Display Accounts', required=True),
    }

    _defaults = {
         'amount_currency': False,
         'display_account': 'all',
         'levels_count': 1,
    }

    def onchange_display_account(self, cr, uid, ids,
                                    display_account='movement', context=None):
        res = {'value': {}}
        if display_account == 'movement':
            res['value'] = {'levels_count': False}
        return res

    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data = self.pre_print_report(cr, uid, ids, data, context=context)
        data['form'].update(self.read(cr, uid, ids, ['landscape',
         'initial_balance', 'amount_currency', 'sortby', 'levels_count', 'account_ids'])[0])
        if data['form']['display_account']== 'specific_accounts' :
            if not data['form']['account_ids']:
                raise osv.except_osv(_('Error'), _('You must select one or more accounts'))       
            account_ids = data['form']['account_ids']
            account_objs = self.pool.get('account.account').browse(cr, uid, account_ids, context=context)
            level = 0
            for cuenta in account_objs:    
                if cuenta.level > level:
                    level = cuenta.level
            level_detail = int(data['form']['levels_count'])
            if level_detail <level:
                raise osv.except_osv(_('Error'), _('You must select a level detail equal or greater than the maximum level of the selected accounts')+ ' (' + str(level)+')' )    
        
        if not data['form']['fiscalyear_id']:
            data['form'].update({'initial_balance': False})
        if data['form']['landscape']:
            return {
                'type': 'ir.actions.report.xml',
                'report_name': 'df_account_general_ledger_report',
                'datas': data
                    }
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_account_general_ledger_report',
            'datas': data
                }

df_account_report_general_ledger()
