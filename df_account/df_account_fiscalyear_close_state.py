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


class df_account_fiscalyear_close_state(osv.osv_memory):
    """
    Class purpose:
        - Desoft solution to use for Closes State Account Fiscalyear.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Closes State Account Fiscalyear of OpenERP.

    Inherited model:
        - account.fiscalyear.close.state

    Model Fields: none

    Related Views: none
    """

    _name = "account.fiscalyear.close.state"
    _inherit = "account.fiscalyear.close.state"

    def data_save(self, cr, uid, ids, context=None):
        '''
        Function data_save: This function close account fiscalyea

        @param ids: List of Account fiscalyear close states IDs

        @return: Returns a dict that contains the close of the wizard.
                type: dict
        '''

        if self.account_move_check(cr, uid, ids, context) == True:
                if self.secureExecution(cr, uid, ids, context) == True:
                    for data in  self.read(cr, uid, ids, context=context):
                        fy_id = data['fy_id'][0]
                        pool_period = self.pool.get('account.period')
                        bool_flag = pool_period.search(cr, uid,
                                        [('fiscalyear_id', '=', fy_id),
                                              ('state', '!=', 'done')],
                                                       context=context)
                        if bool_flag:
                            nam_t = {}
                            res = {'name': {}}
                            for x in bool_flag:
                                nam = pool_period.browse(cr, uid,
                                                x, context=context).name
                                nam_t[str(nam)] = True
                            black_list = nam_t.keys()
                            res['name'] = black_list
                            show = ','.join(black_list)
                            raise osv.except_osv(_('Error'),
                                        _('You can not to make the operation because this Fiscal Year have opening period like:%s.') % (show))

                        cr.execute('UPDATE account_journal_period ' \
                                    'SET state = %s ' \
                                    'WHERE period_id IN (SELECT id \
                                    FROM account_period \
                                    WHERE fiscalyear_id = %s)',
                                ('done', fy_id))
                        cr.execute('UPDATE account_fiscalyear ' \
                                'SET state = %s WHERE id = %s', ('done',
                                                                 fy_id))
                        # Log message for Fiscalyear
                        fy_pool = self.pool.get('account.fiscalyear')
                        fy_code = fy_pool.browse(cr, uid, fy_id,
                                                 context=context).code
                        fy_pool.log(cr, uid, fy_id,
                                    "Fiscal year '%s' is closed, no more \
                                    modification allowed." % (fy_code))
                        return {'type': 'ir.actions.act_window_close'}

                else:
                    raise osv.except_osv(_('Error'),
                                        _('You can not to make the operation because the move not balanced'))
        else:
            raise osv.except_osv(_('Error'),
                                 _("You can not to make the operation, the state may be 'posted' and / or movements should be in the same fiscal year"))

    def _get_children_and_consol(self, cr, uid, ids, context=None):
        '''
        Function _get_children_and_consol: This function search for all the children and all consolidated 
                                           children (recursively) of the given account ids

        @param ids: List of Account fiscalyear close states IDs

        @return: Returns a list that contains the acccount ids.
                type: list
        '''
        ids2 = self.pool.get('account.account').search(cr, uid, [('parent_id',
                                                            'child_of', ids)],
                                                       context=context)
        ids3 = []
        for rec in self.pool.get('account.account').browse(cr, uid, ids2,
                                                           context=context):
            for child in rec.child_consol_ids:
                ids3.append(child.id)
        if ids3:
            ids3 = self._get_children_and_consol(cr, uid, ids3, context)
        return ids2 + ids3

    def secureExecution(self, cr, uid, ids, context=None):
        '''
        Function secureExecution: This function secureExecution: Verify amount account.

        @param ids: List of Account fiscalyear close states IDs

        @return: Return True if balance is '0'
                type: bool
        '''
        ids_acc = self.pool.get('account.account').search(cr, uid,
                                                    [('type', '!=', 'view')],
                                                    context=context)
        children_and_consolidated = self._get_children_and_consol(cr, uid,
                                                    ids_acc, context=context)
        for child_account in children_and_consolidated:
            cr.execute('SELECT (sum(debit) - sum(credit)) as tot_balance \
                FROM account_move_line l \
                WHERE l.account_id = %s', (child_account,))
            sum_balance = cr.fetchone()[0] or 0.0

            if sum_balance != 0.0:
                return False

        return True

    def account_move_check(self, cr, uid, ids, context=None):
        '''
        Function account_move_check: This function account_move_check: Verify state of move.

        @param ids: List IDs

        @return: Return True if state is posted
                type: bool
        '''
        account_move_obj = self.pool.get('account.move').search(cr, uid, [],
                                                            context=context)
        account_move_ids = []
        for data in self.read(cr, uid, ids, context=context):
            fy_id = data['fy_id'][0]
            for acc_mov in self.pool.get('account.move').browse(cr, uid,
                                                            account_move_obj,
                                                            context=context):
                if acc_mov.period_id.fiscalyear_id.id == fy_id:
                    account_move_ids.append(acc_mov)

            for acc_move_ids in account_move_ids:
                if acc_move_ids.state != 'posted':
                    return False
        return True

df_account_fiscalyear_close_state()
