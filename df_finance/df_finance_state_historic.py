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
from osv import osv
from osv import fields
from osv import orm
from tools.translate import _
import tools
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_STATUS


class df_finance_state_historic(osv.osv):
    """
    This class allow store the state historic for finance document
    state_date: type date,
    state_key: type char,
    user_name: type char,
    observations: type text,
    state: type function,
    finance_document_id: type many2one,
    move_id: type many2one,
    """

    _name = 'df.finance.state.historic'
    _rec_name = 'state_key'

    def _get_state(self, cr, uid, ids, field_name, args, context=None):
        """
        This function _get_state: Function that return the name state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param field_name: not is used,
        @param args: not is used,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the name state.
        """
        result = {}
        for sts_hist in self.browse(cr, uid, ids, context=context):
            for i in range(len(DOCUMENT_STATUS)):
                if DOCUMENT_STATUS[i][0] == sts_hist.state_key:
                    state_name = _(DOCUMENT_STATUS[i][1])
                    result[sts_hist.id] = _(state_name)
                    break
        return result

    _columns = {
                'state_date':
                    fields.date('State Date'),
                'state_key':
                    fields.char('State Key', size=64),
                 'user_name':
                    fields.char('User name', size=64, required=False),
                'observations':
                    fields.text('Observations'),
                'state':
                    fields.function(_get_state, string='State Name',
                                    type='char', method=True, size=64),
                'finance_document_id':
                    fields.many2one('df.finance.document', 'Document',
                                    required=False, ondelete='cascade'),
                'move_id':
                    fields.many2one('account.move', 'Account Entry'),
    }

    _defaults = {
                 'state_date': fields.date.context_today,
    }

df_finance_state_historic()
