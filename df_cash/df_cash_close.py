#-*- coding:utf-8 -*-
from osv import osv
from osv import fields
from osv import orm
from datetime import datetime
from tools.translate import _


class df_cash_close_detail(osv.osv):

    """
    This class allows you to define the lines of cash close.
    cash_close_id: type many2one,
    cash_fund_id: type many2one, help='The cash funds in the cash',
    cash_count_id: type many2one, help='The cash count for close the cash
    in the period'
    current_balance: type related,
    state: type function
    """

    _name = 'df.cash.close.detail'

    def _cash_close_dtl_state(self, cr, uid, ids, field_name, args=None,
                                                                context=None):
        if context is None:
            context = {}

        response = {}
        if isinstance(ids, (int, long)):
            ids = [ids]

        for cclose_dtl in self.browse(cr, uid, ids, context=context):
            response[cclose_dtl.id] = 'closed' if cclose_dtl.cash_count_id.id \
                            and cclose_dtl.cash_count_id.state == 'confirmed' \
                            and cclose_dtl.cash_count_id.close_count \
                            else 'opened'
        return response

    def _cash_count_state_change(self, cr, uid, ids, context=None):

        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        response = {}
        for cash_count in self.browse(cr, uid, ids, context=context):
            if cash_count.state in ['confirmed'] and cash_count.close_count:
                try:
                    period_id = self.pool.get('account.period').find(cr, uid,
                                cash_count.cash_count_date, context=context)[0]

                    cclose_id = self.pool.get('df.cash.close').search(cr, uid,
                                                [
                                                 ('period_id', '=', period_id)
                                                 ], context=context)

                except Exception:
                    cclose_id = False
                    pass

                if cclose_id:
                    cclose_dtl_model = self.pool.get('df.cash.close.detail')

                    cclose_dtl_id = cclose_dtl_model.search(cr, uid, [
                             ('cash_fund_id', '=', cash_count.fund_type_id.id),
                             ('cash_close_id', '=', cclose_id[0])
                             ], context=context)[0]

                    cclose_dtl_model.write(cr, uid, cclose_dtl_id, {
                                                'cash_count_id': cash_count.id
                                                }, context=context)

                    response[cclose_dtl_id] = True
        return response.keys()

    def _cclose_dtls_state_change(self, cr, uid, ids, context=None):

        if context is None:
            context = {}
        return ids

    _columns = {
                'cash_close_id':
                    fields.many2one('df.cash.close', 'Cash close',
                                    required=True,
                                    readonly=True,
                                    ondelete='cascade',
                                    help='The cash close.'),
                'cash_fund_id':
                    fields.many2one('df.cash.fund', 'Cash fund',
                                    required=True,
                                    readonly=True,
                                    ondelete='cascade',
                                    help='The cash funds in the cash.'),
                'cash_count_id':
                    fields.many2one('df.cash.count', 'Cash count',
                                    readonly=True,
                                    help='The cash count for close the cash '
                                                            'in the period.'),
                'current_balance':
                    fields.related('cash_fund_id', 'current_balance',
                                            type='float',
                                            readonly=True,
                                            string="Current balance"),

                'state': fields.function(_cash_close_dtl_state,
                                            method=True,
                                            string='State',
                                            type='selection',
                                            selection=[
                                                   ('opened', _('Opened')),
                                                   ('closed', _('Closed')),
                                            ],
                                            store={
                                               'df.cash.count':
                                                   (_cash_count_state_change,
                                                   ['state'], 10),
                                                'df.cash.close.detail':
                                                   (_cclose_dtls_state_change,
                                                   ['state'], 10),
                                                  },
                                            readonly=True),
                }
    _defaults = {
                 }

    def create(self, cr, uid, values, context=None):
        if context is None:
            context = {}

        return super(df_cash_close_detail, self).create(cr, uid, values,
                                                            context=context)

    def write(self, cr, uid, ids, values, context=None):
        if context is None:
            context = {}

        return super(df_cash_close_detail, self).write(cr, uid,
                                                        ids, values, context)


df_cash_close_detail()


