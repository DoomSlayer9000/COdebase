# -*- coding: utf-8 -*-
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import register_document_type

register_document_type('cash', 'check_deposit', desc='Check Deposit',
                       sync_lines=True, same_cash_fund=True,
                       references=['check_income_receipt'],
                       references_state={
                           'check_income_receipt': ['pend_deposit']
                       },
                       reference_id='parent_cash_id')


class df_check_deposit(osv.osv):
    _name = 'df.cash.document'
    _description = 'Check Deposit'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.tipo = context.get('type')

        res = super(df_check_deposit, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'check_deposit':
            res.insert(1, ('pend_deposit', _('Pending to Deposit')))
            res.insert(2, ('deposited', _('Deposited')))
        return res

#    _defaults = {
#        'type': 'check deposit',
#    }

df_check_deposit()
