# -*- coding: utf-8 -*-

from osv import osv
from osv import fields
from tools.translate import _


class df_bank_adjustment(osv.osv):
    """
    This is the basic model of bank adjustment.
    inherit = 'df.finance.document'
    description = "Bank Adjustment"
    
    This class allows you to define the Bank Adjustment.    
    """
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'
    _description = 'Bank Adjustment'
    
    

    GLobal_type = ''

    def _status_bar(self, cr, user, context=None):
        """The behavior of the status bar is redefined. """
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.GLobal_type = context.get('type')

        res = super(df_bank_adjustment, self)._status_bar(cr, user, context)

        if self.GLobal_type == 'adjustment':
            res.insert(1, ('confirmed', _('Confirmed')))
        return res

df_bank_adjustment()
