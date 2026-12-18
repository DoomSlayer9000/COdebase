# -*- coding: utf-8 -*-
from osv import fields, osv
import time
from datetime import date, datetime
from tools.translate import _


class df_cash_count(osv.osv):

    _name = "df.cash.count"
    _rec_name = 'number_string'

    def _function_generated_number(self, cr, uid, ids, name, arg,
                           context=None):
        if context is None:
            context = {}

        number = 1
        #Fetch the fiscal year table.
        account_fiscalyear_table = self.pool.get('account.fiscalyear')
        #Fetch the id of the fiscal year to which belong the date argument.
        this_cash_count_fiscalyear_id = account_fiscalyear_table.find(cr,
                                    uid, dt=arg,
                                    context=context)
        #Fetch the fiscal year.
        this_fiscalyear = account_fiscalyear_table.browse(cr, uid,
                                this_cash_count_fiscalyear_id, context=context)
        #Fetch the inserted cash counts' ids ordered by date.
        last_cash_count_ids = self.search(cr, uid, [('state', '=',
                                                     'confirmed')],
                                    context=context, order="cash_count_date")
        #If there are a cash count at least.
        if last_cash_count_ids:
            #Fetch the last inserted cash count with the last id of
            #last_cash_count_ids.
            last_cash_count = self.browse(cr, uid, last_cash_count_ids[-1],
                                           context=context)
            #If the date of the last cash count is bigger or equal than
            #the date passed by the "arg" argument raise an exception.
            if  datetime.strptime(last_cash_count.cash_count_date,
                        '%Y-%m-%d %H:%M:%S') >= datetime.strptime(arg,
                                                     '%Y-%m-%d %H:%M:%S'):

                raise osv.except_osv(_('Error'), _('You cannot insert a '\
                        'new cash count before the last cash count inserted'))
            elif datetime.strptime((this_fiscalyear.date_start + ' 00:00:00'),
                                                '%Y-%m-%d %H:%M:%S') <= \
                datetime.strptime(last_cash_count.cash_count_date,
                                                '%Y-%m-%d %H:%M:%S'):
                    number = last_cash_count.number + 1

        return number

    def _function_generated_number_string(self, cr, uid, ids, name, arg,
                           context=None):
        result = {}
        account_fiscalyear_table = self.pool.get('account.fiscalyear')

        for cash_count in self.pool.get('df.cash.count').browse(cr, uid,
                                ids, context=context):
            number_string = ''
            if cash_count.number:
                fiscalyear_id = account_fiscalyear_table.find(cr, uid,
                                dt=cash_count.cash_count_date, context=context)
                fiscalyear = account_fiscalyear_table.browse(cr, uid,
                                fiscalyear_id, context=context)
                number_string = '%s/%04d' % (fiscalyear.name,
                                             cash_count.number)
            result[cash_count.id] = number_string
        return result

    def _get_other_values(self, cr, uid, context=None):
        if context is None:
            context = {}
        ov_obj = self.pool.get('df.other.value')
        other_value_ids = ov_obj.search(cr, uid, [], context=context)
        other_value_list = []
        for ov in other_value_ids:
            other_value_list.append((0, 0, {'other_value_id': ov}))
        return other_value_list

    def _get_approved_amount(self, cr, uid, ids, name, arg, context=None):
        if context is None:
            context = {}
        approved_amount = 0.0
        cash_count_obj = self.browse(cr, uid, ids[0], context=context)
        cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                        cash_count_obj.fund_type_id.id,
                                        context=context)
        if cash_count_obj.fund_type_id.fund_type == 'deposit':
            approved_amount = cash_fund.current_balance
        else:
            approved_amount = cash_fund.approved_amount
        return approved_amount

    def _function_total_amount_other_value(self, cr, uid, ids,
                                            name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        result = 0
        other_value_details_ids = self.pool.get('df.other.value.details').\
                    search(cr, uid, [('cash_count_other_value_id', '=', ids)])
        for line in self.pool.get('df.other.value.details').browse(cr, uid,
                                other_value_details_ids, context=context):
            result = result + line.amount_ov
        res[ids[0]] = result
        return res

    def _function_total_amount_cash_box(self, cr, uid, ids,
                                        name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        result = 0
        cash_count_details_ids = self.pool.get('df.cash.count.details').\
                        search(cr, uid, [('cash_count_id', '=', ids)])
        for line in self.pool.get('df.cash.count.details').browse(cr, uid,
                                    cash_count_details_ids, context=context):
            result += line.amount * line.denomination
        res[ids[0]] = result
        return res

    def _function_total_amount_bills(self, cr, uid,
                                     ids, name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        result = 0
        cash_count_details_ids = self.pool.get('df.cash.count.details').\
                            search(cr, uid, [('cash_count_id', '=', ids)])
        for line in self.pool.get('df.cash.count.details').browse(cr, uid,
                                cash_count_details_ids, context=context):
            if line.cash_type == 'bills':
                        result += line.amount * line.denomination
        res[ids[0]] = result
        return res

    def _function_total_amount_coins(self, cr, uid, ids, name,
                                     arg, context=None):
        if context is None:
            context = {}
        res = {}
        result = 0
        cash_count_details_ids = self.pool.get('df.cash.count.details').\
                            search(cr, uid, [('cash_count_id', '=', ids)])
        for line in self.pool.get('df.cash.count.details').browse(cr, uid,
                                    cash_count_details_ids, context=context):
            if line.cash_type == 'coins':
                result += line.amount * line.denomination
        res[ids[0]] = result
        return res

    def _function_total_amount_document_value(self, cr, uid, ids, name, arg,
                                              context=None):
        if context is None:
            context = {}
        res = {}
        result = 0
        my_fund_type_id = 0
        my_document_value_ids = []

        if ids:
            my_fund_type_id = self.pool.get('df.cash.count').browse(cr, uid,
                                                    ids[0], context=context)
            cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                            my_fund_type_id.fund_type_id.id, context=context)
        if cash_fund:
            if cash_fund.fund_type != "reimbursement":
                my_document_value = self.pool.get('df.cash.document').\
                    search(cr, uid, [('type', '=', 'check'),
                                     ('state', '=', 'pend_deposit'),
                                     ('fund_type_id', '=',
                                         my_fund_type_id.fund_type_id.id)],
                           context=context)
                for document in self.pool.get('df.cash.document').\
                        browse(cr, uid, my_document_value, context=context):
                    if document.state == 'pend_deposit':
                        result = result + document.amount
            if cash_fund.fund_type != "deposit":
                my_document_value_ids = self.pool.get('df.cash.document').\
                    search(cr, uid, ['&', ('fund_type_id', '=',
                                my_fund_type_id.fund_type_id.id), '|',
                                 '&', ('type', '=', 'advanced_petty_payment'),
                                 ('state', '=', 'pend_liquidate'), '|', '&',
                                 ('type', '=', 'advanced_traveler_payment'),
                                 '|', ('state', '=', 'liquidated'),
                                 ('state', '=', 'pend_liquidate'), '&',
                                 ('type', '=', 'petty_payment_voucher'),
                                 ('state', '=', 'pend_reimbursement')],
                       context=context)

                if my_document_value_ids:
                    for document in self.pool.get('df.cash.document').\
                                    browse(cr, uid, my_document_value_ids,
                                           context=context):

                        if document.type in ['advanced_traveler_payment'] and\
                            document.state in ['liquidated']:
                                doc_amount_used = 0.0
                                for line in document.line_ids:
                                    doc_amount_used = doc_amount_used + \
                                                            line.amount_used
                                amount = doc_amount_used
                        else:
                            amount = document.amount
                        result = result + amount

        res[ids[0]] = result
        return res

    def _function_total_fund_count(self, cr, uid, ids,
                                   name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        total_amount_cash_box = self._function_total_amount_cash_box(cr,
                                        uid, ids, name, arg, context)
        total_amount_document = self._function_total_amount_document_value(cr,
                                                uid, ids,  name, arg, context)
        res[ids[0]] = total_amount_cash_box[ids[0]] + \
                                total_amount_document[ids[0]]
        return res

    def _function_get_difference(self, cr, uid, ids, name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        total_fund_count = self._function_total_fund_count(cr, uid, ids,
                                                name, arg, context)
        res[ids[0]] = total_fund_count[ids[0]] - self._get_approved_amount(cr,
                                                uid, ids, name, arg, context)
        return res

    def _function_get_state_count(self, cr, uid, ids, name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        difference = self._function_get_difference(cr, uid, ids,
                                                   name, arg, context)
        if difference[ids[0]] == 0:
            res[ids[0]] = _('Square')
        elif difference[ids[0]] > 0:
            res[ids[0]] = _('Surplus')
        else:
            res[ids[0]] = _('Missing')
        return res

    def _is_period_open(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        for cash_count in self.browse(cr, uid, ids, context=context):
            period_model = self.pool.get('account.period')
            period_id = period_model.find(cr, uid,
                            cash_count.cash_count_date, context=context)[0]
            period = period_model.browse(cr, uid, period_id, context=context)
            if period.state != 'draft':
                return False
        return True

    def _function_total_box_value(self, cr, uid, ids, name, arg, context=None):
        if context is None:
            context = {}
        res = {}
        total_fund_count = self._function_total_fund_count(cr, uid, ids, name,
                                                           arg, context)
        total_amount_other_value = self._function_total_amount_other_value(cr,
                                                uid, ids, name, arg, context)
        res[ids[0]] = total_fund_count[ids[0]] + \
                                    total_amount_other_value[ids[0]]
        return res

    _columns = {
        'cash_count_date': fields.datetime('Date',
                required=True,
                select=True,
                help='Date when the cash count was realized.'),

        'number':
            fields.integer('Number', readonly=True,
            help='Sequential number to identify the cash count in a period.'),

        'close_count':
            fields.boolean('Close count', required=True,
                help="Select it if the cash count is a cash count to close "
                                                                "a period."),

        'approved_amount':
            fields.float('Approved amount ',
                help='Approved amount for the fund.', readonly=True),

        'cash_count_type':
            fields.selection([
                              ('S', 'Surprise'),
                              ('SI', 'Systematic'),
                              ('I', 'Internal')
                              ],
                'Cash count type', required=True,
                help='Type of the realized cash count.'),

        'cashier':
            fields.many2one('hr.employee', 'Cashier', required=True,
                help='Person who guard the cash.'),

        'auditor':
            fields.char('Auditor', size=64, required=True, select=True,
                help='Person who realized the cash count.'),

        'fund_type_id':
            fields.many2one('df.cash.fund', 'Cash fund', required=True,
                help='Cash fund that was counted.'),

        'cash_count_details_ids':
            fields.one2many('df.cash.count.details', 'cash_count_id',
                'Cash count',
                help='Details of the cash count.'),

        'coins_dtls_ids':
            fields.one2many('df.cash.count.details', 'cash_count_id',
                string="Coins's denominations",
                domain=[('cash_type', '=', 'coins')],
                context={'cash_type': 'coins'}, required=True,
                help="Quantity of coins per type and the cash amount that it "
                                                                "represent."),

        'documents_value_dtls_ids':
            fields.one2many('df.documents.value.details',
                'cash_count_document_value_id',
                string="Cash count document value",
#                required=True,
                help="Counted documents and the cash amount that its "
                                                                "represent."),

        'others_value_dtls_ids':
            fields.one2many('df.other.value.details',
                'cash_count_other_value_id',
                string="Cash count other value",
#                required=True,
                help="Other values counted and the cash amount that its "
                                                                "represent"),

        'bills_dtls_ids':
            fields.one2many('df.cash.count.details', 'cash_count_id',
                string="Bills's denominations",
                domain=[('cash_type', '=', 'bills')],
                context={'cash_type': 'bills'},
#                required=True,
                help="Quantity of bills per type and the cash amount that it "
                                                                "represent"),

        'total_other_value':
            fields.function(_function_total_amount_other_value,
                type='float', store=True,
                string="Total amount other value",
                help="Total amount as calculated based on its details lines"),

        'total_document_value':
            fields.function(_function_total_amount_document_value,
                type='float', store=True,
                string="Total amount document value",
                help="Total amount as calculated based on its details lines"),

        'total_amount_bills':
            fields.function(_function_total_amount_bills,
                type='float', store=True,
                string="Total amount bills",
                help="Total amount as calculated based on its details lines"),

        'total_amount_coins':
            fields.function(_function_total_amount_coins,
                type='float', store=True,
                string="Total amount coins",
                help="Total amount as calculated based on its details lines"),

        'total_cash_box':
            fields.function(_function_total_amount_cash_box,
                type='float', store=True,
                string="Total amount cash box",
                help="Total amount as calculated based on bills amount and "
                                                            "coins amount"),

        'difference':
            fields.function(_function_get_difference,
                type='float', store=True,
                string="Difference",
                help="Differences between the approved amount for the fund "
                                "and total fund counted amount in the box"),

        'total_fund_count':
            fields.function(_function_total_fund_count,
                type='float', store=True,
                string="Total fund counted",
                help="Total amount counted in the box based on total amount "
                        "cash box and total amount document value"),

        'total_box_values':
            fields.function(_function_total_box_value,
                type='float', store=True,
                string="Total box values",
                help="Total box value based on the total counted fund and "
                                            "the total counted other values"),

        'state_count': fields.function(_function_get_state_count,
                type='char', store=True,
                string="Count state", select=True,
                help="State of the box based on the differences between "
                "the approved amount for the fund and the total fund counted "
                "amount in the box"),

        'number_string': fields.function(_function_generated_number_string,
                type='char', store=True, string='Number',
                help="Sequential number to identify the cash count in "
                                                                "a period"),

        'state': fields.selection([
                        ('draft', 'Draft'),
                        ('confirmed', 'Confirmed')], string='State',
                help=''),

        'current_balance': fields.float('Current Balance',
                help='Current Balance for the fund.', readonly=True),

    }
    _defaults = {
         'state': 'draft',
         'others_value_dtls_ids': _get_other_values,
         'cash_count_date': lambda self, cr, uid,
                             context={}: context.get('cash_count_date',
                                        time.strftime("%Y-%m-%d %H:%M:%S")),
                  }
    _order = 'cash_count_date'

    _constraints = [
                (_is_period_open,
                 _("The period relative of the cash count date is not open."),
                 ['cash_count_date']),
                ]

    def onchange_fund_type(self, cr, uid, ids, fund_type_id, context=None):
        if context is None:
            context = {}

        bill_dtl_ids = []
        coin_dtl_ids = []
        documents_value_dtl_ids = []
        approved_amount = 0.0
        current_balance = 0.0
        currency_id = False
        total_document_value = 0
        cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                                fund_type_id, context=context)
        if cash_fund:
            #With the cash fund fetch the cash, the amount and the
            #denominations of bills a coins.
            currency_id = cash_fund.currency_id.id

            context.update({'currency_id': currency_id})

            approved_amount = cash_fund.approved_amount
            current_balance = cash_fund.current_balance
            #Fetch the bills' denomination from the configuration for
            #the cash with that fund.
            denomination_ids = self.pool.get('df.cash').search(cr, uid,
                                        [('currency_id', '=', currency_id),
                                         ('cash_type', '=', 'bills')],
                                        context=context)
            if denomination_ids:
                #Append each found denomination to the denomination details per
                #bills.
                for denomination in self.pool.get('df.cash').browse(cr,
                                    uid, denomination_ids, context=context):
                    bill_dtl_ids.append({
                                   'currency_id': denomination.currency_id.id,
                                   'cash_type': 'bills',
                                   'denomination': denomination.denomination
                                        })
            #Fetch the coins' denomination from the configuration for
            #the cash with that fund.
            denomination_ids = self.pool.get('df.cash').search(cr, uid,
                                    [('currency_id', '=', currency_id),
                                     ('cash_type', '=', 'coins')],
                                    context=context)
            if denomination_ids:
                #Append each found denomination to the denomination details per
                #coins.
                for denomination in self.pool.get('df.cash').browse(cr, uid,
                                                            denomination_ids,
                                                            context=context):
                    coin_dtl_ids.append({
                                    'currency_id': currency_id,
                                    'cash_type': 'coins',
                                    'denomination': denomination.denomination
                                   })
#begin ------------------Selecting documents cash fund------------------begin
            if cash_fund.fund_type != "reimbursement":
                my_document_value_ids = self.pool.get('df.cash.document').\
                     search(cr, uid, [('type', '=', 'check'),
                                      ('state', '=', 'pend_deposit'),
                                      ('fund_type_id', '=', fund_type_id)],
                            context=context)

                for document in self.pool.get('df.cash.document').\
                                browse(cr, uid, my_document_value_ids,
                                       context=context):
                    if document.state == 'pend_deposit':
                        total_document_value = total_document_value + \
                                                            document.amount
                        documents_value_dtl_ids.append({
                                     'amount_dv': document.amount,
                                     'document_value_id': document.id
                                   })

            if cash_fund.fund_type != "deposit":
                my_document_value_ids = self.pool.get('df.cash.document').\
                    search(cr, uid, ['&', ('fund_type_id', '=', fund_type_id),
                         '|', '&', ('type', '=', 'advanced_petty_payment'),
                         ('state', '=', 'pend_liquidate'), '|', '&',
                         ('type', '=', 'advanced_traveler_payment'), '|',
                         ('state', '=', 'liquidated'),
                         ('state', '=', 'pend_liquidate'), '&',
                         ('type', '=', 'petty_payment_voucher'),
                         ('state', '=', 'pend_reimbursement')],
                           context=context)

                for document in self.pool.get('df.cash.document').\
                                browse(cr, uid, my_document_value_ids,
                                       context=context):

                        if document.type in ['advanced_traveler_payment'] and\
                            document.state in ['liquidated']:
                                doc_amount_used = 0.0
                                for line in document.line_ids:
                                    doc_amount_used = doc_amount_used + \
                                                            line.amount_used
                                document_amount = doc_amount_used
                        else:
                            document_amount = document.amount

                        total_document_value = total_document_value +\
                                                             document_amount
                        documents_value_dtl_ids.append({
                                     'amount_dv': document_amount,
                                     'document_value_id': document.id
                                   })
        return {
                'value': {
                          'approved_amount': approved_amount,
                          'current_balance': current_balance,
                          'coins_dtls_ids': coin_dtl_ids,
                          'bills_dtls_ids': bill_dtl_ids,
                          'documents_value_dtls_ids': documents_value_dtl_ids,
                          'total_document_value': total_document_value
                          },
                'context': context
        }

    def create(self, cr, uid, values, context=None):
        if context is None:
            context = {}

        list_draft = self.search(cr, uid, [('state', '=', 'draft')],
                                                            context=context)
        if list_draft:
                raise osv.except_osv(_('Error'), _('You cannot insert a '
                'new cash count because the is a cash count in draft state'))

        period_model = self.pool.get('account.period')
        period_id = period_model.find(cr, uid, values['cash_count_date'])[0]
        period = period_model.browse(cr, uid, period_id, context=context)
        response = self.search(cr, uid, [
                    ('cash_count_date', '>=', period.date_start),
                    ('cash_count_date', '<=', period.date_stop),
                    ('fund_type_id', '=', values['fund_type_id']),
                    ('close_count', '=', True)
                    ], context=context)
        if response:
            raise osv.except_osv(_('Error'), _('This fund is already '
                                        'closed for the current period.'))

        cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                   values['fund_type_id'], context=context)
        add_dic = {
                   'approved_amount': cash_fund.approved_amount,
                   'current_balance': cash_fund.current_balance,
        }
        values.update(add_dic)
        return super(df_cash_count, self).create(cr, uid, values, context)

    def write(self, cr, uid, ids, values, context=None):
        if context is None:
            context = {}

        if isinstance(ids, (int, long)):
            ids = [ids]

        for cash_count in self.browse(cr, uid, ids, context=context):
            ccount_date = values.has_key('cash_count_date') \
                                            and values['cash_count_date'] \
                                            or cash_count.cash_count_date

            fund_id = values.has_key('fund_type_id') \
                                            and values['fund_type_id'] \
                                            or cash_count.fund_type_id.id

            period_model = self.pool.get('account.period')
            period_id = period_model.find(cr, uid, ccount_date,
                                                        context=context)[0]

            period = period_model.browse(cr, uid, period_id, context=context)

            response = self.search(cr, uid, [
                        ('cash_count_date', '>=', period.date_start),
                        ('cash_count_date', '<=', period.date_stop),
                        ('fund_type_id', '=', fund_id),
                        ('id', '!=', cash_count.id),
                        ('close_count', '=', True)
                        ], context=context)
            if response:
                raise osv.except_osv(_('Error'), _('This fund is already '
                                            'closed for the current period.'))

        if values.get('fund_type_id', False):
            cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                                        values['fund_type_id'],
                                                        context=context)
            add_dic = {'approved_amount': cash_fund.approved_amount,
                       'current_balance': cash_fund.current_balance}
            values.update(add_dic)
        return super(df_cash_count, self).write(cr, uid, ids, values, context)

    def to_account(self, cr, uid, cash_count, is_open, context=None):
        if context is None:
            context = {}

        doc_model = self.pool.get('df.cash.document')
        move_model = self.pool.get('account.move')
        move_line_model = self.pool.get('account.move.line')
        currency_model = self.pool.get('res.currency')

        doc_list = doc_model.search(cr, uid, [
                    '&', ('fund_type_id', '=', cash_count.fund_type_id.id),
            '|', '|', '&', ('type', 'in', ['advanced_traveler_payment']),
                    '|', ('state', 'in', ['pend_liquidate']),
                        ('state', 'in', ['liquidated']),
                    '&', ('type', 'in', ['petty_payment_voucher']),
                        ('state', 'in', ['pend_reimbursement']),
                    '&', ('type', 'in', ['advanced_petty_payment']),
                        ('state', 'in', ['pend_liquidate'])
            ], context=context)
        #The structure for the key in the account dictionary  is:
        #(concept_account_id,line_analitic_account_id,line_indicator_id)
        account_list = {}
        for doc in doc_model.browse(cr, uid, doc_list, context=context):
            for doc_line in doc.line_ids:
                amount = 0.0
                if doc.currency_id.id != \
                    doc_line.concept_id.property_account_id.currency_id.id:

                    ctx = context.copy()

                    rate_date = cash_count.cash_count_date

                    if is_open:
                        last_cash_count_ids = self.search(cr, uid,
                                [('state', '=', 'confirmed'),
                                 ('close_count', '=', True)],
                                context=context, order="cash_count_date")
                        if last_cash_count_ids:
                            rate_date = last_cash_count = self.browse(cr, uid,
                                        last_cash_count_ids[-1],
                                        context=context).cash_count_date

                    ctx.update({'date': rate_date})

                    line_amount = doc_line.amount_used if doc.type \
                                    in ['advanced_traveler_payment'] \
                                        and doc.state in ['liquidated'] \
                                            else doc_line.amount

                    amount = currency_model.compute(cr, uid,
                         doc.currency_id.id,
                         doc_line.concept_id.property_account_id.\
                            currency_id.id, line_amount, context=ctx)
                else:
                    amount = doc_line.amount_used if doc.type \
                                    in ['advanced_traveler_payment'] \
                                        and doc.state in ['liquidated'] \
                                            else doc_line.amount

                concept_account_id = doc_line.concept_id.property_account_id.id

                line_analitic_account_id = doc_line.analytic_id.id if \
                                doc_line.analytic_id else None

                line_indicator_id = doc_line.indicator_id.id

                if account_list.has_key((concept_account_id,
                                         line_analitic_account_id,
                                         line_indicator_id)):
                    account_list[(concept_account_id,
                                  line_analitic_account_id,
                                  line_indicator_id)] = account_list[
                                                (concept_account_id,
                                                 line_analitic_account_id,
                                                 line_indicator_id)] + amount
                else:
                    account_list[(concept_account_id,
                                  line_analitic_account_id,
                                  line_indicator_id)] = amount

        if is_open:

            to_account = \
                cash_count.fund_type_id.journal_id.default_debit_account_id.id

            for account in account_list:

                concept_account = self.pool.get('account.account').\
                                browse(cr, uid, account[0], context=context)

                line_analitic_account = \
                            self.pool.get('account.analytic.account').\
                                browse(cr, uid, account[1], context=context)

                line_indicator = self.pool.get('df.indicator').\
                                browse(cr, uid, account[2], context=context)

                move_data = {
                         'ref': cash_count.fund_type_id.description + "-" +\
                                    concept_account.code,
                         'journal_id': cash_count.journal_id.id,
                         'narration': _("Opening the fund ") + '"' \
                            + cash_count.fund_type_id.description + '"'\
                            + _(" for the account ") + '"' + account[0] + '".',
                         'date': cash_count.cash_count_date,
                         'ref': cash_count.fund_type_id.description,
                         'module': 'finance',
                         'period_id': self.pool.get('account.period').\
                                find(cr, uid, cash_count.cash_count_date,
                                context=context)
                         }
                move_id = move_model.create(cr, uid, move_data,
                                            context=context)

                line_analitic_account_name = line_analitic_account.name if \
                                                line_analitic_account else ""
                move_line_from = {
                        'name': concept_account.code + "-" +\
                                line_indicator.name + "-" +\
                                line_analitic_account_name,
                        'credit': account_list[account],
                        'debit': 0.0,
                        'account_id': account[0],
                        'move_id': move_id,
                        'period_id': self.pool.get(
                                                   'account.period'
                                    ).find(
                                           cr, uid, cash_count.cash_count_date,
                                           context=context
                                    ),
                        'partner_id': False,
#                       'currency_id': ,
#                       'amount_currency': ,
                        'date': cash_count.cash_count_date,
                        'date_maturity': False,
                        'analytic_account_id': account[1],
                        'indicator_id': account[2],
                        }
                move_line_model.create(cr, uid, move_line_from, context)

                move_line_to = {
                        'name': cash_count.fund_type_id.description,
                        'debit': account_list[account],
                        'credit': 0.0,
                        'account_id': to_account,
                        'move_id': move_id,
                        'period_id': self.pool.get('account.period').find(cr,
                                            uid, cash_count.cash_count_date,
                                            context=context),
                        'partner_id': False,
#                            'currency_id': ,
#                            'amount_currency': ,
                        'date': cash_count.cash_count_date,
                        'date_maturity': False,
                        'analytic_account_id': account[1],
                        'indicator_id': account[2],
                        }
                move_line_model.create(cr, uid, move_line_to, context)

        else:
            from_account = \
                cash_count.fund_type_id.journal_id.default_credit_account_id.id

            for account in account_list:

                concept_account = self.pool.get('account.account').\
                                    browse(cr, uid, account[0],
                                           context=context)

                line_analitic_account = \
                    self.pool.get('account.analytic.account').browse(cr,
                                             uid, account[1], context=context)

                line_indicator = self.pool.get('df.indicator').\
                                browse(cr, uid, account[2], context=context)

                move_data = {
                         'ref': cash_count.fund_type_id.description + "-" +\
                                    concept_account.code,
                         'journal_id': cash_count.fund_type_id.journal_id.id,
                         'narration': _("Closing the fund ") + '"' \
                            + cash_count.fund_type_id.description + '"'\
                            + _(" for the account ") + '"' + \
                                            concept_account.code + '".',
                         'date': cash_count.cash_count_date,
                         'ref': cash_count.fund_type_id.description,
                         'module': 'finance',
                         'period_id': self.pool.get('account.period').\
                                find(cr, uid, cash_count.cash_count_date,
                                context=context)[0]
                         }
                move_id = move_model.create(cr, uid, move_data,
                                            context=context)

                move_line_from = {
                        'name': cash_count.fund_type_id.description,
                        'credit': account_list[account],
                        'debit': 0.0,
                        'account_id': from_account,
                        'move_id': move_id,
                        'period_id': self.pool.get('account.period').find(cr,
                                            uid, cash_count.cash_count_date,
                                            context=context)[0],
                        'partner_id': False,
#                            'currency_id': ,
#                            'amount_currency': ,
                        'date': cash_count.cash_count_date,
                        'date_maturity': False,
                        'analytic_account_id': account[1],
                        'indicator_id': account[2],
                        }
                move_line_model.create(cr, uid, move_line_from, context)

                line_analitic_account_name = line_analitic_account.name if \
                                                line_analitic_account else ""
                move_line_to = {
                        'name': concept_account.code + "-" +\
                                line_indicator.name + "-" +\
                                line_analitic_account_name,
                        'debit': account_list[account],
                        'credit': 0.0,
                        'account_id': account[0],
                        'move_id': move_id,
                        'period_id': self.pool.get('account.period').find(cr,
                                            uid, cash_count.cash_count_date,
                                            context=context)[0],
                        'partner_id': False,
#                       'currency_id': ,
#                       'amount_currency': ,
                        'date': cash_count.cash_count_date,
                        'date_maturity': False,
                        'analytic_account_id': account[1],
                        'indicator_id': account[2],
                        }
                move_line_model.create(cr, uid, move_line_to, context)

        return True

    def Change_To_Confirmed(self, cr, uid, ids, context=None):
        if isinstance(ids, (int, long)):
            ids = [ids]
        doc = self.browse(cr, uid, ids[0], context=context)
        date = doc.cash_count_date
        if self.search(cr, uid, [
                                  ('fund_type_id', '=', doc.fund_type_id.id),
                                  ('cash_count_date', '>', date),
                                  ('id', '!=', doc.id),
                                  ], context=context):
            raise osv.except_osv(_('Error'), _('This fund was already '
                                    'counted in a date after this date'))
        number = self._function_generated_number(cr,
                                                 uid,
                                                 ids[0],
                                                 name=None,
                                                 arg=date,
                                                 context=context)

##############################################################################
#        To account the cash close and the cash opening                      #
##############################################################################
        this_ccount_fund = doc.fund_type_id
        fund_model = self.pool.get('df.cash.fund')
        finance_doc_model = self.pool.get('df.finance.document')

        if  finance_doc_model._check_period(cr, uid, [], date,
                                                    context=context):
            if this_ccount_fund.fund_state not in ['closed'] and \
                                                            doc.close_count:
#                if this_ccount_fund.fund_type in ['reimbursement','mixed']:
#
#                    self.to_account(cr,uid,doc,False,context=context)

                fund_model.Change_To_Closed(cr, uid, [this_ccount_fund.id],
                                                            context=context)

            elif this_ccount_fund.fund_state in ['closed'] \
                                                    and not doc.close_count:
#                if this_ccount_fund.fund_type in ['reimbursement','mixed']:
#
#                    self.to_account(cr,uid,doc,True,context=context)

                fund_model.Change_To_Constituted(cr, uid,
                                        [this_ccount_fund.id], context=context)

#           elif this_ccount_fund.fund_state in ['closed'] and doc.close_count:
#                if this_ccount_fund.fund_type in ['reimbursement','mixed']:
#
#                    self.to_account(cr,uid,doc,True,context=context)
#                    self.to_account(cr,uid,doc,False,context=context)
        else:
            raise osv.except_osv(_("Error"),
                                    _("This period is close"))
##############################################################################
        self.write(cr, uid, ids[0], {'state': 'confirmed',
                                  'status_bar': 'confirmed',
                                  'number': number}, context=context)
#        if(doc.state_count == 'Missing'):
#            if self.pool.get('df.finance.document'). \
#                        _check_period(cr, uid, [], date, context=context):
#                    self.df_create_account_move(cr, uid, ids[0], date, True,
#                                                    False, context=context)
#                    self.df_create_account_move(cr, uid, ids[0], date, False,
#                                                    False, context=context)
#            else:
#                raise osv.except_osv(_("Error"),
#                                    _("This period is close"))
#            return True
#        elif(doc.state_count == 'Surplus'):
#            if self.pool.get('df.finance.document'). \
#                        _check_period(cr, uid, [], date, context=context):
#                    self.df_create_account_move(cr, uid, ids[0], date, False,
#                                                    True, context=context)
#            else:
#                raise osv.except_osv(_("Error"),
#                                    _("This period is close"))
#            return True
        return True

    def Calculate(self, cr, uid, ids, context=None):
        res = {}
        res['total_amount_bills'] = self._function_total_amount_bills(cr,
                                            uid, ids, '', '',
                                            context=None)[ids[0]]
        return

    def df_create_account_move(self, cr, uid, ids, date, extract_missing,
                                                        excess, context=None):
        move_lines_data = self._account_select(cr, uid, ids,
                                                    extract_missing, excess,
                                                        context=context)
        self.cash_count_create_account_move(cr, uid, ids,
                                 date, move_lines_data, context=context)

    def _account_select(self, cr, uid, cash_count_id, extract_missing,
                                                    excess, context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, cash_count_id, context=context)

        cash_account = ''
        bank_account = ''
        bank_account_creditor = False
        cash_account_creditor = True

        if extract_missing:
            cash_account = obj.fund_type_id.journal_id.\
                                            default_debit_account_id.id
            cash_account_creditor = False
            bank_account = obj.fund_type_id.journal_id.company_id.\
                                                property_missing_account.id
            bank_account_creditor = False
        else:
            cash_account = obj.fund_type_id.journal_id.\
                                            default_credit_account_id.id
            bank_account = obj.cashier.property_other_accounts_receivable_id.id
        if excess:
            cash_account = obj.fund_type_id.journal_id.\
                                            default_credit_account_id.id
            bank_account = 2
            bank_account = obj.fund_type_id.journal_id.company_id.\
                                                property_excess_account.id

        data = {'cash_account': cash_account,
              'cash_account_creditor': cash_account_creditor,
              'bank_account_creditor': bank_account_creditor,
              'bank_account': bank_account}

        move_data_lines = []
        if 'bank_account' in data and data['bank_account']:
            move_line = {}
            move_line['name'] = obj.number_string or '/'
            if data['bank_account_creditor']:
                move_line['credit'] = obj.difference
                move_line['debit'] = 0.00
            else:
                move_line['debit'] = obj.difference
                move_line['credit'] = 0.00
            move_line['account_id'] = data['bank_account']
            move_line['partner_id'] = False
            move_line['date_maturity'] = False
            move_data_lines.append(move_line)

        if 'cash_account' in data and data['cash_account']:
            move_line = {}
            move_line['name'] = obj.number_string or '/'
            if data['cash_account_creditor']:
                move_line['credit'] = obj.difference
                move_line['debit'] = 0.00
            else:
                move_line['debit'] = obj.difference
                move_line['credit'] = 0.00
            move_line['account_id'] = data['cash_account']
            move_line['partner_id'] = False
            move_line['date_maturity'] = False
            move_data_lines.append(move_line)
        return move_data_lines

    def cash_count_create_account_move(self, cr, uid, ids, move_date,
                                                    move_lines_data,
                                                          context=None):
        if context is None:
            context = {}
        rate_date = False
        if isinstance(ids, (int, long)):
            ids = [ids]
        for cash_count in self.browse(cr, uid, ids, context=context):
            move_data = self._get_account_move(cr, uid,
                                            cash_count, move_date, context)

            current_currency = cash_count.fund_type_id.currency_id.id
            company_currency = cash_count.fund_type_id.journal_id.\
                                                company_id.currency_id.id

            #Si las monedas son diferentes es cuando tiene sentido aplicar
            #tasa de cambio
            if current_currency != company_currency:
                #Obtengo la fecha de la tasa de cambio a aplicar
                rate_date = move_date

            #aquí se contabiliza
            move_id = self._create_account_move(cr, uid, move_date, move_data,
                                        move_lines_data, current_currency,
                                            company_currency, rate_date,
                                                        context=context)
        return move_id

    def _get_account_move(self, cr, uid, cash_count, move_date,
                                           context=None):
        seq_obj = self.pool.get('ir.sequence')

        #Si el arqueo tiene definido el numero
        if cash_count.number_string:
            #TODO: Revisar si además del numero se ponen otros datos que
            #identifiquen el arqueo
            name = cash_count.number_string
        #Sino le pido la secuencia al diario asociado al Fondo
        elif cash_count.fund_type_id.journal_id.sequence_id:
            name = seq_obj.next_by_id(cr, uid, cash_count.fund_type_id.\
                                                journal_id.sequence_id.id)
        else:
            raise osv.except_osv(_('Error !'),
                            _('Please define a sequence on the journal!'))

        ref = name.replace('/', '')

        #datos del asiento
        move_data = {
                     'name': name,
                     'journal_id': cash_count.fund_type_id.journal_id.id,
                     'narration': '',
                     'date': move_date,
                     'ref': ref,
                     'period_id': self.pool.get('account.period').find(cr, uid,
                                                move_date, context=context)[0]
                     }

        return move_data

    def _create_account_move(self, cr, uid, move_date, move_data,
                            move_lines_data, current_currency,
                            company_currency, partner_account_currency,
                            rate_date, context=None):
        if context is None:
            context = {}

        move_pool = self.pool.get('account.move')
        move_line_pool = self.pool.get('account.move.line')

        # Crea el asiento contable
        move_id = move_pool.create(cr, uid, move_data, context=context)

        for i in range(len(move_lines_data)):
            move_line = self.pool.get('df.finance.document').\
                            _get_move_line(cr, uid, current_currency,
                                        company_currency,
                                        partner_account_currency, rate_date,
                                            move_lines_data[i], move_id,
                                   move_data['journal_id'], move_date, context)
            move_line_pool.create(cr, uid, move_line, context)

        # Lo postea
        move_pool.button_validate(cr, uid, [move_id], context)
        return move_id

    def fields_get(self, cr, uid, fields=None, context=None):

        res = super(df_cash_count, self).fields_get(cr, uid,
                                                 fields, context)

        article = {
                'confirmed': [('readonly', True)]
                  }
        states = {
                            'cash_count_date': article,
                            'number': article,
                            'close_count': article,
                            'approved_amount': article,
                            'cash_count_type': article,
                            'cashier': article,
                            'auditor': article,
                            'fund_type_id': article,
                            'cash_count_details_ids': article,
                            'coins_dtls_ids': article,
                            'documents_value_dtls_ids': article,
                            'others_value_dtls_ids': article,
                            'bills_dtls_ids': article,
                            'state_count': article,
                            'total_document_value': article,
                            'total_amount_bills': article,
                            'number_string': article
                   }
        for field in res:
            if field in states.keys():
                for key, value in states[field].items():
                    res[field].setdefault('states', {})
                    res[field]['states'][key] = value
        return res

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        for e in self.browse(cr, uid, ids, context=None):
            if e.state != 'draft':
                if len(ids) > 1:
                    message = "Some of cash counts you are trying delete "\
                                "are not in draft state"
                else:
                    message = "The cash count you are trying delete are "\
                                "not in draft state"

                raise osv.except_osv(_("Error"), _(message))

        return super(df_cash_count, self).unlink(cr, uid, ids, context)
df_cash_count()


class df_cash_count_details(osv.osv):
    _name = "df.cash.count.details"
    _inherit = 'df.cash'

    def _function_total_amount(self, cr, uid, ids,
                               field_name, arg, context=None):
        """
        return the total amount of the document from it's detail values
        """
        if context is None:
            context = {}

        res = {}

        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = round(line.denomination * line.amount or 0.00, 2)

        return res

    def store_function(self, cr, uid, ids, context={}):
        return ids

    _columns = {
        'denomination': fields.float('Denomination', readonly=True,
                help=""),

        'amount': fields.integer('Quantity',
                help=""),

        'subtotal':
            fields.function(_function_total_amount, type='float',
                readonly=False,
                store={
                        'df.cash.count.details': (store_function,
                                     ['amount', 'denomination'], 10),
                },
                string="Total amount",
                help="Total amount as calculated based on hi's details lines"),
#            fields.float('Total amount', readonly=True,
#             help="Total amount as calculated based on hi's details lines"),
        'cash_count_id': fields.many2one('df.cash.count', 'Cash count')
    }

    def onchange_subtotal(self, cr, uid, ids, denomination,
                          amount, context=None):
        if context is None:
            context = {}

        if denomination and amount:
            return {'value': {'subtotal': round(denomination * amount, 2)}}
        else:
            return {'value': {'subtotal': 0.00}}

    def _get_default_currency(self, cr, uid, context=None):
        if context is None:
            context = {}
        currency_id = context.get('currency_id', False)

        return currency_id

#    def create(self, cr, uid, values, context=None):
#        if context is None:
#            context = {}
#
#        values.update({'subtotal': round(values['denomination'] * \
#                                         values['amount'], 2)})
#        return super(df_cash_count_details, self).create(cr, uid,
#                                        values, context)
#
#    def read(self, cr, user, ids, fields=None, context=None,
#                    load='_classic_read'):
#        if context is None:
#            context = {}
#        super_res = super(df_cash_count_details, self).read(cr, user,
#                                    ids, fields, context, load)
#        if super_res:
#            for dtl in super_res:
#               dtl['subtotal'] = round(dtl['denomination'] * dtl['amount'], 2)
#        return super_res
#
#    def write(self, cr, uid, ids, values, context=None):
#        if context is None:
#            context = {}
#
#        values.update({'subtotal': round(values['denomination'] * \
#                                         values['amount'], 2)})
#        return super(df_cash_count_details, self).write(cr, uid, ids,
#                                        values, context)
#    def unlink(self, cr, uid, ids, context=None):
#        if context is None:
#            context = {}
#        raise osv.except_osv(_('Error'), _('You cannot delete a '
#                        'currency detail'))
    _defaults = {'currency_id': _get_default_currency}

    _sql_constraints = [('den_currency_cash ', '', '')]

df_cash_count_details()


class df_other_value_details(osv.osv):
    _name = "df.other.value.details"
    _rec_name = "amount_ov"

    _columns = {
        'cash_count_other_value_id': fields.many2one('df.cash.count',
                                                            'Description',
                                    help=''),
        'amount_ov': fields.float('Amount', help=''),

        'other_value_id': fields.many2one('df.other.value',
                    'Description', select=True, required=True,
                    help=''),
    }

df_other_value_details()


class df_documents_value_details(osv.osv):
    _name = "df.documents.value.details"
    _rec_name = "amount_ov"

    _columns = {
        'cash_count_document_value_id': fields.many2one('df.cash.count',
                                'Description',
                                help=''),
        'amount_dv': fields.float('Amount',
                                help=''),

        'document_value_id': fields.many2one('df.cash.document',
                                         'Document Description', select=True,
                                help=''),
    }

df_documents_value_details()


class df_hr_employee(osv.osv):
    _inherit = "hr.employee"

    _columns = {
        'property_other_accounts_receivable_id':
            fields.property('hr.employee', type='many2one',
                relation='account.account', string='Account',
                method=True, view_load=True),
    }

df_hr_employee()
