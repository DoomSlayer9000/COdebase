# -*- coding: utf-8 -*-
from osv import fields, osv
from openerp.addons.df_finance.df_finance_document import register_document_type
from tools.translate import _
from lxml import etree
from osv import orm

register_document_type('cash', 'reimbursement', desc='Reimbursement',
                       sync_lines=True, same_cash_fund=True,
                       references=[
                           'petty_payment_voucher',
                           'advanced_traveler_payment'
                       ],
                       references_state={
                           'petty_payment_voucher': ['pend_reimbursement'],
                           'advanced_traveler_payment': ['liquidated'],
                       },
                       reference_id='parent_cash_id')


class df_reimbursement(osv.osv):

    _name = 'df.cash.document'
    _description = 'Reimbursement'
    _inherit = 'df.cash.document'

    _defaults = {
        'fund_type_id': lambda *a: 0,
    }

    _columns = {
        'moves_ids':
                fields.one2many('account.move', 'cash_id',
                                            "Move's document"),
    }

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.tipo = context.get('type')

        res = super(df_reimbursement, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'reimbursement':
            res.insert(1, ('pend_confirm', _('Pending to Confirm')))
            res.insert(2, ('reimbursement', _('Reimbursement')))
        return res

df_reimbursement()


class df_account_move(osv.osv):

    _name = 'account.move'
    _description = 'Account Move'
    _inherit = 'account.move'

    _columns = {
        'cash_id':
                fields.many2one('df.cash.document', 'Cash'),
    }

df_account_move()
