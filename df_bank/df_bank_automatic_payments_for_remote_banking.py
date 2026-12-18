# -*- coding: utf-8 -*-

from osv import osv
from osv import fields
from tools.translate import _


class df_bank_automatic_payments_for_remote_banking(osv.osv):
    """
    This is the basic model of Automatic payments for remote banking.
    inherit = 'df.finance.document'
    description = "Automatic payments for remote banking"
    
    This class allows you to define the Automatic payments for remote banking.    
    """
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'
    _description = 'Automatic payments for remote banking'

    GLobal_type = ''

    def _status_bar(self, cr, user, context=None):
        """The behavior of the status bar is redefined. """
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.GLobal_type = context.get('type')

        res = super(df_bank_automatic_payments_for_remote_banking,
                    self)._status_bar(cr, user, context)

        if self.GLobal_type == 'automated_payments':
            res.insert(1, ('confirmed', _('Confirmed')))
        return res

df_bank_automatic_payments_for_remote_banking()
