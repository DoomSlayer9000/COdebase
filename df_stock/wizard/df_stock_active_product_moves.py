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

class df_stock_active_product_moves(osv.osv_memory):
    _name = 'df_stock_active_product_moves'
    _description = 'Active Products Stock Moves'
    
    def _first_day(self,cr,uid,context):
        month=time.strftime('%M')
        year=time.strftime('%Y')
        return time.mktime((0,0,0, int(month),1,int(year),0,0,0))
    
    _columns = {
        'initial_date': fields.date('Initial Date'),
        'final_date': fields.date('Final Date'),
        'product_ids': fields.many2many('product.product', 'df_stock_active_product_moves_product_rel','df_stock_active_product_moves_id','product_id', 'Product'),
        'stock_account_ids': fields.many2many('account.account', 'df_stock_active_product_moves_account_rel','df_stock_active_product_moves_id','account_id', 'Account')
    }
    _defaults = {
        
    }

    def print_report(self, cr, uid, ids, context=None):
        """
        To get the date and print the report
        @return : return report
        """
        if context is None:
            context = {}
        datas = {'ids': context.get('active_ids', [])}
        res = self.read(cr, uid, ids, ['initial_date','final_date','product_ids','stock_account_ids'], context=context)
        res = res and res[0] or {}
        res['initial_date'] = res['initial_date']
        res['final_date'] = res['final_date']
        res['product_ids'] = res['product_ids']
        res['stock_account_ids'] = res['stock_account_ids']
        datas['form'] = res
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.stock.active.product.moves',
            'datas': datas,
       }
df_stock_active_product_moves()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

