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
import decimal_precision as dp
import tools
import re
import time
import datetime
from dateutil.relativedelta import relativedelta


class df_account_fiscalyear(osv.osv):

    """
    Class purpose:
        - Desoft solution to extends functionalities of account fiscal year solution.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of account fiscal year solution.

    Inherited model:
        - account.fiscalyear

    Model Fields:
        - periods_flag: { type: (function), help: (Used to add readonly attribute to date_start field) }
        
        - fiscalyear_close_flag: { type: (selection), help: (Fiscalyear Close Flag) }

    Restrictions:
        - _check_year_: To check if the init_year and end_year of the fiscalyear are invalid (init_year < 1900 or end_year < 1900).

    Related Views:
        - df.view_account.fiscalyear.form.innherit: {type : (form), inherit_id : (account.view_account_fiscalyear_form), redefinition_type: (add, update, replace) }

    """

    _name = "account.fiscalyear"
    _inherit = 'account.fiscalyear'
    _description = "Fiscal Year"
    _order = "date_start"

    def _get_periods_flag_value(self, cr, uid, ids, name, args, context=None):
        """
        This method is used to add readonly attribute to date_start field.

        :returns: dictionary with updated value to each period.
        """
        res = {}
        f_obj = self.browse(cr, uid, ids, context=context)[0]
        if f_obj.period_ids:
            res[ids[0]] = True
        else:
            res[ids[0]] = False

        return res

    _columns = {
        'periods_flag': fields.function(_get_periods_flag_value,
                                        string='periods flag',
                                        type='boolean'),
        'fiscalyear_close_flag': fields.selection([('1', 'Nominal Method'),
                                                   ('2', 'Adjusts Method'),
                                                   ('3', 'Real Method')], 
                                                  'Fiscalyear Close Flag',
                                                  required=False),
               }
    
    _defaults = {
                 'fiscalyear_close_flag': None,
    }

    def _check_year_(self, cr, uid, ids, context=None):
        """
        This method is used to check if the init_year and end_year of the fiscalyear are invalid (init_year < 1900 or end_year < 1900).

        :returns: boolean.
        """
        obj_fy = self.browse(cr, uid, ids[0], context=context)
        init_year = obj_fy.date_start.split('-')
        end_year = obj_fy.date_stop.split('-')
        if init_year[0] < '1900' and end_year[0] < '1900':
            return False
        return True

    _constraints = [
        (_check_year_, 'In order to create periods for this fiscalyear the year of it should be older than 1900 or equal.', ['date_start','date_stop'])
    ]

    def create_period(self, cr, uid, ids, context=None, interval=1):
        """
        This method is used to create period(s).

        :returns: dictionary with updated value to each period.
        """
        counter = 1
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        period_obj = self.pool.get('account.period')
        f_obj = self.browse(cr, uid, ids, context=context)
        higger_date = None
        states = {'draft': 'draft', 'done': 'done'}
        date_month_now = datetime.datetime.now().strftime('%m')

        for fy in f_obj:
            init_year = fy.date_start.split('-')
            end_year = fy.date_stop.split('-')
            if init_year[0] >= '1900' and end_year[0] >= '1900':
                periods = fy.period_ids
                if periods:
                    for obj in periods:
                        if higger_date == None:
                            higger_date = obj.date_stop
                        else:
                            if higger_date < obj.date_stop:
                                higger_date = obj.date_stop
                    ds = datetime.datetime.strptime(higger_date, '%Y-%m-%d') \
                                                    + datetime.timedelta(days=1)
                    while ds.strftime('%Y-%m-%d') < fy.date_stop:
                        de = ds + relativedelta(months=interval, days=-1)

                        if de.strftime('%Y-%m-%d') > fy.date_stop:
                            de = datetime.datetime.\
                                                strptime(fy.date_stop, '%Y-%m-%d')
                        period_obj.create(cr, uid, {
                            'name': ds.strftime('%m/%Y'),
                            'code': ds.strftime('%m/%Y'),
                            'date_start': ds.strftime('%Y-%m-%d'),
                            'date_stop': de.strftime('%Y-%m-%d'),
                            'fiscalyear_id': fy.id,
                        }, context)
                        ds = ds + relativedelta(months=interval)
                        counter = counter + 1
                else:
                    company_id = self.pool.get('res.users').browse(cr, uid, uid, context).company_id.id
                    init_period_id = period_obj.search(cr, uid, [('initial', '=', True),('company_id','=',company_id)])
                    if not init_period_id:
                        ds = datetime.datetime.strptime(fy.date_start, '%Y-%m-%d')
                        period_obj.create(cr, uid, {
                        'name':  "%s %s" % (_('Initial Period'), ds.strftime('%Y')),
                        'code': ds.strftime('0*/%Y'),
                        'date_start': ds,
                        'date_stop': ds,
                        'initial': True,
                        'fiscalyear_id': fy.id,
                        'state': states.get('draft'),
                        }, context)

                    ds = datetime.datetime.strptime(fy.date_start, '%Y-%m-%d')
                    period_obj.create(cr, uid, {
                    'name':  "%s %s" % (_('Opening Period'), ds.strftime('%Y')),
                    'code': ds.strftime('00/%Y'),
                    'date_start': ds,
                    'date_stop': ds,
                    'special': True,
                    'fiscalyear_id': fy.id,
                    'state': states.get('done'),
                    }, context)
                    flag_aux = True
                    while ds.strftime('%Y-%m-%d') < fy.date_stop:
                        de = ds + relativedelta(months=interval, days=-1)

                        if de.strftime('%Y-%m-%d') > fy.date_stop:
                            de = datetime.datetime.\
                                            strptime(fy.date_stop, '%Y-%m-%d')
                        # if date_month_now == ds.strftime('%m') or \
                        #         date_month_now == de.strftime('%m'):
                        #     period_obj.create(cr, uid, {
                        #         'name': ds.strftime('%m/%Y'),
                        #         'code': ds.strftime('%m/%Y'),
                        #         'date_start': ds.strftime('%Y-%m-%d'),
                        #         'date_stop': de.strftime('%Y-%m-%d'),
                        #         'fiscalyear_id': fy.id,
                        #         'state': states.get('draft'),
                        #     }, context)
                        #     ds = ds + relativedelta(months=interval)
                        #     counter = counter + 1
                        # else:
                        if flag_aux:
                            dsa = ds + relativedelta(days=1)
                            flag_aux = False
                            period_obj.create(cr, uid, {
                                'name': dsa.strftime('%m/%Y'),
                                'code': dsa.strftime('%m/%Y'),
                                'date_start': dsa.strftime('%Y-%m-%d'),
                                'date_stop': de.strftime('%Y-%m-%d'),
                                'fiscalyear_id': fy.id,
                                'state': states.get('done'),
                            }, context)
                        else:
                            period_obj.create(cr, uid, {
                                'name': ds.strftime('%m/%Y'),
                                'code': ds.strftime('%m/%Y'),
                                'date_start': ds.strftime('%Y-%m-%d'),
                                'date_stop': de.strftime('%Y-%m-%d'),
                                'fiscalyear_id': fy.id,
                                'state': states.get('done'),
                            }, context)
                        ds = ds + relativedelta(months=interval)
                        counter = counter + 1

                    var = str(counter) if len(str(counter)) >= 2 \
                                                            else '0' + str(counter)
                    period_obj.create(cr, uid, {
                        'name':  "%s %s" % (_('Close period for nominal'\
                                              ' accounts'), de.strftime('%Y')),
                        'code': de.strftime(var + '/%Y'),
                        'date_start': de,
                        'date_stop': de,
                        'special': True,
                        'fiscalyear_id': fy.id,
                        'state': states.get('done'),
                    }, context)

                    counter = counter + 1
                    var = str(counter) if len(str(counter)) >= 2 \
                                                            else '0' + str(counter)
                    period_obj.create(cr, uid, {
                        'name':  "%s %s" % (_('Close period for adjustment of '\
                                              'real accounts'), de.strftime('%Y')),
                        'code': de.strftime(var + '/%Y'),
                        'date_start': de,
                        'date_stop': de,
                        'special': True,
                        'fiscalyear_id': fy.id,
                        'state': states.get('done'),
                    }, context)

                    counter = counter + 1
                    var = str(counter) if len(str(counter)) >= 2 \
                                                            else '0' + str(counter)
                    de = datetime.datetime.strptime(fy.date_stop, '%Y-%m-%d')
                    period_obj.create(cr, uid, {
                        'name':  "%s %s" % (_('Close Period'), de.strftime('%Y')),
                        'code': de.strftime(var + '/%Y'),
                        'date_start': de,
                        'date_stop': de,
                        'special': True,
                        'fiscalyear_id': fy.id,
                        'state': states.get('done'),
                    }, context)
            else:
                raise osv.except_osv(_('Error !'),_('In order to create periods for this fiscalyear the year of it should be older than 1900 or equal.'))

        return True
    
    def name_search(self, cr, user, name, args=None, operator='ilike', context=None, limit=100):

        if context.get('report_wizard', False):
            if not args:
                args = []
            ids = self.search(cr, user, args, context=context, limit=limit)
            return self.name_get(cr, user, ids, context=context)
        else:
            return super(df_account_fiscalyear,self).name_search(cr, user, name, args=args, operator=operator, context=context, limit=limit)
 
    def name_get(self, cr, uid, ids, context=None):
        if context.get('report_wizard',False):
            if not ids:
                return []
            reads = self.read(cr, uid, ids, ['name'], context=context)
            res = []
            for record in reads:
                name = record['name']
                res.append((record['id'], name))
            return res
        else:
            return super(df_account_fiscalyear,self).name_get(cr, uid, ids, context=context)

    def create(self, cr, uid, vals, context=None):
        """
        Function create: We override the create function in account.fiscalyear model.

        @param vals: the current values for all fields to save,
        
        @return: Returns the function 'create' with the new values​​.
        """
        company_id = self.pool.get('res.users').browse(cr, uid, uid, context).company_id.id
        fy_per_company = self.search(cr, uid, [('company_id', '=',company_id)])
        if len(fy_per_company) < 2:
            return super(df_account_fiscalyear, self).create(cr, uid, vals, context)
        else:
            raise osv.except_osv(_('Warning !'),
                        _("You can not create more that 2 fiscal years per company."))

df_account_fiscalyear()
