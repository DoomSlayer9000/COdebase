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

import tools
from osv import fields,osv
import time
from decimal_precision import decimal_precision as dp
from report import report_sxw
from tools.translate import _

class df_stock_slow_move_report_config(osv.osv):
    _name = "df.stock.slow.move.report.config"
    _description = "Slow Moves Report Configuration"
    _columns = {
        'name':fields.char('Name', size=128, required=True),
        'company_id':fields.many2one('res.company', 'Company', required=True),
        'warehouse_id':fields.many2one('stock.warehouse', 'Warehouse', required=False),
        'ignore_category_ids':fields.many2many('product.category',
                             'df_stock_slow_move_report_config_product_category_rel',
                             'config_id', 'product_category_id', 'Ignore Categories'),
        'ignore_move_type_ids':fields.many2many('df.stock.move.type',
                             'df_stock_slow_move_report_config_move_type_rel',
                             'config_id', 'move_type_id', 'Ignore Move Types'),
        'days_without_moves':fields.integer('Days Without Moves', required=True),
        'active':fields.boolean('Active'),
    }
    _defaults = {
        'company_id':lambda s,cr,uid,c: s.pool.get('res.company').\
            _company_default_get(cr, uid, 'df.stock.slow.move.report.config', context=c),
        'active':True
    }
    
    def _check_company_not_warehouse(self, cr, uid, ids, context=None):
        for config in self.browse(cr, uid, ids, context=context):
            if not config.active:
                return True
            if not config.warehouse_id:
                if self.search(cr, uid, [('company_id','=',config.company_id.id),('warehouse_id','=',False),('id','!=',config.id),('active','=',True)], context=context):
                    return False
        return True
    
    def _check_company_warehouse(self, cr, uid, ids, context=None):
        for config in self.browse(cr, uid, ids, context=context):
            if not config.active:
                return True
            if config.warehouse_id:
                if self.search(cr, uid, [('company_id','=',config.company_id.id),('warehouse_id','=',config.warehouse_id.id),('id','!=',config.id),('active','=',True)], context=context):
                    return False
        return True
    
    _constraints = [
        (_check_company_not_warehouse,
            'Only one active general configuration is allowed per company!',
            ['company_id','warehouse_id','active']),
        (_check_company_warehouse,
            'Only one active configuration is allowed per company and warehouse!',
            ['company_id','warehouse_id','active'])
    ]
    
df_stock_slow_move_report_config()


class df_stock_slow_move_report_line(osv.osv_memory):
    _name = "df.stock.slow.move.report.line"
    _description = "Slow Moves Statistics Line"
    _columns = {
        'report_id':fields.many2one('df.stock.slow.move.report', 'Report'),
        'product_id':fields.many2one('product.product', 'Product', readonly=True),
        'warehouse_id':fields.many2one('stock.warehouse', 'Warehouse', readonly=True),
        'last_move_date':fields.date('Last Move Date', readonly=True),
        'days_without_moves':fields.integer('Elapsed Days', readonly=True)
    } 
df_stock_slow_move_report_line()
    
class df_stock_slow_move_report(osv.osv_memory):
    _name = "df.stock.slow.move.report"
    _description = "Slow Moves Statistics"
    _columns = {
        'line_ids':fields.one2many('df.stock.slow.move.report.line',
                                   'report_id',
                                   'Slow Moves Products')
    }
    
    def _build_lines(self,cr,uid,context):
        line_ids=[]
        product_ids=self.pool.get('product.product').search(cr,uid,[('type','=','product')])
        
        for product in self.pool.get('product.product').browse(cr,uid,product_ids,context):
            general_config_ids=self.pool.get('df.stock.slow.move.report.config').search(cr,uid,[('company_id','=',product.company_id.id),('warehouse_id','=',False)])
            particular_config_ids=self.pool.get('df.stock.slow.move.report.config').search(cr,uid,[('company_id','=',product.company_id.id),('warehouse_id','=',product.store_warehouse_id.id)])
            
            general_config=self.pool.get('df.stock.slow.move.report.config').browse(cr,uid,general_config_ids)
            particular_config=self.pool.get('df.stock.slow.move.report.config').browse(cr,uid,particular_config_ids)
            
            if particular_config:
                particular_config=particular_config[0]
                
                if product.product_tmpl_id.categ_id not in particular_config.ignore_category_ids:
                    ignore_move_type_ids=""
                    for mt in particular_config.ignore_move_type_ids:
                        if ignore_move_type_ids:
                            ignore_move_type_ids+=","+str(mt.id)
                        else:
                            ignore_move_type_ids=str(mt.id)
                    if ignore_move_type_ids:
                        cr.execute("select sm.date from stock_move as sm, stock_picking as sp where sm.product_id = "+str(product.id)+" and sp.move_type_id not in ("+ignore_move_type_ids+") and sm.picking_id=sp.id order by sm.date DESC limit 1")
                    else:
                        cr.execute("select sm.date from stock_move as sm where sm.product_id = "+str(product.id)+" order by sm.date DESC limit 1")
                    
                    date=cr.fetchone()
                    if date:
                        date_f=time.strptime(date[0], "%Y-%m-%d %H:%M:%S")
                        days=round((time.time()-time.mktime(date_f))/86400)
                        if days>=particular_config.days_without_moves and product.qty_available:
                            line_ids.append(
                                            {
                                             'report_id':False,
                                             'product_id':product.id,
                                             'warehouse_id':product.store_warehouse_id.id,
                                             'last_move_date':date[0],
                                             'days_without_moves':days,
                                            })
            elif general_config:
                general_config=general_config[0]
                
                if product.product_tmpl_id.categ_id not in general_config.ignore_category_ids:
                    ignore_move_type_ids=""
                    for mt in general_config.ignore_move_type_ids:
                        if ignore_move_type_ids:
                            ignore_move_type_ids+=","+str(mt.id)
                        else:
                            ignore_move_type_ids=str(mt.id)
                    if ignore_move_type_ids:
                        cr.execute("select sm.date from stock_move as sm, stock_picking as sp where sm.product_id = "+str(product.id)+" and sp.move_type_id not in ("+ignore_move_type_ids+") and sm.picking_id=sp.id order by sm.date DESC limit 1")
                    else:
                        cr.execute("select sm.date from stock_move as sm where sm.product_id = "+str(product.id)+" order by sm.date DESC limit 1")
                    
                    date=cr.fetchone()
                    if date:
                        date_f=time.strptime(date[0], "%Y-%m-%d %H:%M:%S")
                        days=round((time.time()-time.mktime(date_f))/86400)
                        if days>=general_config.days_without_moves:
                            line_ids.append(
                                            {
                                             'report_id':False,
                                             'product_id':product.id,
                                             'warehouse_id':product.store_warehouse_id.id,
                                             'last_move_date':date[0],
                                             'days_without_moves':days,
                                            })
            else:
                raise osv.except_osv(_("Error!"),_('There is not a valid setting to calculate if product %s'\
                            ' is an slow move inventory.') \
                                %product.name_get()[0][1])
        return line_ids
    
    _defaults={
               'line_ids':_build_lines
    }
    
df_stock_slow_move_report()


class df_stock_slow_move(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_stock_slow_move, self).__init__(cr, uid, name,
                                                 context=context)
        self.localcontext.update({
            'time': time,
        })
report_sxw.report_sxw(
    'report.df.stock.slow.move',
    'df.stock.slow.move.report',
    'df_suite/df_stock/report/df_stock_slow_move_report.rml',
    parser=df_stock_slow_move
)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
