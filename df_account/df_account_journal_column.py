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


class df_account_journal_column(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Journal Column.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Journal Column of OpenERP.

    Inherited model:
        - account.journal.column

    Constraints: none

    Model Fields:
        - name: { type: (char), help: (Column Name for the Journal) }

        - view_id: { type: (many2one), help: (Journal view for the view type of the Journal) }

        - sequence: { type: (integer), help: (Gives the sequence order to journal column.) }

        - field: { type: (selection), help: (Field Name) }

    Related Views: none
    """
    _name = "account.journal.column"
    _description = "Journal Column Solutions Desoft"
    _inherit = "account.journal.column"

    def _col_get(self, cr, user, context=None):
        '''
        This function _col_get: Function that get the columns of move line.
        
        @return: Returns a list of column.
           type: list.
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, user, user)
        context.update({'lang': user.context_lang})
        result = []
        cols = self.pool.get('account.move.line')._columns
        for col in cols:
            if col in ('period_id', 'journal_id'):
                continue
            result.append((col, _(cols[col].string)))
        result.sort()
        return result

    def _get_sequence(self, cr, uid, view_id, context=None):
        '''
        This function _get_sequence: Function that get sequence of the column.
        
        @param view_id: Journal view for the view type of the Journal)
        
        @return: Returns a numeric.
           type: integer 
        '''
        sec = 0

        journal_column_id = self.search(cr, uid, [('view_id', '=', view_id)],
                                     limit=1, order='sequence desc',
                                     context=context)
        if self.browse(cr, uid, journal_column_id, context=context):
            sec = self.browse(cr, uid, journal_column_id,
                              context=context)[0].sequence
        sec = sec + 1
        return sec

    _columns = {
        'name': fields.char('Column Name', size=64, translate=True,
                            required=True),
        'view_id': fields.many2one('account.journal.view', 'Journal View',
                                   select=True),
        'sequence':
            fields.integer(string='Sequence', readonly=True, store=True,
            help="Gives the sequence order to journal column."),
        'field': fields.selection(_col_get, 'Field Name', required=True,
                                  size=32),
    }

    def create(self, cr, uid, vals, context=None):
        '''
        This function create: Redeploying the function 'create' to save \
                              the journal column.

        @param vals: the current values for all fields to save,
        
        @return: Returns the function 'create' with the new values​​.
        '''
        res = {}
        res['value'] = {}
        bool_flag = self._get_sequence(cr, uid, vals['view_id'], context=None)
        if bool_flag:
            vals['sequence'] = bool_flag
        else:
            vals['sequence'] = 0
        return super(df_account_journal_column, self).create(cr, uid, vals,
                                                      context=context)

    def unlink(self, cr, uid, ids, context=None, check=True):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              node journal column'.

        @return: Returns to delete node.
        '''
        if context is None:
            context = {}
        toremove = []
        vals = {}
        vals['value'] = {}
        for move in self.browse(cr, uid, ids, context=context):
            cont = move.sequence - 1
            for move_sec in self.search(cr, uid, [('sequence', '>',
                     move.sequence)], order='sequence asc', context=context):
                if move_sec:
                    cont += 1
                    vals['sequence'] = cont
                    self.write(cr, uid, move_sec, vals, context=context)
            toremove.append(move.id)
        return super(df_account_journal_column, self).unlink(cr, uid,
                                                             toremove, context)

df_account_journal_column()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
