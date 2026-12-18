# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import osv, fields
from tools.translate import _


class df_account_fiscal_year_preview(osv.osv_memory):
    """
    Class purpose:
        - Desoft solution to use for Preview Account Fiscalyear.

    Type of inheritances used: none

    Inherited model: none

    Model Fields:
        - detail_account: { type: (char), help: (Details Account) }

        - f_account_to_close: { type: (text), help: (Field Account to Close) }

        - f_close_account: { type: (text), help: (Field Close Account) }

        - close_account: { type: (many2one), help: (Select the close account.) }

        - account_to_close: { type: (many2one), help: (Select the account that you want to close.) }

        - df_fiscal_year: { type: (many2one), help: (Fiscal Year Close) }

        - df_account_adjust_value: { type: (float), help: (Amount to trespass ) }
        
        - currency_id: { type: (related), help: (Currency of the account that you want to close.) }

    Related Views: none

    """
    _name = 'df.account.fiscal.year.preview'
    _rec_name = 'df_fiscal_year'

    def _get_close_account(self, cr, uid, context=None):

        if context is None:
            context = {}
        return context.get('list_account', [])

    def _get_close_account_close(self, cr, uid, context=None):

        if context is None:
            context = {}
        return context.get('list_account_close', [])

    _columns = {
        'detail_account': fields.char(_('Detail'), size=64, required=True
                              ),
        'f_account_to_close':
                fields.text(_("Field Account to Close"), required=False,
                            invisible=True),
        'f_close_account':
                fields.text(_("Field Close Account"), required=False,
                            invisible=True),
        'close_account': fields.many2one(
            'account.account',
            'Destiny Account',
            required=True,
            ondelete="cascade",
            domain="[('type', 'not in', ('view', 'income', 'expense',"
              "'consolidate', 'result','receivable','payable','closed')),"
              "('id', '!=', account_to_close),"
              "('id', 'not in', f_account_to_close),]",
            help="Select the close account."),
        'account_to_close': fields.many2one(
            'account.account',
            'Origin Account',
            required=True,
            ondelete="cascade",
            domain="[('type', 'not in', ('view', 'income', 'expense',"
              "'consolidate', 'result','receivable','payable','closed')),"
              "('id', 'not in', f_close_account),"
              "('id', '!=', close_account),"
              "('id', '!=', account_to_close)]",
            help="Select the account that you want to close."),
        'df_fiscal_year':  fields.many2one('account.fiscalyear.close', \
                                 'Fiscal Year Close'),
        'df_account_adjust_value':  fields.float('Amount',
                                            required=True,
                                            help="Amount to trespass "),
        'currency_id': fields.many2one('res.currency', string='Currency',
                                       required=False, select=False, readonly=True),
    }

    _defaults = {
        'f_account_to_close': lambda self, cr, uid, c:
            self._get_close_account(cr, uid, context=c),
        'f_close_account': lambda self, cr, uid, c:
            self._get_close_account_close(cr, uid, context=c),
    }
    
    def onchange_account_to_close(self, cr, uid, ids, account_to_close,
                                  context=None):
        '''
        Function onchange_account_to_close: This function runs each time the account_to_close is changed prior. 
                                            The same save currency selected accounts.

        @pararm account_to_close: Account Preview Select

        @return: Returns a dict that contains the values of the currency.
                 type: dict
        '''
        res = {}
        if account_to_close:
            account = self.pool.get('account.account').browse(cr, uid,
                                                              account_to_close)
            if account.currency_id:
                res.update({'currency_id': account.currency_id.id})
            else:
                res.update({'currency_id': account.company_id.currency_id.id})
        return {'value': res}

df_account_fiscal_year_preview()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
