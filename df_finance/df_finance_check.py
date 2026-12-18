# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
from tools.translate import _


class df_finance_check(osv.osv):
    """
    This class define the status bar of finance document(Check).
    It´s a inherit whit the df.finance.document class.
    status_bar: type selection, 
                   ('draft', _('Draft')),
                   ('reviewed', _('Reviewed')),
                   ('pend_signature', _('Pending of Signature')),
                   ('pend_depos', _('Pending to Deposit')),
                   ('transit', _('Transit')),
                   ('returned', _('Returned')),
                   ('processed', _('Processed')),
                   ('annulled', _('Annulled')),
                   ('expired', _('Expired')),
                   ('cancelled', _('Cancelled')),
                   ('confirmed', _('Confirmed')),
                   ('pending', _('Pending')),
                   ('deposited', _('Deposited')),
                   ('bank_statement', _('From Bank')),
                   ('bank_statement_r', _('From Bank')),
                   ('pend_reimbursement', _('Pending to Reimbursement')),
                   ('pend_confirm', _('Pending to Confirm')),
                   ('pend_deposit', _('Pending to Deposit')),
                   ('pend_liquidate', _('Pending to Liquidate')),
                   ('reimbursement', _('Reimbursement')),
                   ('liquidated', _('Liquidated')),
    """
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'

    def _status_bar(self, cr, user, context=None):
        """
        This function _status_bar: Function that define
        the status bar of finance document(Check)..
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the status bar of
        finance document(Check).
        """
        if context is None:
            context = {}
        res = super(df_finance_check, self)._status_bar(cr, user, context)
        flag = False
        if 'account' in context and 'date_ec' in context:
            flag = True
        if context.get('type', False) == 'check':
            returned_state = res.pop(len(res) - 1)
            """Documents COLLECTION. """
            if context.get('nature', False) == 'credit':
                if not flag:
                    res.insert(1, ('pend_depos', _('Pending to Deposit')))
                    res.insert(2, ('deposited', _('Deposited')))
                else:
                    res.insert(1, ('deposited', _('Deposited')))
                pool_module = self.pool.get('ir.module.module')
                module = 'df_cash'
                module_ids = pool_module.search(cr, user,
                                                [('name', '=', module),
                                               ('state', 'in', ['installed'])])
                """If the module cash is installed. """
                if module_ids and not flag:
                    """Revised state is added."""
                    res.insert(1, ('reviewed', _('Reviewed')))
                if not flag:
                    res.append(('cancelled', _('Cancelled')))
                    res.append(('expired', _('Expired')))
            """Documents PAYMENT. """
            if context.get('nature', False) == 'debit':
                res.insert(1, ('pend_signature', _('Pending of Signature')))
                res.insert(2, ('transit', _('Transit')))
                res.append(('annulled', _('Annulled')))
                res.append(('cancelled', _('Cancelled')))
                res.append(('expired', _('Expired')))
            res.append(returned_state)
        return res

    _columns = {
                'status_bar':
                    fields.selection(_status_bar, 'Status Bar'),
    }
