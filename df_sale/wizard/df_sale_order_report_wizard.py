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

class df_sale_order_report(osv.osv_memory):
    """
    This wizard will provide a report of Sale Order
    """
    _name = 'sale.order.report'
#    _inherit = 'account.partner.invoice.gral'
    _description = 'Sale Order Report'
    
    
    _columns = {
        'partner_selection': fields.selection([('customer','Customer'),
                                              ('all_customer','All Customers')],
                                              "Partner's", required=True),
        'date_from': fields.date("Start Date"),
        'date_to': fields.date("End Date"),   
        'customer_id': fields.many2one('res.partner', 'Customer', ),
        'filter': fields.selection([('filter_no', 'No Filters'), ('filter_date', 'Date')], "Filter by", required=True),
        'state': fields.selection([
            ('manual', 'To Invoice'),
            ('progress', 'In Progress'),
            ('done', 'Done')],
            'State', select=True)
    }
    
    def print_report(self, cr, uid, ids, context=None):  
        data = {}    
        data['partner_selection'] = context['partner_selection']
        data['date_from'] = context['date_from']
        data['date_to'] = context['date_to']
        data['customer_id'] = context['customer_id']
        data['filter'] = context['filter']
        data['state'] = context['state']
        data['uids']=uid
        return self.check_report(cr, uid, ids, data, context=context)
     
    def check_report(self, cr, uid, ids, data, context=None):
        return {'type': 'ir.actions.report.xml',
                'report_name': 'df_sale_report',
                'datas': data}
    
#    def _print_report(self, cr, uid, ids, data, context=None):
#        res = {}
#        if context is None:
#            context = {}
#
##        data = self.pre_print_report(cr, uid, ids, data, context=context)
#        data['form'].update(self.read(cr, uid, ids, ['partner_selection', 'customer_id'])[0])
##
##        period_length = data['form']['period_length']
##        if period_length<=0:
##            raise osv.except_osv(_('UserError'), _('You must enter a period length that cannot be 0 or below !'))
##        if not data['form']['date_from']:
##            raise osv.except_osv(_('UserError'), _('Enter a Start date !'))
#        if data['form']['date_from']:
#            start = datetime.strptime(data['form']['date_from'], "%Y-%m-%d")
#
##        if data['form']['direction_selection'] == 'past':
##            for i in range(5)[::-1]:
##                stop = start - relativedelta(days=period_length)
##                res[str(i)] = {
##                    'name': (i!=0 and (str((5-(i+1)) * period_length) + '-' + str((5-i) * period_length)) or ('+'+str(4 * period_length))),
##                    'stop': start.strftime('%Y-%m-%d'),
##                    'start': (i!=0 and stop.strftime('%Y-%m-%d') or False),
##                }
##                start = stop - relativedelta(days=1)
##        else:
##            for i in range(5):
##                stop = start + relativedelta(days=period_length)
##                res[str(5-(i+1))] = {
##                    'name': (i!=4 and str((i) * period_length)+'-' + str((i+1) * period_length) or ('+'+str(4 * period_length))),
##                    'start': start.strftime('%Y-%m-%d'),
##                    'stop': (i!=4 and stop.strftime('%Y-%m-%d') or False),
##                }
##                start = stop + relativedelta(days=1)
#        
#               
#        data['form'].update(res)
##        if data.get('form',False):
##            data['ids'] = [data['form'].get('chart_account_id',False)]
#        
#        
##        fiscal_year_obj = data['form']['fiscalyear_id']
##        result = self.pool.get('account.fiscalyear').read(cr, uid,fiscal_year_obj,['name', 'company_id'],context)
##        data['fiscal_year_name'] = result['name']
##        data['plan_name'] = result['company_id'][1]
#        
#        return {
#            'type': 'ir.actions.report.xml',
#            'report_name': 'df_contratacion_desofthab.df_sale_order_report',
#            'datas': data
#        }
#        
#    def check_report(self, cr, uid, ids, context=None):
#        if context is None:
#            context = {}
#        data = {}
#        data['ids'] = context.get('active_ids', [])
#        data['model'] = context.get('active_model', 'ir.ui.menu')
#        data['form'] = self.read(cr, uid, ids, ['date_from',  'date_to', 'filter',  'target_move'], context=context)[0]
##        for field in ['fiscalyear_id', 'chart_account_id', 'period_from', 'period_to']:
##            if isinstance(data['form'][field], tuple):
##                data['form'][field] = data['form'][field][0]
##        used_context = self._build_contexts(cr, uid, ids, data, context=context)
##        data['form']['periods'] = used_context.get('periods', False) and used_context['periods'] or []
##        data['form']['used_context'] = used_context
#        return self._print_report(cr, uid, ids, data, context=context)

df_sale_order_report()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
