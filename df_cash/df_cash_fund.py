# -*- coding: utf-8 -*-

from osv import fields, osv
import decimal_precision as dp
from tools.translate import _


class df_cash_fund(osv.osv):

    _name = 'df.cash.fund'
    _description = 'Cash Fund'
    _rec_name = 'description'

    def _my_generated_number(self, cr, uid, context=None):
        """
        # generate the consecutive number
        """
        mynumber = 0
        cash_fund_id = self.search(cr, uid, [], limit=1, order="code desc")
        if cash_fund_id:
            mynumber = self.read(cr, uid, cash_fund_id, ['code'],
                                 context=context)[0]['code']
        return mynumber + 1

    def name_get(self, cr, uid, ids, context=None):
        var = []
        if ids:
            for parent in self.browse(cr, uid, ids, context):
                var.append((parent.id, (parent.description and \
                        (parent.description + ' - ' + parent.currency_id.name)
                        or '')))
            return var
        else:
            return var

    def onchange_approved_amount(self, cr, uid, ids, approved_amount,
                                                    fund_type, context=None):
        value = {}
        if fund_type == 'reimbursement':
            value['current_balance'] = approved_amount or 0.0
        if fund_type == 'deposit':
            value['current_balance'] = 0.0
            value['approved_amount'] = 0.0
            value['maximum_amount'] = 0.0
            value['percent_minimum'] = 0.0
        elif fund_type == 'mixed':
            value['current_balance'] = approved_amount or 0.0
        return {'value': value}

    def onchange_journal(self, cr, uid, ids, journal_id, currency_id,
                                                                context=None):
        if context is None:
            context = {}
        res = {}
        if journal_id:
            journal = self.pool.get('account.journal').browse(cr, uid,
                                                journal_id, context=context)
            flag = False
            if len(journal.cash_fund_ids) != 0 or journal.type != 'cash':
                flag = True
            if journal.currency:
                if journal.currency.id != currency_id:
                    flag = True
            if flag:
                res['journal_id'] = None
        return {'value': res}

    def _function_current_balance(self, cr, uid, ids, field_name,
                                                        arg, context=None):
        var = {}
        for cash_fund in self.browse(cr, uid, ids, context=context):
            var[cash_fund.id] = {'current_balance': 0.0}
            cash_document_table = self.pool.get('df.cash.document')
            if cash_fund.fund_type == 'reimbursement':
                cash_document_ids = cash_document_table.search(cr, uid,
                                    ['&', ('fund_type_id', '=', cash_fund.id),
                                    '|', '&', ('state', '=',
                                                    'pend_reimbursement'),
                                     ('type', '=', 'petty_payment_voucher'),
                                    '|', '&', ('state', '=', 'pend_liquidate'),
                                     ('type', 'in', ['advanced_petty_payment',
                                                'advanced_traveler_payment']),
                                     '&', ('state', '=', 'liquidated'),
                                     ('type', '=', 'advanced_traveler_payment')
                                     ],
                                                            context=context)
                var[cash_fund.id]['current_balance'] += \
                                                    cash_fund.approved_amount
                for cash_document in cash_document_table.browse(cr, uid,
                                                        cash_document_ids,
                                                            context=context):
                    if cash_document.type == 'advanced_traveler_payment' and \
                                        cash_document.state == 'liquidated':
                        for line in cash_document.line_ids:
                            var[cash_fund.id]['current_balance'] -= \
                                             line.amount_used
                    else:
                        var[cash_fund.id]['current_balance'] -= \
                                                        cash_document.amount
            elif cash_fund.fund_type == 'deposit':
                cash_document_ids = cash_document_table.search(cr, uid,
                                    [('state', '=', 'pend_deposit'),
                                     ('fund_type_id', '=', cash_fund.id),
                                     ('type', 'in', ['cash_income_receipt',
                                                   'check_income_receipt'])],
                                                            context=context)
                for cash_document in cash_document_table.browse(cr, uid,
                                                        cash_document_ids,
                                                            context=context):
                    var[cash_fund.id]['current_balance'] += \
                                                        cash_document.amount
            elif cash_fund.fund_type == 'mixed':
                debit_document_ids = cash_document_table.search(cr, uid,
                                    ['&', ('fund_type_id', '=', cash_fund.id),
                                    '|', '&', ('state', '=',
                                                    'pend_reimbursement'),
                                     ('type', '=', 'petty_payment_voucher'),
                                    '|', '&', ('state', '=', 'pend_liquidate'),
                                     ('type', 'in', ['advanced_petty_payment',
                                                'advanced_traveler_payment']),
                                     '&', ('state', '=', 'liquidated'),
                                     ('type', '=', 'advanced_traveler_payment')
                                     ],
                                                            context=context)
                var[cash_fund.id]['current_balance'] += \
                                                    cash_fund.approved_amount
                for cash_document in cash_document_table.browse(cr, uid,
                                                        debit_document_ids,
                                                            context=context):
                    if cash_document.type == 'advanced_traveler_payment' and \
                                        cash_document.state == 'liquidated':
                        for line in cash_document.line_ids:
                            var[cash_fund.id]['current_balance'] -= \
                                             line.amount_used
                    else:
                        var[cash_fund.id]['current_balance'] -= \
                                                        cash_document.amount
                credit_document_ids = cash_document_table.search(cr, uid,
                                    [('state', '=', 'pend_deposit'),
                                     ('fund_type_id', '=', cash_fund.id),
                                     ('type', 'in', ['cash_income_receipt',
                                                   'check_income_receipt'])],
                                                            context=context)
                for cash_document in cash_document_table.browse(cr, uid,
                                                        credit_document_ids,
                                                            context=context):
                    var[cash_fund.id]['current_balance'] += \
                                                        cash_document.amount
            elif cash_fund.fund_type == 'payroll':
                var[cash_fund.id]['current_balance'] = \
                                                    cash_fund.approved_amount
            if var[cash_fund.id]['current_balance'] < 0:
                raise osv.except_osv(_('Error'), _('The current balance fund '
                              'is less than the amount to debit.'))
        return var

    def store_function(self, cr, uid, ids, context={}):
        return ids

    def _get_cash_fund_ids(self, cr, uid, ids, context={}):
        res = {}
        cash_document_ids = self.pool.get('df.cash.document').browse(cr, uid,
                                                        ids, context=context)
        for cash_document in cash_document_ids:
            res[cash_document.fund_type_id.id] = True
        return res.keys()

    def _function_edit_cash_fund(self, cr, uid, ids, field_name,
                                                        arg, context=None):
        if context is None:
            context = {}
        res = {}
        pool_cash_document = self.pool.get('df.cash.document')
        pool_cash_count = self.pool.get('df.cash.count')
        for id_ in ids:
            cash_document_ids = pool_cash_document.search(cr,
                                            uid, [('fund_type_id', '=', id_)],
                                            context=context)
            cash_count_ids = pool_cash_count.search(cr,
                                            uid, [('fund_type_id', '=', id_)],
                                            context=context)
            if len(cash_document_ids) != 0:
                res[id_] = False
            elif len(cash_count_ids) != 0:
                res[id_] = False
            else:
                res[id_] = True
        return res

    _columns = {
        'company_id':
            fields.many2one('res.company', 'Company', required=True,
                            help="Name of entity that owns the cash fund"),
        'code':
            fields.integer('Code', required=True,
                            help="Code from identification number"),
        'description':
            fields.char('Description', size=64, required=True,
                            help="Name or description of the cash fund"),
        'date_approval':
            fields.date('Date approval',
                        help="Date of approval of the cash fund"),
        'fund_type':
            fields.selection([('reimbursement', 'Reimbursement'),
                                ('deposit', 'Deposit'),
                                ('payroll', 'Payroll'),
                                ('mixed', 'Mixed')],
                                'Fund type', required=True,
                                help="Type of the cash fund"),
        'currency_id':
            fields.many2one('res.currency', 'Currency', required=True,
                            help="Currency in which the cash fund operates"),
        'fund_state':
            fields.selection([('draft', 'Draft'),
                              ('constituted', 'Constituted'),
                              ('closed', 'Closed'),
                                   ('cancelled', 'Cancelled')],
                                    'Fund state', required=True,
                                    help="State in which the cash fund"),
        'type_':
            fields.selection([('check', 'Check_'),
                              ('cash', 'Cash_')],
                            'Type', help="Specification of the fund"),
        'resolutions':
            fields.binary('Resolutions',
                    help="Resolutions associated with cash fund in digital"),
        'comments':
            fields.text('Comments', size=64,
                            help="Comments associated cash fund"),
        'current_balance':
            fields.function(_function_current_balance, type='float',
                                digits_compute=dp.get_precision('Account'),
                                multi='total_amount',
                                store={
                                       'df.cash.fund': (store_function,
                                     ['document_ids', 'approved_amount'], 10),
                                       'df.cash.document': (_get_cash_fund_ids,
                                     ['state', 'fund_type_id'], 10),
                                },
                                string="Current balance",
        help="Current balance calculated according to the documents "
                                            "associated with the cash fund"),
        'approved_amount':
            fields.float('Approved amount',
                        help='Approved amount for the fund.'),
        'maximum_amount':
            fields.float('Maximum amount',
                        help='Maximum amount to cover'),
        'percent_minimum':
            fields.float('Percent minimum',
                        help='Percent minimum to request reimbursement'),
        'document_ids':
                fields.one2many('df.cash.document', 'fund_type_id',
                                            'Cash Document'),
        'currency_coins_dtls_ids':
            fields.related('currency_id', 'currency_coins_dtls_ids',
                           'denomination', string='Currency Coins',
                            type="float"),
        'currency_bills_dtls_ids':
            fields.related('currency_id', 'currency_bills_dtls_ids',
                           'denomination', string='Currency Bills',
                            type="float"),
        'journal_id':
            fields.many2one('account.journal', 'Journal',
                            help="Journal"),
        'edit':
            fields.function(_function_edit_cash_fund,
                            type='boolean', string="Allow edit cash fund"),
    }

    _sql_constraints = [
        ('code_uniq', 'unique(code,company_id)',
            'The code already exists!!!'),
        ('desc_currency', 'unique(description, currency_id)',
            'Already exists that description and currency!!!'),
        ('chk_amount2', 'CHECK(maximum_amount >= 0)',
            'The maximum amount is invalid!'),
        ('chk_amount', 'CHECK(maximum_amount <= approved_amount)',
            'The maximum amount can not be bigger than the approved amount!'),
        ('chk_percent_minimum', 'CHECK(percent_minimum >= 0)',
            'The percent minimum is invalid!'),
        ('chk_percent_minimum2', 'CHECK(percent_minimum <= 100)',
            'The percent minimum can not be bigger than 100!'),
        ('chk_approved_amount', 'CHECK(approved_amount >= 0)',
            'The approved amount is invalid!'),
        ('chk_current_balance', 'CHECK(current_balance >= 0)',
            'The current balance is invalid!'),
    ]

    _defaults = {
        'fund_type': 'reimbursement',
        'type_': 'cash',
        'fund_state': 'draft',
        'code': _my_generated_number,
        'company_id':
            lambda s, cr, uid,
                c: s.pool.get('res.company')._company_default_get(cr, uid,
                                                            'df.cash.fund',
                                                            context=c),
    }

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_cash_document = self.pool.get('df.cash.document')
        pool_cash_count = self.pool.get('df.cash.count')
        for id_ in ids:
            cash_document_ids = pool_cash_document.search(cr,
                                            uid, [('fund_type_id', '=', id_)],
                                            context=context)
            cash_count_ids = pool_cash_count.search(cr,
                                            uid, [('fund_type_id', '=', id_)],
                                            context=context)
            if len(cash_document_ids) != 0:
                raise osv.except_osv(_("Warning"),
                                 _("You can not delete this cash fund because "
                                 "it is associated with a cash document"))
            elif len(cash_count_ids) != 0:
                raise osv.except_osv(_("Warning"),
                                 _("You can not delete this cash fund because "
                                 "it is associated with a cash count"))
        return super(df_cash_fund, self).\
                                        unlink(cr, uid, ids, context=context)

    def Change_To_Constituted(self, cr, uid, ids, context=None):
        cash_fund = self.browse(cr, uid, ids[0], context=context)
        if cash_fund.journal_id.id == False:
            raise osv.except_osv(_("Warning"),
                                 _("To pass the state constitute must "
                                            "select a journal established."))
        self.write(cr, uid, ids, {'fund_state': 'constituted'},
                                                         context=context)
        return True

    def Change_To_Closed(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'fund_state': 'closed'}, context=context)
        return True

    def Change_To_Cancel(self, cr, uid, ids, context=None):
        for cash_fund in self.browse(cr, uid, ids, context=context):
            current_balance = cash_fund.current_balance
            if cash_fund.fund_type == 'reimbursement':
                if self.Check_Pend_Liquite(cr, uid, ids, context=context):
                    raise osv.except_osv(_("Error"),
                               _("You can not cancel this cash fund because "
                                 "it is associated with documents in state "
                                 "pending for liquidate"))
