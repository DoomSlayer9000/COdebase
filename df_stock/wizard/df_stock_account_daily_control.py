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
import time

class df_stock_account_daily_control(osv.osv_memory):
    _name = 'df_stock_account_daily_control'
    _description = 'Account Daily Control'
    _columns = {
        'date': fields.date('Date',required=True),
        'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
    }
    _defaults = {
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
                        _company_default_get(cr,uid,'res.users',context=c),
        'date': time.strftime('%Y-%m-%d')
    }

    def print_report(self, cr, uid, ids, context=None):
        """
        To get the date and print the report
        @return : return report
        """
        if context is None:
            context = {}
        datas = {'ids': context.get('active_ids', [])}
        res = self.read(cr, uid, ids, ['date','company_id'], context=context)
        res = res and res[0] or {}
        res['date'] = res['date']
        res['company_id'] = res['company_id']
        datas['form'] = res
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.stock.account.daily.control',
            'datas': datas,
       }
df_stock_account_daily_control()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

