#-*- coding:utf-8 -*-
from osv import fields, osv
#import df_finance
from openerp.addons.df_finance.df_finance_document import register_document_type
from tools.translate import _


register_document_type('cash', 'check_income_receipt',
                       sync_lines=True, same_currency=True,
                       desc='Check Income Receipt',
                       references=['check'],
                       references_state={
                           'check': ['reviewed']
                       },
                       reference_id='parent_id')


class df_check_income_receipt(osv.osv):
    _name = 'df.cash.document'
    _description = 'Check Income Receipt'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        else:
            if context.get('type') and self.tipo == '':
                self.tipo = context.get('type')

        res = super(df_check_income_receipt, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'check_income_receipt':
            res.insert(1, ('pend_deposit', _('Pending to Deposit')))
            res.insert(2, ('deposited', _('Deposited')))
        return res

df_check_income_receipt()
