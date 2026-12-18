# -*-coding:utf-8-*-

import time
from osv import osv, fields
from tools.translate import _
from datetime import datetime


class df_payroll2cash_wizard(osv.osv_memory):
    _name = 'df.payroll2cash.wizard'

    _columns = {
        'payslip_id': fields.many2one('hr.payslip.run', 'PaySlip',
                                      required=True,
                                      readonly=True),
        'cash_fund_id':
                fields.many2one('df.cash.fund', 'Cash Fund', required=True,
                                help="Cash fund associated with the document",
                                domain="[('currency_id', '=', currency_id), \
                                ('fund_type', '=', 'payroll')]"),
        'currency_id': fields.many2one('res.currency', 'Currency',
                                      required=True,
                                      readonly=True),
        }

    def default_get(self, cr, uid, fields, context=None):
        """
        This function gets default values
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: List of fields for default value
        @param context: A standard dictionary for contextual values

        @return : default values of fields.
        """
#        payslip_obj = self.pool.get('hr.payslip.run')
        if context is None:
            context = {}
        data = context and context.get('active_ids', []) or []
        res = super(df_payroll2cash_wizard, self).default_get(
                  cr, uid, fields, context=context)
        if 'payslip_id' in fields:
            res['payslip_id'] = context.get('active_id', False)
            res['currency_id'] = self.pool.get('hr.payslip.run').browse(
                        cr, uid, res['payslip_id'],
                        context=context).payroll_id.currency_id.id

        return res

    def action_cancel(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}

    def action_apply(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        seq_obj = self.pool.get('ir.sequence')
        period_obj = self.pool.get('account.period')
        currency_obj = self.pool.get('res.currency')
        date = time.strftime('%Y-%m-%d')

        for this in self.browse(cr, uid, ids, context=context):
            payslip = this.payslip_id
            cash_fund = this.cash_fund_id

            if not cash_fund.journal_id:
                raise osv.except_osv(_('Error !'),
                            _('Please define a journal for the cash fund !'))

            if cash_fund.fund_type != 'payroll':
                raise osv.except_osv(_('Error !'),
                     ('Please the cash fund only can be of payroll mode !'))

            if not cash_fund.journal_id.default_credit_account_id:
                raise osv.except_osv(_('Error !'),
                         _('Please define a debit account for the journal !'))
            credit_acc_id = cash_fund.journal_id.default_credit_account_id.id

            if not cash_fund.company_id:
                raise osv.except_osv(_('Error !'),
                          _('Please define a company for the cash fund !'))

            approved_amount = round(cash_fund.approved_amount, 2) - \
                                                round(payslip.amount_paid, 2)
            if approved_amount >= 0:
                cash_fund.write({'approved_amount': approved_amount})
            else:
                raise osv.except_osv(_('Error !'),
                            _("The current balance of the cash fund is "
                            "getter than amount to paid."))

            debit_acc_id = self._get_debit_acc_id(cr, uid, this.id,
                                                           context=context)

            company_currency = cash_fund.journal_id.company_id.currency_id.id
            if cash_fund.journal_id.currency:
                current_currency = cash_fund.journal_id.currency.id
                if current_currency != cash_fund.currency_id.id:
                    raise osv.except_osv(_('Error !'),
                                _("Please the journal's currency and the cash \
                                fund's currency must be the same !"))
            else:
                current_currency = cash_fund.currency_id.id or company_currency

            if current_currency != this.currency_id.id:
                raise osv.except_osv(_('Error !'),
                            _("Please the cash fund's currency must be the \
                              same of the payroll's currency !"))

            if cash_fund.journal_id.sequence_id:
                name = seq_obj.next_by_id(cr, uid, cash_fund.journal_id.\
                                                        sequence_id.id)
            else:
                raise osv.except_osv(_('Error !'),
                            _('Please define a sequence on the journal !'))
            ref = name.replace('/', '')

            ctx = context.copy()
            ctx.update({
                'company_id': cash_fund.company_id.id,
                'date': date,
                })

            period_ids = period_obj.find(cr, uid, date, context=ctx)
            period_id = period_ids and period_ids[0] or False

            debit = credit = 0.0
            # get the total payed slip amount
            sliplines = []
            for slip in payslip.slip_ids:
                if slip.payed:
                    sliplines.append(slip)
            total = reduce(lambda amount, slip: amount + slip.amount_to_pay,
                           sliplines,
                           0.0)
#                    for slipline in slip.line_ids:
#                        sliplines.append(slipline)
#            total = reduce(lambda amount, slip: amount + slip.total,
#                           sliplines,
#                           0.0)
            debit = currency_obj.compute(cr, uid, current_currency,
                                          company_currency, total, context=ctx)

            if debit < 0: credit = -debit; debit = 0.0
            if credit < 0: debit = -credit; credit = 0.0
            sign = debit - credit < 0 and -1 or 1

            #debit movement line -- company account
            move_line1 = {
                'name': payslip.name or '/',
                'debit': debit,
                'credit': credit,
                'account_id': debit_acc_id,
#                    'move_id': move_id,
                'journal_id': cash_fund.journal_id.id,
                'period_id': period_id,
                'partner_id': cash_fund.company_id.partner_id.id,
                'currency_id': company_currency <> current_currency and  \
                                                   current_currency or False,
                'amount_currency': company_currency <> current_currency and \
                                                    sign * total or 0.0,
                'date': date,
#                    'date_maturity': voucher_brw.date_due
                }
            #credit movement line -- cash fund journal
            move_line2 = {
                'name': payslip.name or '/',
                'debit': credit,
                'credit': debit,
                'account_id': credit_acc_id,
#                    'move_id': move_id,
                'journal_id': cash_fund.journal_id.id,
                'period_id': period_id,
                'partner_id': cash_fund.company_id.partner_id.id,
                'currency_id': company_currency <> current_currency and \
                                                     current_currency or False,
                'amount_currency': company_currency <> current_currency and \
                                                        sign * total or 0.0,
                'date': date,
#                    'date_maturity': voucher_brw.date_due
                }
            # prepare movement lines
            move_lines = [
                (0, 0, move_line1),
                (0, 0, move_line2)
                ]

            # create the movement
            self.pool.get('account.move').create(
                cr, uid, {
                    'name': name,
                    'journal_id': cash_fund.journal_id.id,
                    'line_id': move_lines,
                    'narration': '',
                    'date': date,
                    'ref': ref,
                    'period_id': period_id,
                    'module': 'df_payroll_cash'
                    },
                context=ctx)

        #update the payslip run to payed
        self.pool.get('hr.payslip.run').write(
                                              cr,
                                              uid,
                                              context.get('active_ids', []),
                                              {'payed': True},
                                              context=context)

        ######################################################################
        ##                            Cash Deposit                          ##
        ######################################################################

        not_pied_slips = []
        for slip in payslip.slip_ids:
            if not slip.payed:
                not_pied_slips.append(slip)

        if not_pied_slips:
            company_bank_account = False
            for account in cash_fund.journal_id.company_id.bank_ids:
                if account.currency.id == this.currency_id.id:
                    company_bank_account = account.id
                    break

            if not company_bank_account:
                raise osv.except_osv(_("Error"),
                                _("There are not company's bank account "
                                  "to assign to the cash deposit."))

            type_id = self.pool.get('df.finance.document.category').search(cr,
                                uid, [
                                         ('nature', 'in', ['debit']),
                                         ('type', 'in', ['cash_deposit'])
                                     ],
                                    context=context)
            if not type_id:
                raise osv.except_osv(_("Error"),
                                _("There are not categories to assign to the "
                                      "cash deposit."))

            cash_document_id = self.pool.get('df.cash.document').create(cr,
                        uid, {
                            'company_bank_account_id': company_bank_account,
                            'type_id': type_id[0],
                            'emission_date': date,
                            'fund_type_id': cash_fund.id,
                            'state': 'draft',
                            'status_bar': 'draft',
                            },
                            context=context
                            )

            if cash_document_id:
                document_id = self.pool.get('df.cash.document').browse(cr, uid,
                                       cash_document_id,
                                           context=context).document_id.id
            for slip in not_pied_slips:
                if not slip.payed:
                    self.pool.get('df.finance.document.line').create(cr, uid,
                                {
                                'indicator_id': \
                                            payslip.payroll_id.indicator_id.id,
                                'amount': slip.amount_to_pay,
                                'document_id': document_id
                                },
                                context=context
                            )

        return {'type': 'ir.actions.act_window_close'}

    def _get_debit_acc_id(self, cr, uid, id_, context=None):
        debit_acc_id = False
        if id_:
            s = self.browse(cr, uid, id_, context=context)
            if not s.cash_fund_id.company_id.property_payroll_payable:
                raise osv.except_osv(_('Error !'),
                        _('Please define a payroll account for the company !'))
            debit_acc_id = \
                        s.cash_fund_id.company_id.property_payroll_payable.id
        return debit_acc_id

df_payroll2cash_wizard()
