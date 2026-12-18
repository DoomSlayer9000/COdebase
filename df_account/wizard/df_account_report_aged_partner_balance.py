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

import time
from datetime import datetime
from dateutil.relativedelta import relativedelta
from osv import osv, fields
from tools.translate import _

class df_account_report_aged_partner_balance(osv.osv_memory):
    """
    Class purpose:
        - Solution accounting class "account.aged.trial.balance" to filter 
          and configure the Desoft Account Aged Trial balance Report options.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to add functionalities to Account Aged Trial balance Report class (account.aged.trial.balance).

    Inherited model:
        - account.aged.trial.balance

    Model Fields:
        - partner_ids: { type: (many2many), help: (List of partners id to show its Aged Trial Balance) }
    
    Related Views: "df_account_aged_balance_view"

    """
    _inherit = 'account.aged.trial.balance'
    _name = 'account.aged.trial.balance'
    _description = 'Account Aged Trial balance Report'

    _columns = {
         'partner_ids': fields.many2many('res.partner',
                            'df_account_report_partner_aged_res_partner_rel',
                            'partner_aged_id', 'res_partner_id', 'Partners',
                            required=True),        
    }
    _defaults = {
       
    }

    def _print_report(self, cr, uid, ids, data, context=None):
        '''
        Function _print_report: Returns a dictionary to print a PDF report.
        @param data: the form arguments from view like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a dictionary.
                type: dictionary
        ''' 
        res = {}
        if context is None:
            context = {}

        data = self.pre_print_report(cr, uid, ids, data, context=context)
        data['form'].update(self.read(cr, uid, ids, ['period_length', 'direction_selection', 'partner_ids'])[0])

        period_length = data['form']['period_length']
        if period_length<=0:
            raise osv.except_osv(_('UserError'), _('You must enter a period length that cannot be 0 or below !'))
        if not data['form']['date_from']:
            raise osv.except_osv(_('UserError'), _('Enter a Start date !'))

        start = datetime.strptime(data['form']['date_from'], "%Y-%m-%d")

        if data['form']['direction_selection'] == 'past':
            for i in range(5)[::-1]:
                stop = start - relativedelta(days=period_length)
                res[str(i)] = {
                    'name': (i!=0 and (str((5-(i+1)) * period_length) + '-' + str((5-i) * period_length)) or ('+'+str(4 * period_length))),
                    'stop': start.strftime('%Y-%m-%d'),
                    'start': (i!=0 and stop.strftime('%Y-%m-%d') or False),
                }
                start = stop - relativedelta(days=1)
        else:
            for i in range(5):
                stop = start + relativedelta(days=period_length)
                res[str(5-(i+1))] = {
                    'name': (i!=4 and str((i) * period_length)+'-' + str((i+1) * period_length) or ('+'+str(4 * period_length))),
                    'start': start.strftime('%Y-%m-%d'),
                    'stop': (i!=4 and stop.strftime('%Y-%m-%d') or False),
                }
                start = stop + relativedelta(days=1)
        data['form'].update(res)
        if data.get('form',False):
            data['ids']=[data['form'].get('chart_account_id',False)]
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_account_aged_partner_balance',
            'datas': data
        }

df_account_report_aged_partner_balance()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
