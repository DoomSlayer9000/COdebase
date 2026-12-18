# -*- coding: utf-8 -*-

from osv import osv
from osv import fields
from tools.translate import _


class df_bank_banking_commission(osv.osv):
    """
    This is the basic model of Banking commission.
    inherit = 'df.finance.document'
    description = "Banking commission"
    
    This class allows you to define the Banking commission.    
    """
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'
    _description = 'Banking commission'

    Global_nature = ''
    GLobal_type = ''

    def _status_bar(self, cr, user, context=None):
        """The behavior of the status bar is redefined. """
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.GLobal_type = context.get('type')

        res = super(df_bank_banking_commission, self)._status_bar(cr, user,
                                                                   context)

        if self.GLobal_type == 'banking_commission':
            res.insert(1, ('confirmed', _('Confirmed')))
        return res

df_bank_banking_commission()
