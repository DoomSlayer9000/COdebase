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
from operator import itemgetter
from tools.translate import _

class df_account_partner_invoice(osv.osv_memory):
    """
    This wizard will provide the partner invoice report by periods, between any two dates.
    """
    _name = 'account.partner.invoice'
    _inherit = 'account.partner.invoice'
    _description = 'Account Partner Invoice'

    def _get_out_asset_invoice(self, cr, uid, context=None):
        if context.get('type', False):
            if context['type'] == 'out_asset_invoice':
                return True
        return False

    _columns = {
        'out_asset_invoice':fields.boolean('Out Asset Invoice'),
    }

    _defaults = {
        'out_asset_invoice': _get_out_asset_invoice,
    }

    def _print_report(self, cr, uid, ids, data, context=None):
        res = {}
        if context is None:
            context = {}

        data = self.pre_print_report(cr, uid, ids, data, context=context)
        data['form'].update(self.read(cr, uid, ids, ['period_length', 'direction_selection', 'partner_selection', 'customer_id', 'supplier_id','out_asset_invoice'])[0])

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
            data['ids'] = [data['form'].get('chart_account_id',False)]
        
        
        fiscal_year_obj = data['form']['fiscalyear_id']
        result = self.pool.get('account.fiscalyear').read(cr, uid,fiscal_year_obj,['name', 'company_id'],context)
        data['fiscal_year_name'] = result['name']
        data['plan_name'] = result['company_id'][1]
        if data['form']['out_asset_invoice'] == False:
            del(data['form']['out_asset_invoice'])
        if context.get('type', False):
            if context.get('type', False) == 'out_asset_invoice':
                del(context['type'])
                return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'df_asset_invoice.df_account_partner_asset_invoice',
                    'datas': data
                }
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_invoice.df_account_partner_invoice',
            'datas': data
        }


df_account_partner_invoice()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
