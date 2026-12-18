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
import datetime
from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import tools
import re


class df_account_analytic_account(osv.osv):
    """
    Class purpose:
        - Solution accounting class accounts analytic of the Company Desoft,
          by extension class that inherits from the class of original bills 
          OpenERP.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of analytic account.

    Inherited model:
        - account.analytic.account

    Model Fields:
        - parent_id: { type: (many2one), help: (Parent of the analytic account) }

    Related Views:
        - df_account_analytic_form_view_inherit: {type : (form), inherit_id : (account.view_account_analytic_account_form), redefinition_type: (attributes) }

    """
    _name = 'account.analytic.account'
    _inherit = 'account.analytic.account'
    _description = "Desoft account solution for Cuba companies"

    _columns = {
        'parent_id': fields.many2one('account.analytic.account',
                                     'Parent Analytic Account',
                                     domain=[('type', '=', 'view')],
                                     select=2),
        }

    def onchange_date(self, cr, uid, ids, date_start, date, context=None):
        '''
        Function onchange_date: Function that controls the date end
                                change to create accounts.

        @param date_start: date start,
                type: unicode
        @param date: date end,
               type: boolean
        @return: Returns a dict that contains definition for nature field.
                type: dict
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        res = {}
        res['value'] = {}
        if  date_start and not date:
            return res
        if  date_start and date:
            date_i = datetime.datetime.strptime(date_start, '%Y-%m-%d')
            date_f = datetime.datetime.strptime(date, '%Y-%m-%d')
            if date_f >= date_i:
                pass
            else:
                warning = {
                   'title': _('Error'),
                   'message': _("The date end is invalid, "
                   "the date end must greater than start date. "
                   "Please try again")
                }
                res['value']['date'] = None
                res['warning'] = warning
                return res
        if  not date_start and date:
            return res
        return res

df_account_analytic_account()
