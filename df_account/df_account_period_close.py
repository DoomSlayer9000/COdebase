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


class df_account_period_close(osv.osv_memory):

    """
    Class purpose:
        - Desoft solution to extend the close period solution including a list of all the account moves that are in
        a draft state to a period and a list of all the subsystems including by the base line of Desoft with their
        state and in case that a subsystem is not ready a message about the problem in the period.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of period close solution.

    Inherited model:
        - account.period.close

    Model Fields:
        - account_moves: { type: (function), help: (Used to load the list of account moves of this period from the am_ids
        field) }

        - view_moves: { type: (boolean), help: (To view the account moves if exist any) }

        - am_ids: { type: (char), help: (Used to store account moves related to the period in a string) }

        - subsys_flag: { type: (boolean), help: (To view the subsystem list if exist any) }

        - subsystems: { type: (function), help: (Used to load the list of subsystems of this period from the subsys_ids
        field) }

        - subsys_ids: { type: (char), help: (Used to store subsystems list related to the period in a string) }

        - sure2: { type: (boolean), help: (To execute the close period functionality at a second time) }

        - sure3: { type: (boolean), help: (To execute the close period functionality at a third time) }

    Related Views:
        - df.account.period.close.form: {type : (form), inherit_id : (account.view_account_period_close), redefinition_type: (add, update, replace) }

    """

    _name = "account.period.close"
    _inherit = 'account.period.close'
    _description = "Desoft account solution for Cuba companies"

    def _moves_ids(self, cr, uid, ids, name, args, context=None):

        """
        This method is used to get the account moves ids from the am_ids field of the model.

        :returns: dictionary of all account moves correspondent to the wizard
        """

        res = {}
        wiz = self.browse(cr, uid, ids, context=context)
        am_ids = wiz[0].am_ids
        if am_ids:
            list_temp = am_ids.split(',')
            aux_list = []
            for n in list_temp:
                aux_list.append(int(n))
            res[ids[0]] = aux_list
        return res

    def _subsys_ids(self, cr, uid, ids, name, args, context=None):

        """
        This method is used to get the subsystems ids from the subsys_ids field of the model.

        :returns: dictionary of all subsystems correspondent to the wizard
        """

        res = {}
        wiz = self.browse(cr, uid, ids, context=context)
        subsys_ids = wiz[0].subsys_ids
        if subsys_ids:
            list_temp = subsys_ids.split(',')
            aux_list = []
            for n in list_temp:
                aux_list.append(int(n))
            res[ids[0]] = aux_list
        return res

    _columns = {
        'account_moves': fields.function(_moves_ids,\
                                         type='one2many', obj='account.move'),
        'view_moves': fields.boolean('Check this box'),
        'am_ids': fields.char('Account Move Ids', size=10000),
        'subsys_flag': fields.boolean('Check this box'),
        'subsystems': fields.function(_subsys_ids,\
                                         type='one2many', obj='df.subsystem'),
        'subsys_ids': fields.char('Subsystems Ids', size=10000),
        'sure2': fields.boolean('Check this box'),
        'sure3': fields.boolean('Check this box')
    }

    _defaults = {
        'view_moves': False,
        'am_ids': '',
        'subsys_flag': False,
        'subsys_ids': '',
        'sure2': False
    }

    def _obtain_previous_period(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to obtain the first of all previous opened periods.

        :returns: integer
        """

        id = None
        opened = self.pool.get('account.period')._open_periods1(cr, uid, cmp_id, fy_id)
        if opened:
            # id = self.search(cr, uid, [('state', '=', 'draft'), ('company_id', '=', cmp_id),
            #                            ('fiscalyear_id', '=', fy_id)])
            id = opened[0]
        return id

    def data_save(self, cr, uid, ids, context=None):

        """
        This function close period
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: account period close’s ID or list of IDs
         """
        period_pool = self.pool.get('account.period')
        account_move_obj_pool = self.pool.get('account.move')
        subsystem_obj = self.pool.get('df.subsystem')

        mode = 'done'
        next = True
        list_moves = []
        list_subsys = []
        res = {}
        false_flag = False
        true_flag = False
        aux_dict = {}
        cr.execute('DELETE FROM df_subsystem')

        for form in self.read(cr, uid, ids, context=context):
            if form['sure']:
                aux_dict = self.check_close_module(cr, uid, subsystems={},
                                                   context=context).items()
                for k, v in aux_dict:
                    for k1, v1 in v.items():
                        if not v1[0]:
                            false_flag = True
                        else:
                            true_flag = True
                for id in context['active_ids']:
                    account_move_ids1 = account_move_obj_pool.search(cr, uid,
                                        [('period_id', '=', id),
                                         ('state', '=', "posted")],
                                        context=context)
                    for element in account_move_ids1:
                        elem = account_move_obj_pool.browse(cr, uid, element,
                                                            context=context)
                        if not elem.module:
                            next = False
                            list_moves.append(str(element))
                if not next or false_flag or true_flag:
                    if false_flag:
                        for k, v in aux_dict:
                            for k1, v1 in v.items():
                                subsystem_obj.create(cr, uid, {
                                    'name': k,
                                    'state': v1[0],
                                    'problems_message': v1[1],
                                    'period': self.pool.get('account.period').browse(cr, uid, k1).code
                                }, context)
                        for e in subsystem_obj.search(cr, uid, [],
                                                      context=context):
                            list_subsys.append(str(e))
                        string = ','.join(list_subsys)
                        vals = {
                            'subsys_flag': True,
                            'subsys_ids': string,
                            'sure':False
                        }
                    elif not next:
                        string = ','.join(list_moves)
                        vals = {
                            'view_moves': True,
                            'am_ids': string,
                            'sure': False
                        }
                    elif true_flag:
                        for k, v in aux_dict:
                            for k1, v1 in v.items():
                                subsystem_obj.create(cr, uid, {
                                    'name': k,
                                    'state': v1[0],
                                    'problems_message': v1[1],
                                    'period': self.pool.get('account.period').browse(cr, uid, k1).code
                                }, context)
                        for e in subsystem_obj.search(cr, uid, [],
                                                      context=context):
                            list_subsys.append(str(e))
                        string = ','.join(list_subsys)
                        vals = {
                            'subsys_flag': True,
                            'subsys_ids': string,
                            'sure': False
                        }
                    self.write(cr, uid, ids, vals, context=context)
                else:
                    for id in context['active_ids']:
                        cr.execute('update account_journal_period \
                        set state=%s where period_id=%s',
                                                 (mode, id))
                        cr.execute('update account_period set \
                        state=%s where id=%s', (mode, id))
                        # Log message for Period
                        for period_id, name in period_pool.\
                        name_get(cr, uid, [id]):
                            period_pool.log(cr, uid, period_id, _("Period '%s' is closed, no more modification "
                                    "allowed for this period.")% (name))
                    return {'type': 'ir.actions.act_window_close'}
            else:
                if form['sure2']:
                    for id in context['active_ids']:
                        cr.execute('update account_journal_period \
                        set state=%s where period_id=%s',
                                                 (mode, id))
                        cr.execute('update account_period set \
                        state=%s where id=%s', (mode, id))
                        # Log message for Period
                        for period_id, name in period_pool.\
                        name_get(cr, uid, [id]):
                            period_pool.log(cr, uid, period_id,
                                    _("Period '%s' is closed, "
                                    "no more modification "
                                    "allowed for this period.")
                                            % (name))
                    return {'type': 'ir.actions.act_window_close'}
                if form['sure3']:
                    pass_close = True

                    aux_dict = self.check_close_module(cr, uid, subsystems={},
                                                   context=context).items()
                    for k, v in aux_dict:
                        for k1, v1 in v.items():
                            if not v1[0]:
                                false_flag = True
                                pass_close = False
                            else:
                                true_flag = True
                    if not pass_close:
                        for id in context['active_ids']:
                            account_move_ids1 = account_move_obj_pool.search(cr, uid,
                                                [('period_id', '=', id),
                                                 ('state', '=', "posted")],
                                                context=context)
                            for element in account_move_ids1:
                                elem = account_move_obj_pool.browse(cr, uid, element,
                                                                    context=context)
                                if not elem.module:
                                    next = False
                                    list_moves.append(str(element))
                        if not next or false_flag or true_flag:
                            if false_flag:
                                for k, v in aux_dict:
                                    for k1, v1 in v.items():
                                        subsystem_obj.create(cr, uid, {
                                            'name': k,
                                            'state': v1[0],
                                            'problems_message': v1[1],
                                            'period': self.pool.get('account.period').browse(cr, uid, k1).code
                                        }, context)
                                for e in subsystem_obj.search(cr, uid, [],
                                                              context=context):
                                    list_subsys.append(str(e))
                                string = ','.join(list_subsys)
                                vals = {
                                    'subsys_flag': True,
                                    'subsys_ids': string,
                                    'sure' : False,
                                    'sure2':False,
                                    'view_moves': False,
                                    'am_ids': '',
                                }
                            elif not next:
                                string = ','.join(list_moves)
                                vals = {
                                    'view_moves': True,
                                    'am_ids': string,
                                    'sure': False,
                                    'sure3':False,
                                    'subsys_flag': False,
                                    'subsys_ids': '',
                                }
                            elif true_flag:
                                for k, v in aux_dict:
                                    for k1, v1 in v.items():
                                        subsystem_obj.create(cr, uid, {
                                            'name': k,
                                            'state': v1[0],
                                            'problems_message': v1[1],
                                            'period': self.pool.get('account.period').browse(cr, uid, k1).code
                                        }, context)
                                for e in subsystem_obj.search(cr, uid, [],
                                                              context=context):
                                    list_subsys.append(str(e))
                                string = ','.join(list_subsys)
                                vals = {
                                    'subsys_flag': True,
                                    'subsys_ids': string,
                                    'sure': False,
                                    'sure2':False,
                                    'view_moves': False,
                                    'am_ids': '',
                                }
                            self.write(cr, uid, ids, vals, context=context)
                        else:
                            for id in context['active_ids']:
                                cr.execute('update account_journal_period \
                                set state=%s where period_id=%s',
                                                         (mode, id))
                                cr.execute('update account_period set \
                                state=%s where id=%s', (mode, id))
                                # Log message for Period
                                for period_id, name in period_pool.\
                                name_get(cr, uid, [id]):
                                    period_pool.log(cr, uid, period_id, _("Period '%s' is closed, no more modification "
                                            "allowed for this period.")% (name))
                            return {'type': 'ir.actions.act_window_close'}
                    else:
                        for id in context['active_ids']:
                            account_move_ids1 = account_move_obj_pool.search(cr, uid,
                                                [('period_id', '=', id),
                                                 ('state', '=', "posted")],
                                                context=context)
                            for element in account_move_ids1:
                                elem = account_move_obj_pool.browse(cr, uid, element,
                                                                        context=context)

                                if not elem.module:
                                    next = False
                                    list_moves.append(str(element))
                        if not next:
                            string = ','.join(list_moves)
                            vals = {
                                'view_moves': True,
                                'am_ids': string,
                                'sure': False,
                                'sure3':False,
                                'subsys_flag': False,
                                'subsys_ids': '',
                            }
                            self.write(cr, uid, ids, vals, context=context)
                        else:

                            for id in context['active_ids']:
                                cr.execute('update account_journal_period \
                                set state=%s where period_id=%s',
                                                         (mode, id))
                                cr.execute('update account_period set \
                                state=%s where id=%s', (mode, id))
                                # Log message for Period
                                for period_id, name in period_pool.\
                                name_get(cr, uid, [id]):
                                    period_pool.log(cr, uid, period_id,
                                            _("Period '%s' is closed, "
                                            "no more modification "
                                            "allowed for this period.")
                                                    % (name))
                            return {'type': 'ir.actions.act_window_close'}
                else:
                    vals = {
                            'subsys_flag': False,
                            'subsys_ids': '',
                            'view_moves': False,
                            'am_ids': ''
                            }
                    self.write(cr, uid, ids, vals, context=context)
                    if not form['sure']:
                        raise osv.except_osv(_('Warning !'),
                        _("To close a period you must check the previous option."))


    def check_close_module(self, cr, uid, subsystems={}, context=None):
        """
        Check if the the given modules are correct.

        @param modules:
        Tuples dictionary that contains the subsystem name as key and a tuple
        as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':{period_id:['subsystem_state','subsystem_problems_message'],...}}

        @return:
        If at least one subsystem fails the period will not be balanced out and
        the return will be a tuples dictionary that contains the subsystem name 
        as key and a tuple as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':{period_id:['subsystem_state','subsystem_problems_message'],...}}

        """
        count = 1
        if context['active_ids']:

            for inst in self.pool.get('account.period').browse(cr, uid, context['active_ids']):
                id_previous_period = self._obtain_previous_period(cr, uid, inst.company_id.id, inst.fiscalyear_id.id)
                if id_previous_period != inst.id:
                    subsystems[_('Accounting')] = {inst.id:
                       [False, _("In order to close period, you must close period with name: %s")
                               % (self.pool.get('account.period').browse(cr, uid, id_previous_period).name,)]}

            if not subsystems.get(_('Accounting')):
                account_move_obj_pool = self.pool.get('account.move')
                account_move_ids = account_move_obj_pool.search(cr, uid,
                                [('period_id', 'in', context['active_ids']),
                                 ('state', '=', 'draft')], context=context)
                if account_move_ids:
                    for obj in account_move_obj_pool.browse(cr, uid,
                                                            account_move_ids):
                        if subsystems.get(_('Accounting')):
                            if obj.period_id.id not in subsystems.get(_('Accounting')).iterkeys():
                                subsystems.get('Accounting')[obj.period_id.id] = \
                                    [False, _("In order to close a period, you must: ") + '\n' + _("%s- Post related journal entries: ") % (str(count),)
                                            + '\n' +_("move_date_%s") % (str(obj.date),)]
                                count += 1
                            else:
                                subsystems.get(_('Accounting'))[obj.period_id.id] = [False, subsystems.get(_('Accounting')).
                                    get(obj.period_id.id)[1] + '\n' + _(", move_date_%s") % (str(obj.date),)]
                                count += 1
                        else:
                            subsystems[_('Accounting')] = {obj.period_id.id:
                                   [False, _("In order to close a period, you must: ") + '\n' + _("%s- Post related journal entries: ") % (str(count),)
                                        + '\n' + _("move_date_%s") % (str(obj.date),)]}
                            count += 1
                else:
                    for period_obj_instance in self.pool.get('account.period').browse(cr, uid, context['active_ids']):
                        if subsystems.get(_('Accounting')):
                            subsystems.get('Accounting')[period_obj_instance.id] = [True, ""]
                        else:
                            subsystems[_('Accounting')] = {period_obj_instance.id: [True,""]}

                account_move_line_obj_pool = self.pool.get('account.move.line')
                account_move_line_ids = account_move_line_obj_pool.search(cr, uid,
                                                          [('period_id', 'in', context['active_ids'])], context=context)
                account_obj = self.pool.get('account.account')
                for ml in account_move_line_obj_pool.browse(cr, uid, account_move_line_ids):
                    account = ml.account_id
                    if account.nature == 'mixed':
                        if account.without_balance and account.balance != 0.0:
                            if not subsystems.get(_('Accounting')):
                                subsystems[_('Accounting')] = {ml.period_id.id:
                                           [False, _("In order to close a period, you must: ") + '\n' +
                                           _("%s- Leave the following account without balance: %s")
                                           % (str(count), account.code)]}
                                count += 1
                            else:
                                subsystems.get(_('Accounting'))[ml.period_id.id] = \
                                    [False, subsystems.get(_('Accounting')).get(ml.period_id.id)[1] + '\n' +
                                    _("%s- Leave the following account without balance: %s") % (str(count), account.code)]
                                count += 1
                        elif not account.without_balance and account.balance == 0.0:
                            if not subsystems.get(_('Accounting')):
                                subsystems[_('Accounting')] = {ml.period_id.id:
                                   [False, _("In order to close a period, you must: ") + '\n' +
                                    _("%s- Leave the following account with balance: %s") % (str(count), account.code)]}
                                count += 1
                            else:
                                subsystems.get(_('Accounting'))[ml.period_id.id] = \
                                    [False, subsystems.get(_('Accounting')).get(ml.period_id.id)[1] + '\n' +
                                    _("%s- Leave the following account with balance: %s") % (str(count), account.code)]
                                count += 1
                self.check_special_period_by_subsystem(cr, uid, subsystems=subsystems, context=context)
        return subsystems

    def check_special_period_by_subsystem(self, cr, uid, subsystems={}, context=None):
        active_period_ids = context['active_ids']
        period_obj = self.pool.get('account.period')

        for period_id in active_period_ids:
            period_instance = period_obj.browse(cr, uid, period_id)
            if period_instance.special:
                for k, v in subsystems.items():
                    for k1, v1 in v.items():
                        if k1 == period_id:
                            del v[k1]
df_account_period_close()


class df_subsystem(osv.osv):

    """
    Class purpose:
        - Desoft solution to show the state of all the subsystem on the base line.

    Type of inheritances used:
        - None.

    Inheritance Purpose:
        - None.

    Inherited model:
        - None

    Model Fields:
        - name: { type: (char), help: (Used to store the name of the subsytem) }

        - period: { type: (char), help: (Used to store the name of the period) }

        - state1: { type: (function), help: (Used to show the state of a subsystem) }

        - problems_message: { type: (text), help: (Used to store the message of the subsystem just in case of a problem) }

    Related Views:
        - df.subsystem.form: {type : (form), inherit_id : (none), redefinition_type: (add) }

    """

    _name = "df.subsystem"

    def _states1(self, cr, uid, ids, name, args, context=None):

        """
        This method is used to show through a boolean field if the subsystem is ready or not.

        :returns: dictionary of values to each subsystem
        """

        res = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            if obj.state:
                res[obj.id] = _('Ready to close')
            else:
                res[obj.id] = _('Do not proceed')
        return res

    _columns = {
        'name': fields.char('Name', size=100, required=True),
        'period': fields.char('Period', size=100, required=True),
        'state': fields.boolean('State', required=True),
        'state1': fields.function(_states1, 'State', type='char',
                                  obj='account.move'),
        'problems_message': fields.text('Problems Message', size=100000000, translate=True, required=True),
    }

    _defaults = {
        'state': True
    }

df_subsystem()
