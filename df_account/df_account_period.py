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
import openerp
import re
import time
import datetime
from dateutil.relativedelta import relativedelta


class df_account_period(osv.osv):

    """
    Class purpose:
        - Desoft solution to extend the functionalities of period solution including new restrictions refered to the
        cuban accounting.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of period solution.

    Inherited model:
        - account.period

    Model Fields:
        - initial: { type: (boolean), help: (Used to define if a period its initial or not) }

    Related Views:
        - None

    Restrictions:
        - check_duration: To check if the duration of the Period(s) is/are invalid.
        - check_year_limit: To check if Some periods overlap or the date period is not in the scope
                              of the fiscal year.
        - check_open_periods: To check that not exist more than 3 periods opened.
    """

    _name = "account.period"
    _inherit = 'account.period'
    _description = "Account period"

    _columns = {
        'date_stop': fields.date('End of Period', required=True,
                                 states={'done': [('readonly', True)]}),
        'initial': fields.boolean('Initial Period'),
    }

    _defaults = {
        'initial': False,
    }

    def _check_duration(self, cr, uid, ids, context=None):

        """
        This method is used verified that stop date its bigger than start date.

        :returns: boolean
        """

        obj_period = self.browse(cr, uid, ids[0], context=context)
        if obj_period.date_stop < obj_period.date_start:
            return False
        return True

    def _check_year_limit(self, cr, uid, ids, context=None):

        """
        This method is used verified the limit of the year.

        :returns: boolean
        """

        for obj_period in self.browse(cr, uid, ids, context=context):
            if obj_period.special:
                continue

            if obj_period.fiscalyear_id.date_stop < obj_period.date_stop or \
               obj_period.fiscalyear_id.date_stop < obj_period.date_start or \
               obj_period.fiscalyear_id.date_start > obj_period.date_start or \
               obj_period.fiscalyear_id.date_start > obj_period.date_stop:
                return False

            pids = self.search(cr, uid,
                               [('date_stop', '>=', obj_period.date_start),
                                ('date_start', '<=', obj_period.date_stop),
                                ('special', '=', False),
                                ('initial', '=', False),
                                ('id', '<>', obj_period.id)])
            for period in self.browse(cr, uid, pids):
                if period.fiscalyear_id.company_id.id == \
                        obj_period.fiscalyear_id.company_id.id:
                    return False
        return True

    def _check_open_periods(self, cr, uid, ids, context=None):

        """
        This method is used verified the open periods.

        :returns: boolean
        """

        instance = self.browse(cr, uid, ids, context=context)[0]
        cmpny_id = self.pool.get('res.users').browse(cr, uid, uid, context).company_id.id
        quantity = self._open_periods(cr, uid, cmpny_id, instance.fiscalyear_id.id)
        if quantity < 3:
            return True
        else:
            return False

    def _open_periods(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to obtain the quantity of opened periods.

        :param cmp_id: Company id.
        :param fy_id: Fiscal Year id.
        :returns: boolean
        """

        ids = self.search(cr, uid, [('state', '=', 'draft'), ('company_id', '=', cmp_id),
                                    ('fiscalyear_id', '=', fy_id)])
        return len(ids)

    def _open_periods1(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to obtain the id list of opened periods.

        :param cmp_id: Company id.
        :param fy_id: Fiscal Year id.
        :returns: list
        """

        ids = self.search(cr, uid, [('state', '=', 'draft'), ('company_id', '=', cmp_id),
                                    ('fiscalyear_id', '=', fy_id)],order='date_start, special desc' )
        return ids

    def _obtain_last_period(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to obtain the last period.

        :param cmp_id: Company id.
        :param fy_id: Fiscal Year id.
        :returns: integer
        """

        id = None
        opened = self._open_periods1(cr, uid, cmp_id, fy_id)
        if opened:
            # id = self.search(cr, uid, [('state', '=', 'draft'), ('company_id', '=', cmp_id),
            #                            ('fiscalyear_id', '=', fy_id)])
            id = opened[len(opened)-1]
        return id

    _constraints = [
        (_check_duration, _('Error ! The duration of the Period(s) is/are invalid. '),
         ['date_stop']),
        (_check_year_limit, _('Invalid period ! Some periods overlap or the date period is not in the scope'
                              ' of the fiscal year.'), ['date_stop']),
        (_check_open_periods, _('You can not open more than 3 periods!'),
         ['state'])
    ]

    def build_ctx_periods(self, cr, uid, period_from_id, period_to_id):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)

        context = {}
        context.update({'lang': user.context_lang})

        if period_from_id == period_to_id:
            return period_from_id
        period_from = self.browse(cr, uid, period_from_id)
        period_date_start = period_from.date_start
        company1_id = period_from.company_id.id
        period_to = self.browse(cr, uid, period_to_id)
        period_date_stop = period_to.date_stop
        company2_id = period_to.company_id.id
        if company1_id != company2_id:
            raise osv.except_osv(_('Error'),
            _('You should have chosen periods that belongs to the same company'))
        if period_date_start > period_date_stop:
            raise osv.except_osv(_('Error'),
                        _('Start period should be smaller then End period'))
        #for period from = january, we want to exclude the opening period (but it has same date_from,
        # so we have to check if period_from is special or not to include that clause or not in the search).
        if period_from.special:
            return self.search(cr, uid, [('date_start', '>=', period_date_start),
                                         ('date_stop', '<=', period_date_stop),
                                         ('company_id', '=', company1_id)])
        return self.search(cr, uid, [('date_start', '>=', period_date_start),
                                     ('date_stop', '<=', period_date_stop),
                                     ('company_id', '=', company1_id),
                                     ('special', '=', False)])
    def initial_period_opened(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to verified the existence of an initial periods opened.

        :param cmp_id: Company id.
        :param fy_id: Fiscal Year id.
        :returns: integer
        """

        id = None
        id = self.search(cr, uid, [('special', '=', False), ('company_id', '=', cmp_id),
                                       ('fiscalyear_id', '=', fy_id), ('state','=','draft'),
                                       ('initial' , '=', True)])
        return id

    def normal_periods_opened(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to verified the existence of an normal periods opened.

        :param cmp_id: Company id.
        :param fy_id: Fiscal Year id.
        :returns: integer
        """

        id = None
        id = self.search(cr, uid, [('special', '=', False), ('company_id', '=', cmp_id),
                                       ('fiscalyear_id', '=', fy_id), ('state','=','draft')])
        return id

    def special_periods_opened(self, cr, uid, cmp_id, fy_id):

        """
        This method is used to verified the existence of an special periods opened.

        :param cmp_id: Company id.
        :param fy_id: Fiscal Year id.
        :returns: integer
        """

        id = None
        id = self.search(cr, uid, [('special', '=', True), ('company_id', '=', cmp_id),
                                       ('fiscalyear_id', '=', fy_id), ('state','=','draft')])
        return id

    def action_draft(self, cr, uid, ids, context=None):

        """
        This method is used to open a period.

        :returns: None
        """

        mode = 'draft'
        instance = self.browse(cr, uid, ids, context=context)[0]
        quantity = self._open_periods(cr, uid,instance.company_id.id, instance.fiscalyear_id.id)
        last_instance = self.browse(cr, uid, self._obtain_last_period(cr, uid, instance.company_id.id,
                                                                     instance.fiscalyear_id.id), context=context)
        period_obj = self.pool.get('account.period')

        if instance.initial:
            raise osv.except_osv(_('Error !'), _('This is an initial period. When a period like this have been closed'
                                                               ' it can not be open again!'))
        else:
            company_id = self.pool.get('res.users').browse(cr, uid, uid, context).company_id.id
            init_period_id = period_obj.search(cr, uid, [('initial', '=', True), ('company_id', '=', company_id), ('state', '=', 'draft')])
            if not init_period_id:
                if instance.special:
                    if not self.normal_periods_opened(cr, uid, instance.company_id.id, instance.fiscalyear_id.id):
                        if not self.special_periods_opened(cr, uid, instance.company_id.id, instance.fiscalyear_id.id):
                            cr.execute('update account_journal_period set state=%s where period_id in %s', (mode, tuple(ids),))
                            cr.execute('update account_period set state=%s where id in %s', (mode, tuple(ids),))
                        else:
                            raise osv.except_osv(_('Warning !'), _('You must close first the special period opened'
                                                                   ' to proceed with this operation!'))
                    else:
                        raise osv.except_osv(_('Warning !'), _('You must close first the normal period(s) opened'
                                                                   ' to proceed with this operation!'))
                else:
                    if not self.special_periods_opened(cr, uid, instance.company_id.id,instance.fiscalyear_id.id):
                        if quantity < 3:
                            if quantity == 1:
                                # if self.initial_period_opened(cr, uid, instance.company_id.id,instance.fiscalyear_id.id):
                                #     cr.execute('update account_journal_period set state=%s where period_id in %s', (mode, tuple(ids),))
                                #     cr.execute('update account_period set state=%s where id in %s', (mode, tuple(ids),))
                                #     return True
                                # else:
                                this_month = (datetime.datetime.strptime(instance.date_stop, '%Y-%m-%d')).month
                                last_month = (datetime.datetime.strptime(last_instance.date_stop, '%Y-%m-%d')).month
                                if this_month - last_month == 1:
                                    cr.execute('update account_journal_period set state=%s where period_id in %s', (mode, tuple(ids),))
                                    cr.execute('update account_period set state=%s where id in %s', (mode, tuple(ids),))
                                    return True
                                else:
                                    raise osv.except_osv(_('Warning!'), _('You can not open more than 3 periods or can not open'
                                                                           ' a period that not be consecutive to the open period!'))
                            elif quantity == 2:
                                this_month = (datetime.datetime.strptime(instance.date_stop, '%Y-%m-%d')).month
                                last_month = (datetime.datetime.strptime(last_instance.date_stop, '%Y-%m-%d')).month
                                if this_month - last_month == 1:
                                    cr.execute('update account_journal_period set state=%s where period_id in %s', (mode, tuple(ids),))
                                    cr.execute('update account_period set state=%s where id in %s', (mode, tuple(ids),))
                                    return True
                                else:
                                    raise osv.except_osv(_('Warning!'), _('You can not open more than 3 periods or can not open'
                                                                           ' a period that not be consecutive to the open period!'))
                            else:
                                cr.execute('update account_journal_period set state=%s where period_id in %s', (mode, tuple(ids),))
                                cr.execute('update account_period set state=%s where id in %s', (mode, tuple(ids),))
                                return True
                        else:
                            raise osv.except_osv(_('Warning!'), _('You can not open more than 3 periods or can not open'
                                                                   ' a period that not be consecutive to the open period!'))
                    else:
                        raise osv.except_osv(_('Warning !'), _('You must close first the special period opened'
                                                                   ' to proceed with this operation!'))
            else:
                raise osv.except_osv(_('Warning !'), _('You must close first the initial period for this company'
                                                                   ' to proceed with this operation!'))

    def create(self, cr, uid, vals, context=None):

        """
        This method is used to create period.

        :returns: None
        """


        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        date_stop = vals.get('date_stop',False)
        cmpny_id = self.pool.get('res.users').browse(cr, uid, uid, context).company_id.id
        quantity = self._open_periods(cr, uid, cmpny_id, vals.get('fiscalyear_id', False))
        last_instance = self.browse(cr, uid, self._obtain_last_period(cr,uid, cmpny_id,
                                                  vals.get('fiscalyear_id', False)), context=context)
        if quantity < 3:
            if quantity == 1:
                if type(date_stop) == str or type(date_stop) == unicode:
                    this_month = (datetime.datetime.strptime(date_stop,
                                                             '%Y-%m-%d')).month
                else:
                    this_month = int(date_stop.strftime('%m'))
                                        
                last_month = (datetime.datetime.strptime(last_instance.date_stop,
                                                         '%Y-%m-%d')).month
                if this_month - last_month == 1:
                    super(df_account_period, self).create(cr, uid, vals,
                                                          context)
                else:
                    vals.update({
                        'state': 'done'
                    })
                    super(df_account_period, self).create(cr, uid, vals,
                                                          context)
            else:
                return super(df_account_period, self).create(cr, uid, vals,
                                                             context)
        else:
            vals.update({
                'state': 'done'
            })
            super(df_account_period, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context=None):

        """
        This method is used to update a period.

        :returns: id
        """

        move_lines = self.pool.get('account.move.line').search(cr, uid, [('period_id', 'in', ids)])
        old_instance = self.browse(cr, uid, ids[0])
        special_out = vals.get('special', False)
        if move_lines and special_out:
            if old_instance.special != vals.get('special'):
                if vals.get('special'):
                    raise osv.except_osv(_('Warning !'), _('You can not modify the period with code: %s to special cause it is linked to some accounting moves.') % (old_instance.code, ))
                else:
                    raise osv.except_osv(_('Warning !'), _('You can not modify the period with code: %s to normal cause it is linked to some accounting moves.') % (old_instance.code, ))
        return super(df_account_period, self).write(cr, uid, ids, vals, context=context)

df_account_period()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
