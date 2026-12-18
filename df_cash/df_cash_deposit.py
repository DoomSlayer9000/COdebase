#-*- coding:utf-8 -*-
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import register_document_type

register_document_type('cash',
                       'cash_deposit',
                       desc='Cash Deposit',
                       sync_lines=True,
                       same_cash_fund=True,
                       references=['cash_income_receipt'],
                       references_state={
                                         'cash_income_receipt': [
                                                                 'pend_deposit'
                                                                 ]
                                           },
                       reference_id='parent_cash_id')


class df_cash_deposit(osv.osv):

    _name = 'df.cash.document'
    _description = 'Cash Document Deposit'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.tipo = context.get('type')

        res = super(df_cash_deposit, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'cash_deposit':
            res.insert(1, ('pend_deposit', _('Pending to Deposit')))
            res.insert(2, ('deposited', _('Deposited')))
        return res

#    _defaults = {
#        'type': 'deposit',
#    }

df_cash_deposit()
