#-*- coding:utf-8 -*-
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import register_document_type

register_document_type('cash', 'advanced_petty_payment',
                       desc='Advanced petty payment')


class df_advanced_petty_payment(osv.osv):

    """ This class is redefine for use the function status bar.
        Is inherit of the df.cash.document class
     """

    _name = 'df.cash.document'
    _description = 'Advanced Petty Payment'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        """
         This function _status_bar: Add states according to document type.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param context: context arguments, like lang, time zone
         @return: Returns a dictionary that contains the status bar of
         cash document(Advanced Petty Payment)
        """
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.tipo = context.get('type')

        res = super(df_advanced_petty_payment, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'advanced_petty_payment':
            res.insert(1, ('pend_liquidate', _('Pending to liquidate')))
            res.insert(2, ('liquidated', _('Liquidate')))
            res.insert(3, ('returned', _('Returned')))
        return res


df_advanced_petty_payment()
