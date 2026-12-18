# -*- coding: utf-8 -*-

from osv import osv
from osv import fields
from tools.translate import _


class df_bank_automatic_bank_charges(osv.osv):
    """
    This is the basic model of Automatic bank charges.
    inherit = 'df.finance.document'
    description = "Automatic bank charges"
    
    This class allows you to define the Automatic bank charges.    
    """
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'
    _description = 'Automatic bank charges'

    GLobal_type = ''

    def _status_bar(self, cr, user, context=None):
        """The behavior of the status bar is redefined. """
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.GLobal_type = context.get('type')

        res = super(df_bank_automatic_bank_charges, self)._status_bar(cr, user,
                                                                       context)

        if self.GLobal_type == 'automated_charges':
            res.insert(1, ('confirmed', _('Confirmed')))
        return res

df_bank_automatic_bank_charges()
