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

class df_stock_active_product_moves(report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context):
        super(df_stock_active_product_moves, self).__init__(cr, uid, name, context=context)
        self.initial_date=False
        self.final_date=False
        self.product_ids=False
        self.stock_account_ids=False
        self.localcontext.update({
            'time': time,
            'get_full_data': self._get_full_data            
        })
    
    def _get_full_data(self,form,context=None):
        data=[]
        self.initial_date = form['initial_date']
        self.final_date = form['final_date']
        self.product_ids = form['product_ids']
        self.stock_account_ids = form['stock_account_ids']
        
        pool = pooler.get_pool(self.cr.dbname)
        product_obj=self.pool.get('product.product')
        
        user = self.pool.get('res.users').browse(self.cr, self.uid, self.uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang,'states': ['done'],'what': ['in','out']})
                    
        if self.product_ids:
            product_ids=product_obj.search(self.cr,self.uid,[('type',"=","product"),('id','in',self.product_ids)])
        else:
            product_ids=product_obj.search(self.cr,self.uid,[('type',"=","product")])
            
        products=product_obj.browse(self.cr,self.uid,product_ids)
        
        if self.final_date:
            self.final_date_time=self.final_date+' 23:59:59'
        else:
            self.final_date_time=False
                            
        for product in products:
            if self.initial_date and self.final_date:
                move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done'),('date','>=',self.initial_date),('date','<=',self.final_date_time)], order="date ASC",context=context)
            elif self.initial_date:
                move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done'),('date','>=',self.initial_date)],order="date ASC", context=context)
            elif self.final_date:
                move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done'),('date','<=',self.final_date_time)],order="date ASC", context=context)
            else:
                move_ids= pool.get('stock.move').search(self.cr, self.uid, [('product_id','=',product.id),('state','=','done')],order="date ASC", context=context)
            
            moves=pool.get('stock.move').browse(self.cr, self.uid,move_ids)
            #existencia inicial
            if self.initial_date:
                context.update({'from_date': self.initial_date})
                availability=product_obj.get_product_available(self.cr, self.uid, [product.id], context=context)
                product_qty_available=availability[product.id]

                product_standard_price=product.price_get('standard_price', context=context)[product.id]
                
                ie=product_qty_available
                ia=product_standard_price*ie
            else:
                ie=0
                ia=0
            #existencia final
            if self.final_date_time:
                context.update({'from_date': False,'to_date':self.final_date_time})
            else:
                context.update({'from_date': False,'to_date':False})
                
            availability=product_obj.get_product_available(self.cr, self.uid, [product.id], context=context)
            product_qty_available=availability[product.id]

            product_standard_price=product.price_get('standard_price', context=context)[product.id]
            
            fe=product_qty_available
            fa=product_standard_price*fe
                
            if moves or ie or ia or fe or fa or self.product_ids:
                data.append({'product':product,'moves':moves,'initial_existence':ie, 'initial_amount':ia,'final_existence':fe,'final_amount':fa})
            
        return data
    
report_sxw.report_sxw('report.df.stock.active.product.moves','product.product','df_suite/df_stock/report/df_stock_active_product_moves.rml',parser=df_stock_active_product_moves)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
