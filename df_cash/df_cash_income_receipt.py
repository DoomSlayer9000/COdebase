# -*- coding: utf-8 -*-

from osv import fields, osv
#import df_finance
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import register_document_type

register_document_type('cash', 'cash_income_receipt',
                       desc='Cash Income Receipt')


class df_cash_income_receipt(osv.osv):

    _name = 'df.cash.document'
    _description = 'Cash Income Receipt'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        else:
            if context.get('type') and self.tipo == '':
                self.tipo = context.get('type')

        res = super(df_cash_income_receipt, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'cash_income_receipt':
            res.insert(1, ('pend_deposit', _('Pending to Deposit')))
            res.insert(2, ('deposited', _('Deposited')))
        return res

    def _check_deposit_date(self, cr, uid, ids, context=None):
        for income_receipt in self.read(cr, uid, ids,
                                        ['emission_date', 'deposit_date'],
                                        context=context):
            if income_receipt['emission_date'] and \
                income_receipt['deposit_date'] and \
                income_receipt['emission_date'] > \
                income_receipt['deposit_date']:
                return False
        return True

    _constraints = [
                (_check_deposit_date,
                 'The deposit date can not be less than the emission date!',
                 ['emission_date', 'deposit_date'])]


#   _defaults = {
#        'type': 'cash_income receipt',
#    }

df_cash_income_receipt()
