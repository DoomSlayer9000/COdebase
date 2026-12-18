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
import time

class df_account_financial_accounting_report_wizard(osv.osv_memory):
    _name = "df_account.financial.accounting.report"
    _inherit = "df_account.financial.accounting.report"
    _description = "Accounting Report"
    

    _columns = {
        'enable_plan': fields.boolean('Enable Plan Column'),
    }

    def _get_fiscalyear(self, cr, uid, context=None):
        fiscalyears = self.pool.get('account.fiscalyear').search(cr, uid, [] )
        return fiscalyears and fiscalyears[0] or False
     
     
    _defaults = {
            'fiscalyear_id': _get_fiscalyear,
    }    
    
    def _print_report(self, cr, uid, ids, data, context=None):
        data['form'].update(self.read(cr, uid, ids, ['date_from_cmp',
                         'debit_credit', 'date_to_cmp', 'fiscalyear_id_cmp',
                         'period_from_cmp', 'period_to_cmp',  'filter_cmp',
                         'account_report_id', 'enable_filter', 'label_filter', 'enable_plan'],
                          context=context)[0])
        return {

            'type': 'ir.actions.report.xml',
            'report_name': 'df_account_financial_accounting_bp_report',
            'datas': data,
        }

df_account_financial_accounting_report_wizard()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