#            elif cash_fund.fund_type == 'deposit':
#                return
            wiz = self.pool.get('df.cash.fund.cancel').browse(cr, uid, ids[0],
                                                              context=context)
            wiz_view = wiz.open_data_deposit(ids[0], current_balance, False,
                                                            context=context)
            return wiz_view

#        self.write(cr, uid, ids, {'fund_state': 'cancelled',
#                                  'approved_amount': 0.00},
#                                                         context=context)
#        return True

    def Reduce_Fund(self, cr, uid, ids, context=None):
        for cash_fund in self.browse(cr, uid, ids, context=context):
            current_balance = cash_fund.current_balance
            wiz = self.pool.get('df.cash.fund.cancel').browse(cr, uid, ids[0],
                                                              context=context)
            wiz_view = wiz.open_data_deposit(ids[0], current_balance,
                                                    True, context=context)
            return wiz_view

    def Check_Pend_Liquite(self, cr, uid, ids, context=None):
        for cash_fund in self.browse(cr, uid, ids, context=context):
            cash_document_table = self.pool.get('df.cash.document')
            cash_document_ids = cash_document_table.search(cr, uid,
                                    [('fund_type_id', '=', cash_fund.id),
                                        ('state', '=', 'pend_liquidate'),
                                      ('type', 'in', ['advanced_petty_payment',
                                                  'advanced_traveler_payment'])
                                    ])
            if len(cash_document_ids) != 0:
                return True
            else:
                return False

df_cash_fund()


class df_account_journal(osv.osv):
    _name = "account.journal"
    _description = "Journal"
    _inherit = 'account.journal'

    _columns = {
        'cash_fund_ids':
                fields.one2many('df.cash.fund', 'journal_id',
                                            'Cash Fund', required=True),
    }

df_account_journal()
