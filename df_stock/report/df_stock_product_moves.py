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
from report import report_sxw
from osv import osv
import pooler
from tools.translate import _

class df_stock_product_moves(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_stock_product_moves, self).__init__(cr, uid, name, context=context)
        self.initial_date=False
        self.final_date=False        
        self.localcontext.update({
            'time': time,
            'get_initial_data': self._get_initial_data,
            'get_moves': self._get_moves,
            'get_final_data': self._get_final_data,
        })
    
    def _get_moves(self,product,form):
        self.initial_date = form['initial_date']
        self.final_date = form['final_date']
        
        pool = pooler.get_pool(self.cr.dbname)
        if self.initial_date and self.final_date:
            move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done'),('date','>=',self.initial_date),('date','<=',self.final_date)], context=self.localcontext)
        elif self.initial_date:
            move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done'),('date','>=',self.initial_date)], context=self.localcontext)
        elif self.final_date:
            move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done'),('date','<=',self.final_date)], context=self.localcontext)
        else:
            move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done')], context=self.localcontext)
            
        moves=pool.get('stock.move').browse(self.cr, self.uid,move_ids)
        return moves
    
    def _get_initial_data(self,product,form,context=None):
        self.initial_date = form['initial_date']        
        
        pool = pooler.get_pool(self.cr.dbname)
        product_obj=self.pool.get('product.product')
                
        user = self.pool.get('res.users').browse(self.cr, self.uid, self.uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang,'states': ['done'],'what': ['in','out']})
                 
        if self.initial_date:
            context.update({'from_date': self.initial_date})
            
        availability=product_obj.get_product_available(self.cr, self.uid, [product.id], context=context)
        product_qty_available=availability[product.id]

        product_standard_price=product.price_get('standard_price', context=context)[product.id]
            
        return [{'existence':product_qty_available, 'amount': (product_standard_price*product_qty_available)}]
        
    def _get_final_data(self,product,form,context=None):
        self.final_date = form['final_date']
        
        pool = pooler.get_pool(self.cr.dbname)
        product_obj=self.pool.get('product.product')
                
        user = self.pool.get('res.users').browse(self.cr, self.uid, self.uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang,'states': ['done'],'what': ['in','out']})
         
        if self.final_date:
            self.final_date+=' 23:59:59'
            context.update({'to_date': self.final_date})
            
        availability=product_obj.get_product_available(self.cr, self.uid, [product.id], context=context)
        product_qty_available=availability[product.id]

        product_standard_price=product.price_get('standard_price', context=context)[product.id]
        
        return [{'existence':product_qty_available, 'amount': (product_qty_available*product_standard_price)}]


report_sxw.report_sxw('report.df.stock.product.moves','product.product','df_suite/df_stock/report/df_stock_product_moves.rml',parser=df_stock_product_moves)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

