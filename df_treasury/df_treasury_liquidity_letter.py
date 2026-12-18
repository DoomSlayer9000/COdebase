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
from osv import fields, osv
from tools.translate import _


class df_treasury_liquidity_letter(osv.osv):
    _name = 'df.finance.document'
    _description = 'Liquidity letter'

    _inherit = 'df.finance.document'
    # Define the states for liquidity letter that will be visible
    # in the status bar
    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        res = super(df_treasury_liquidity_letter, self)._status_bar(cr, user,
                                                                    context)
        if context.get('type', False) == 'liquidity_letter':
            returned_state = res.pop(len(res) - 1)
            # If the nature of the liquidity letter is credit
            if context.get('nature', False) == 'credit':
                res.insert(1, ('confirmed', _('Confirmed')))
                res.append(('cancelled', _('Cancelled')))
            # If the nature of the liquidity letter is debit
            if context.get('nature', False) == 'debit':
                res.insert(1, ('pend_signature', _('Pending of Signature')))
                res.insert(2, ('transit', _('Transit')))
                res.append(('annulled', _('Annulled')))
                res.append(('cancelled', _('Cancelled')))
                res.append(('expired', _('Expired')))
            res.append(returned_state)

        return res

    _columns = {
                'status_bar': fields.selection(_status_bar, 'Status Bar'),
    }

df_treasury_liquidity_letter()
