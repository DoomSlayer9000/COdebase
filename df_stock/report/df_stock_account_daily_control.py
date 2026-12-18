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

class df_stock_account_daily_control(report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context):
        super(df_stock_account_daily_control, self).__init__(cr, uid, name, context=context)
        self.date=False
        self.company_id=False
        self.localcontext.update({
            'time': time,
            'get_full_data': self._get_full_data            
        })
    
    def _get_full_data(self,form):
        data=[]
        self.date = form['date']
        self.initial_date=self.date+' 00:00:00'
        self.final_date=self.date+' 23:59:59'
        self.company_id = form['company_id']
        
        pool = pooler.get_pool(self.cr.dbname)
        picking_ids=self.pool.get('stock.picking').search(self.cr,self.uid,[('company_id',"=",self.company_id[0]),('date_done',">=",self.initial_date),('date_done',"<=",self.final_date)])
        pickings=self.pool.get('stock.picking').browse(self.cr,self.uid,picking_ids)
        
        stock_accounts=[]
        for picking in pickings:
            if picking.move_type_id.type=='in':
                if picking.account_move_id:
                    for line in picking.account_move_id.line_id:
                        if line.debit != 0:
                            account_id=line.account_id.id
                            found=False
                            for sa in stock_accounts:
                                if sa==account_id:
                                    found=True
                                    break
                            if not found:
                                stock_accounts.append(account_id)
            
            elif picking.move_type_id.type=='out':
                if picking.account_move_id:
                    for line in picking.account_move_id.line_id:
                        if line.credit != 0:
                            account_id=line.account_id.id
                            found=False
                            for sa in stock_accounts:
                                if sa==account_id:
                                    found=True
                                    break
                            if not found:
                                stock_accounts.append(account_id)
             
        for stock_account in self.pool.get('account.account').browse(self.cr,self.uid,stock_accounts):
            moves=[]
            account_move_line_ids=self.pool.get('account.move.line').search(self.cr,self.uid,[('account_id','=',stock_account.id),('date','=',self.date)],order="id")
            for aml in self.pool.get('account.move.line').browse(self.cr,self.uid,account_move_line_ids):
                if aml.move_id.module=='df_stock':
                    moves.append(aml)
                    
            ib=stock_account.initial_balance_at(self.date)
            fb=stock_account.final_balance_at(self.date)
            
            data.append({'account':stock_account,'moves':moves,'initial_balance':ib,'final_balance':fb})               
                     
        return data
    
report_sxw.report_sxw('report.df.stock.account.daily.control','product.product','df_suite/df_stock/report/df_stock_account_daily_control.rml',parser=df_stock_account_daily_control)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