class df_cash_close(osv.osv):

    _name = 'df.cash.close'
    _order = 'id desc'

    def _default_state(self, cr, uid, context=None):
        if context is None:
            context = {}

        return 'draft' if self.pool.get('df.cash.fund').search(cr, uid, [
                                    ('fund_state', 'in', ['constituted'])
                                    ], context=context) else 'valid'

    def _get_detail_lines(self, cr, uid, context=None):
        if context is None:
            context = {}

        period_model = self.pool.get('account.period')
        now_period_id = self._get_now_period_id(cr, uid, context=context)
        now_period = period_model.browse(cr, uid, now_period_id,
                                         context=context)
        cash_fund_model = self.pool.get('df.cash.fund')

        lines = []
        for fund in cash_fund_model.search(cr, uid, [
                                ('fund_state', 'in', ['constituted', 'closed'])
                                    ], context=context):

            cash_count_model = self.pool.get('df.cash.count')
            close_cash_count_id = cash_count_model.search(cr, uid, [
                                ('fund_type_id', '=', fund),
                                ('close_count', '=', True),
                                ('state', '=', 'confirmed'),
                                ('cash_count_date', '>=',
                                 now_period.date_start),
                                ('cash_count_date', '<=',
                                 now_period.date_stop),
                            ], context=context)

            cash_fund = cash_fund_model.browse(cr, uid, fund, context=context)
            lines.append((0, 0, {
                         'cash_fund_id': fund,
                         'state': close_cash_count_id and 'closed' or 'opened',
                         'cash_count_id': close_cash_count_id and \
                                                close_cash_count_id[0] or '',
                         'current_balance': cash_fund.current_balance,
                                 }))
        return lines

    def _get_now_period_id(self, cr, uid, context=None):
        if context is None:
            context = {}

        return self.pool.get('account.period').find(cr, uid,
                               datetime.strftime(datetime.today(), '%Y-%m-%d'),
                               context=context)[0]

    def _period_constraint(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        return not self.search(cr, uid, [
                           ('period_id', '=',
                            self._get_now_period_id(cr, uid, context=context)),
                           ('id', 'not in', ids)], context=context)

    def _cash_close_state(self, cr, uid, ids, field_name, args=None,
                                                                context=None):
        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        response = {}
        for cash_close in self.browse(cr, uid, ids, context=context):
            if not context.get('confirm_button', False):

                fund_model = self.pool.get('df.cash.fund')
                cclose_dtl_model = self.pool.get('df.cash.close.detail')
                fund_ids = fund_model.search(cr, uid, [
                                ('fund_state', 'in', ['constituted', 'closed'])
                                ], context=context)

                line_fund_ids = [l.cash_fund_id.id for l in \
                                            cash_close.cash_close_detail_ids]

                for fund_id in fund_ids:

                    if fund_id not in line_fund_ids:

                        fund = fund_model.browse(cr, uid, fund_id,
                                                 context=context)

                        period_model = self.pool.get('account.period')
                        now_period_id = self._get_now_period_id(cr, uid,
                                                            context=context)
                        now_period = period_model.browse(cr, uid,
                                                         now_period_id,
                                                         context=context)

                        close_count = self.pool.get('df.cash.count').search(cr,
                                    uid, [
                                            ('fund_type_id', '=', fund_id),
                                            ('close_count', '=', True),
                                            ('state', '=', 'confirmed'),
                                            ('cash_count_date', '>=',
                                             now_period.date_start),
                                            ('cash_count_date', '<=',
                                             now_period.date_stop),
                                        ], context=context)

                        cclose_dtl_model.create(cr, uid, {
                                'cash_close_id': cash_close.id,
                                'cash_fund_id': fund_id,
                                'state': close_count and 'closed' or 'opened',
                                'cash_count_id': close_count and \
                                                    close_count[0] or None,
                                'current_balance': fund.current_balance,
                                }, context=context)

                open_dtls = cclose_dtl_model.search(cr, uid, [
                                        ('cash_close_id', '=', cash_close.id),
                                        ('state', 'not in', ['closed'])
                                        ], context=context)

                response[cash_close.id] = 'valid' if not open_dtls else 'draft'
            else:
                response[cash_close.id] = 'confirmed'
        return response

    def _cash_count_state_change(self, cr, uid, ids, context=None):

        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        response = {}
        for cash_count in self.browse(cr, uid, ids, context=context):
            if cash_count.state in ['confirmed'] and cash_count.close_count:
                try:
                    period_id = self.pool.get('account.period').find(cr, uid,
                                    cash_count.cash_count_date,
                                    context=context)[0]

                    cclose_id = self.pool.get('df.cash.close').search(cr, uid,
                                        [('period_id', '=', period_id)],
                                        context=context)

                except Exception:
                    cclose_id = False
                    pass

                if cclose_id:
                    response[cclose_id[0]] = True
        return response.keys()

    def _cclose_state_change(self, cr, uid, ids, context=None):

        if context is None:
            context = {}
        return ids

#    def _ccline_fund_change(self, cr, uid, ids, context=None):#

#        if context is None:
#            context = {}
#        response = {}

#        for cc_line in self.browse(cr,uid,ids,context=context):
#            response[cc_line.cash_close_id.id] = True
#            if not cc_line.cash_fund_id:
#                self.unlink(cr, uid, cc_line.id, context=context)
#        return response.keys()

    def _cfund_state_change(self, cr, uid, ids, context=None):

        if isinstance(ids, (int, long)):
            ids = [ids]

        response = {}
        for cash_fund in self.browse(cr, uid, ids, context=context):
            try:
                period_id = self.pool.get('account.period').find(cr, uid,
                               datetime.strftime(datetime.today(), '%Y-%m-%d'),
                                   context=context)[0]

                cclose_id = self.pool.get('df.cash.close').search(cr, uid, [
                             ('period_id', '=', period_id)
                             ], context=context)

            except Exception:
                cclose_id = False
                pass

            if cclose_id:
                if self.pool.get('df.cash.close').browse(cr, uid, cclose_id[0],
                                 context=context).state not in ['confirmed']:
                    response[cclose_id[0]] = True

                elif cash_fund.fund_state in ['constituted', 'closed']:

                    raise osv.except_osv(_("Error"),
                        _("You can not cancel or constitute a cash fund if "
                          "the cash box is already closed for the period."))

        return response.keys()

    def check_period_close(self, cr, uid, context=None):
        if context is None:
            context = {}

        response = {}

        for period_id in context['active_ids']:

            cash_close_id = self.search(cr, uid, [
                    ('period_id', '=', period_id)], context=context)
            cash_fund_pool = self.pool.get('df.cash.fund')
            cash_fund_ids = cash_fund_pool.search(cr, uid,
                      [('fund_state', '=', 'constituted')], context=context)

            if not cash_close_id and cash_fund_ids:
                if self.pool.get('account.period').browse(cr, uid, period_id,
                                                    context=context).initial:
                    response[period_id] = [True, '']
                else:
                    response[period_id] = [False,
                               _("There is no cash close for this period")]
            else:
                if cash_close_id:
                    period_close = self.browse(cr, uid, cash_close_id[0],
                                                            context=context)
                    if period_close.state not in ['confirmed']:
                        message = _("You have to do a cash close count for "
                                    "every cash funds in confirmed state:\n")
                        for line in period_close.cash_close_detail_ids:
                            if line.state not in ['closed']:
                                message = message + "-" + \
                                        line.cash_fund_id.description + "\n"
                        response[period_id] = [False, message]
                    else:
                        response[period_id] = [True, '']
        return response

    def accounts_match(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        cash_fund_model = self.pool.get('df.cash.fund')
        cash_fund_ids = cash_fund_model.search(cr, uid, [
                                            ('fund_state', '=', 'constituted')
                                                        ], context=context)

        partent_accounts = {}
        for fund in cash_fund_model.browse(cr, uid, cash_fund_ids,
                                                        context=context):
            account_jurnal = fund.journal_id
            debit_account = account_jurnal.default_debit_account_id
            credit_account = account_jurnal.default_credit_account_id
            account_model = self.pool.get('account.account')

            separator = debit_account.format_id.separator
            root_code = debit_account.code.split(separator)[0]
            root_account_id = account_model.search(cr, uid,
                                                   [('code', '=', root_code)],
                                                   context=context)[0]
            if not partent_accounts.has_key(root_account_id):
                partent_accounts[root_account_id] = {}
            partent_accounts[root_account_id][debit_account.id] =\
                                                     debit_account.balance

            if debit_account.id != credit_account.id:
                separator = credit_account.format_id.separator
                root_code = credit_account.code.split(separator)[0]
                root_account_id = account_model.search(cr, uid,
                                   [('code', '=', root_code)],
                                   context=context)[0]
                if not partent_accounts.has_key(root_account_id):
                    partent_accounts[root_account_id] = {}
                partent_accounts[root_account_id][credit_account.id] = \
                                                        credit_account.balance

        for root in partent_accounts:
            root_balance = 0
            for child in partent_accounts[root]:
                root_balance = root_balance + partent_accounts[root][child]
            if account_model.browse(cr, uid, root,
                                    context=context).balance != root_balance:
                return False
        return True

    def change_to_confirm(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        context.update({'confirm_button': True})
        for id_ in ids:
            if self.accounts_match(cr, uid, id_, context=context):
                self.write(cr, uid, id_, {'state': 'confirmed'},
                           context=context)
            else:
                raise osv.except_osv(_("Error"),
                    _("Accounts' amount do not match with the parent amount."
                    ))

    def line_constraint(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for close in self.browse(cr, uid, ids, context=context):
            if not close.cash_close_detail_ids:
                return False
        return True

    def _get_last_period_open(self, cr, uid, context=None):
        if context is None:
            context = {}

        account_period_ids = []
        cash_close_ids = self.search(cr, uid, [], context=context)
        for cash_close in self.browse(cr, uid, cash_close_ids,
                                      context=context):
            account_period_ids.append(cash_close.id)
        return self.pool.get('account.period').search(cr, uid, [
                ('state', '=', 'draft'), ('id', 'not in', account_period_ids)],
                        order='date_start, special desc', context=context)[0]

    _columns = {
                'period_id':
                    fields.many2one('account.period', 'Period',
                                    required=True,
                                    readonly=True,
                                    help='The period of the cash close.'),
                'comments':
                    fields.text('Comments', help="Comments about the close."),
                'cash_close_detail_ids':
                    fields.one2many('df.cash.close.detail',
                                                    'cash_close_id',
                                                    'Funds'),
                'state': fields.function(_cash_close_state,
                                method=True,
                                string='State',
                                type='selection',
                                selection=[
                                    ('draft', 'Draft'),
                                    ('valid', 'Valid'),
                                    ('confirmed', 'Confirmed')
                                ],
                                store={
                                   'df.cash.count':
                                       (_cash_count_state_change,
                                       ['state'], 20),
                                    'df.cash.close':
                                       (_cclose_state_change,
                                       ['state', ], 10),
                                    'df.cash.fund':
                                       (_cfund_state_change,
                                       [], 10),
#                                    'df.cash.close':
#                                      (_ccline_fund_change,
#                                       ['cash_fund_id'], 10),
                                      },
                                readonly=True),
                }
    _defaults = {
                 'period_id': _get_last_period_open,
                 'state': _default_state,
                 'cash_close_detail_ids': _get_detail_lines,
                 }

    _constraints = [
                (line_constraint,
                 _("The cash close should have detail lines."),
                 ['cash_close_detail_ids']),
                ]

    def create(self, cr, uid, values, context=None):
        if context is None:
            context = {}
        cash_close_id = self.search(cr, uid, [
                    ('period_id', '=', values['period_id'])], context=context)
        if cash_close_id:
            raise osv.except_osv(_("Error"),
                            _("Already exist a cash close for this period."))
        return super(df_cash_close, self).create(cr, uid, values,
                                                            context=context)

    def write(self, cr, uid, ids, values, context=None):
        if context is None:
            context = {}
        return super(df_cash_close, self).write(cr, uid, ids, values, context)

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        for cash_close in self.browse(cr, uid, ids, context=context):
            if cash_close.state == 'confirmed':
                raise osv.except_osv(_("Error"),
                                    _("You can not delete a confirmed close."))

        return super(df_cash_close, self).unlink(cr, uid, ids, context=context)


df_cash_close()


class df_account_period_close_cash(osv.osv):

    _name = 'account.period.close'
    _inherit = 'account.period.close'

    def check_close_module(self, cr, uid, subsystems={}, context=None):
        """
        Check if the the given modules are correct.
        @param modules:
        Tuples dictionary that contains the subsystem name as key and a tuple
        as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':['subsystem_state','subsystem_problems_message'],...}
        @return:
        If at least one subsystem fails the period will not be balanced out and
        the return will be a tuples dictionary that contains the subsystem name
        as key and a tuple as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':['subsystem_state','subsystem_problems_message'],...}
        """

        cash_close_model = self.pool.get('df.cash.close')

        subsystems[_('Small Cash')] = cash_close_model.check_period_close(cr,
                                                        uid, context=context)

        return super(df_account_period_close_cash, self).\
            check_close_module(cr, uid, subsystems, context=context)

df_account_period_close_cash()
