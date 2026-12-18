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
import time
from tools.translate import _

class df_account_partner_reconcile_process(osv.osv):

    """
    Class purpose:
        - Desoft solution to update the next partner reconcile process to show the progress of the reconciliation
         process by company. Showing the actual company and the next one and in case the actual company cant not be
         reconcilied the wizard shows the list of account moves that are not in done state

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of reconciliation next partner wizard.

    Inherited model:
        - account.partner.reconcile.process

    Model Fields:

        - move_line_ids: { type: (one2many), help: (Used to show all the account moves that are in draft state) }

        - to_reconcile: { type: (float), help: (This is the remaining partners for who you should check if there is
            something to reconcile or not. This figure already count the current partner as reconciled) }

        - today_reconciled: { type: (float), help: (This figure depicts the total number of partners that have gone
            throught the reconciliation process today. The current partner is counted as already processed) }

        - progress: { type: (float), help: (Shows you the progress made today on the reconciliation process. Given by
            Partners Reconciled Today / (Remaining Partners + Partners Reconciled Today)) }

        - next_partner_id: { type: (many2one), help: (This field shows you the next partner that will be automatically
            chosen by the system to go through the reconciliation process, based on the latest day it have been reconciled) }

        - actual_partner_id: { type: (many2one), help: (This field shows you the next partner that will be automatically
            chosen by the system to go through the reconciliation process, based on the latest day it have been reconciled) }

    Related Views:
        - Partner Reconcilation Process: {type : (form), inherit_id : (account.account_partner_reconcile_view), redefinition_type: (add, update, replace) }

    """

    _name = 'account.partner.reconcile.process'
    _inherit = 'account.partner.reconcile.process'
    _description = "Desoft Reconcilation Process partner by partner solution for Cuba companies"

    def _get_to_reconcile(self, cr, uid, context=None):
        """
        This method is used to obtain the quantity of partners to reconcile minus 1 that is the actual company.

        :returns: integer
        """

        cr.execute("""
                  SELECT p_id FROM (SELECT l.partner_id as p_id, SUM(l.debit) AS debit, SUM(l.credit) AS credit
                                    FROM account_move_line AS l LEFT JOIN account_account a ON (l.account_id = a.id)
                                                                LEFT JOIN res_partner p ON (p.id = l.partner_id)
                                    WHERE a.reconcile = 't'
                                    AND l.reconcile_id IS NULL
                                    AND  (l.date >  p.last_reconciliation_date OR  p.last_reconciliation_date IS NULL )
                                    AND  l.state <> 'draft'
                                    GROUP BY l.partner_id) AS tmp
                              WHERE debit > 0
                              AND credit > 0
                """
        )
        return len(map(lambda x: x[0], cr.fetchall())) - 1

    def _get_today_reconciled(self, cr, uid, context=None):

        """
        This method is used to obtain the quantity of partners already reconcilied plus 1 that is the actual company.

        :returns: integer
        """

        cr.execute(
                "SELECT l.partner_id " \
                "FROM account_move_line AS l LEFT JOIN res_partner p ON (p.id = l.partner_id) " \
                "WHERE l.reconcile_id IS NULL " \
                "AND %s =  to_char(p.last_reconciliation_date, 'YYYY-MM-DD') " \
                "AND l.state <> 'draft' " \
                "GROUP BY l.partner_id ",(time.strftime('%Y-%m-%d'),)
        )
        return len(map(lambda x: x[0], cr.fetchall())) + 1

    def _get_partner(self, cr, uid, context=None):

        """
        This method is used to obtain the id of next partner to reconcile.

        :returns: integer
        """

        move_line_obj = self.pool.get('account.move.line')

        partner = move_line_obj.get_next_partner_only(cr, uid, 1, 2, context=context)
        if not partner:
            return False
        return len(partner)> 1 and partner[1]['id']

    def _get_actual_partner_move_lines(self, cr, uid, context=None):

        """
        This method is used to obtain the move lines ids of the actual partner.

        :returns: integer
        """

        res = []
        move_line_obj = self.pool.get('account.move.line')
        partner = move_line_obj.get_next_partner_only(cr, uid, 1, 2, context=context)
        if partner:
            res = move_line_obj.search(cr, uid, [('partner_id','=',partner[0]['id'])])
        # else:
        #     raise osv.except_osv(_('Error !'),_('No fiscal year defined for this date !\nPlease create one from the configuration of the accounting menu.'))
        if not res:
            return False
        return res

    def _get_actual_partner(self, cr, uid, context=None):

        """
        This method is used to obtain the actual partner.

        :returns: integer
        """

        move_line_obj = self.pool.get('account.move.line')

        partner = move_line_obj.get_next_partner_only(cr, uid, 1, 2, context=context)
        if not partner:
            return False
        return partner[0]['id']

    def data_get(self, cr, uid, to_reconcile, today_reconciled, context=None):

        """
        This method is used to calculate the progress.

        :param to_reconcile: Remaining Partners.
        :param today_reconciled: Partners Reconciled Today.
        :returns: float
        """

        progress = (100 / (float(to_reconcile + today_reconciled) or 1.0)) * today_reconciled
        # move_line_obj = self.pool.get('account.move.line')
        # move_line_ids = move_line_obj.search(cr,uid,[])
        return {'progress':progress}

    def _check_actual_actual_partner_id(self, cr, uid, context=None):

        """
        This method is know if there a partner to reconcile.

        :returns: exception
        """

        if not self._get_actual_partner(cr, uid, context):
            raise osv.except_osv(_('Warning !'),_('There are not partners to reconcile.'))

    def default_get(self, cr, uid, fields, context=None):

        """
        This method is used load view fields: to_reconcile, today_reconciled.

        :returns: dictionary with fields values
        """

        res = super(df_account_partner_reconcile_process, self).default_get(cr, uid, fields, context=context)
        if 'to_reconcile' in res and 'today_reconciled' in res:
            data = self.data_get(cr, uid, res['to_reconcile'], res['today_reconciled'], context)
            res.update(data)
        return res

    def next_partner(self, cr, uid, ids, context=None):

        """
        This method is used obtain the next partner.

        :returns: None
        """

        action_ids = []
        if context is None:
            context = {}
        # move_line_obj = self.pool.get('account.move.line')
        res_partner_obj = self.pool.get('res.partner')

        partner_id = self.read(cr, uid, ids, ['actual_partner_id','next_partner_id'], context=context)
        if partner_id:
            res_partner_obj.write(cr, uid, partner_id[0]['actual_partner_id'][0], {'last_reconciliation_date': time.strftime('%Y-%m-%d')}, context)
        #TODO: we have to find a way to update the context of the current tab (we could open a new tab with the context but it's not really handy)
        #TODO: remove that comments when the client side dev is done

        ref = self.pool.get('ir.model.data').get_object_reference(cr, uid, 'account', 'action_account_partner_reconcile')
        if ref:
            action_ids += [ref[1]]
        todo_ids = self.pool.get('ir.actions.todo').search(cr, uid, [('action_id', 'in', action_ids)], context=context)
        self.pool.get('ir.actions.todo').write(cr, uid, todo_ids, {'state':'done','type':'manual'}, context=context)
        if partner_id[0]['next_partner_id']:
            to_reconcile = self._get_to_reconcile(cr, uid, context)
            today_reconciled = self._get_today_reconciled(cr, uid, context)
            progress = self.data_get(cr, uid, to_reconcile, today_reconciled, context)
            move_line_ids = self._get_actual_partner_move_lines(cr, uid, context)
            move_line_objs = self.pool.get('account.move.line').browse(cr, uid, move_line_ids, context=context)
            move_line = self.pool.get('account.move.line')
            for move_line_obj in move_line_objs:
                move_line.write(cr, uid, move_line_obj.id,{'reconcile_partner_wiz': partner_id[0]['id']})

            new_vals = {
                'to_reconcile': to_reconcile,
                'today_reconciled': today_reconciled,
                'next_partner_id': self._get_partner(cr, uid, context),
                'actual_partner_id': self._get_actual_partner(cr, uid, context),
                # 'move_line_ids': self._get_actual_partner_move_lines(cr, uid, context),
                'progress': progress['progress']
            }
            self.write(cr, uid, partner_id[0]['id'], new_vals, context=context)
            return {'type': ''}
        else:
            return {'type': 'ir.actions.act_window_close'}

    _columns = {
        'move_line_ids': fields.one2many('account.move.line', 'reconcile_partner_wiz', 'Entries'),
        'to_reconcile': fields.float('Remaining Partners', readonly=True, help='This is the remaining partners for who you should check if there is something to reconcile or not. This figure already count the current partner as reconciled.'),
        'today_reconciled': fields.float('Partners Reconciled Today', readonly=True, help='This figure depicts the total number of partners that have gone throught the reconciliation process today. The current partner is counted as already processed.'),
        'progress': fields.float('Progress', readonly=True, help='Shows you the progress made today on the reconciliation process. Given by \nPartners Reconciled Today / (Remaining Partners + Partners Reconciled Today)'),
        'next_partner_id': fields.many2one('res.partner', 'Next Partner to Reconcile', readonly=True, help='This field shows you the next partner that will be automatically chosen by the system to go through the reconciliation process, based on the latest day it have been reconciled.'), # TODO: remove the readonly=True when teh client side will allow to update the context of existing tab, so that the user can change this value if he doesn't want to follow openerp proposal
        'actual_partner_id': fields.many2one('res.partner', 'Actual Partner to Reconcile', readonly=True, help='This field shows you the next partner that will be automatically chosen by the system to go through the reconciliation process, based on the latest day it have been reconciled.'), # TODO: remove the readonly=True when teh client side will allow to update the context of existing tab, so that the user can change this value if he doesn't want to follow openerp proposal
    }

    _defaults = {
        'to_reconcile': _get_to_reconcile,
        'today_reconciled': _get_today_reconciled,
        'next_partner_id': _get_partner,
        'actual_partner_id': _get_actual_partner,
        'move_line_ids':_get_actual_partner_move_lines,
    }

df_account_partner_reconcile_process()
