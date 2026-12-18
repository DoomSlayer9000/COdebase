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
    _inherit = 'account.common.partner.report'
    _description = 'Account Partner Invoice'
    
    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the
                                  view for account.partner.invoice model.

        @pararm view_id: Model View.

        @pararm view_type: Model Type View.

        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        res = super(df_account_partner_invoice, self).fields_view_get(cr, uid, view_id=view_id, view_type=view_type, context=context, toolbar=toolbar,submenu=False)

        for field in res['fields']:
            if field == 'partner_selection':
                if 'type_partner' in context:
                    if context.get('type_partner') == 'customer':
                        res['fields'][field]['selection'] = [('customer', _('Customer')), ('all_customer', _('All Customers'))]
                    
                    if context.get('type_partner') == 'supplier':
                        res['fields'][field]['selection'] = [('supplier', _('Supplier')), ('all_supplier', _('All Suppliers'))]
   
        return res

    _columns = {
        'period_length':fields.integer('Period Length (days)', required=True),
        'direction_selection': fields.selection([('past','Past'),
                                                 ('future','Future')],
                                                 'Analysis Direction', required=True),
        'journal_ids': fields.many2many('account.journal', 'account_partner_invoice_journal_rel', 'account_id', 'journal_id', 'Journals', required=True),
        'customer_id': fields.many2one('res.partner', 'Customer', ),
        'supplier_id': fields.many2one('res.partner', 'Supplier', ),
        'partner_selection': fields.selection([('customer','Customer'),
                                              ('supplier','Supplier'),
                                              ('all_customer','All Customers'),
                                              ('all_supplier','All Suppliers'),
                                              ('customer_supplier','Customers and suppliers')],
                                              "Partner's", required=True),
        'filter': fields.selection([('filter_no', 'No Filters'), ('filter_date', 'Date'), ('filter_period', 'Periods')], "Filter by", required=True),
        'period_from': fields.many2one('account.period', 'Start Period'),
        'period_to': fields.many2one('account.period', 'End Period'),
        'date_from': fields.date("Start Date"),
        'date_to': fields.date("End Date"),   
        'plan': fields.many2one('account.installer', 'Charts of Accounts'),
            
        #=======================================================================
        #'company_id': fields.many2one('res.company', 'Company', readonly=True),   
        # 'plan': fields.many2one('account.installer', 'Select Charts of Accounts'),
        # 'plan_text': fields.char("Plan", size=64),  
        #=======================================================================
    }
    _defaults = {
        'period_length': 30,
        'date_from': lambda *a: time.strftime('%Y-%m-%d'),
        'direction_selection': 'past',
    }

    def _print_report(self, cr, uid, ids, data, context=None):
        res = {}
        if context is None:
            context = {}

        data = self.pre_print_report(cr, uid, ids, data, context=context)
        data['form'].update(self.read(cr, uid, ids, ['period_length', 'direction_selection', 'partner_selection', 'customer_id', 'supplier_id'])[0])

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
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_invoice.df_account_partner_invoice',
            'datas': data
        }


df_account_partner_invoice()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
