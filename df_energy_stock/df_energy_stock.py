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
from tools.translate import _
import addons
import time



#df.energy.stock.receive
class df_energy_stock_receive(osv.osv):
    _name = 'df.energy.stock.receive'
    
    _columns = {
            'stock_move_id': fields.many2one('stock.move', 'Stock Move Reference', states={'done': [('readonly', True)]}),
            'product_name': fields.related('stock_move_id', 'product_id', 'name', readonly = True, string = 'Product name', type = 'char', states={'done': [('readonly', True)]}),
            'number': fields.char('Number', size=20, required=True, states={'done': [('readonly', True)]}),
            'date': fields.date('Date', required=True, states={'done': [('readonly', True)]}),
            'energy_source_id': fields.many2one('df.energy.source', 'Energy Source', required=True, states={'done': [('readonly', True)]}),
            'amount': fields.float('Amount', required=True, states={'done': [('readonly', True)]}),
            'purchase_form': fields.selection ([('C','Cupet Purchase'),('O','Other entries')], 'Form of purchase',required=True, states={'done': [('readonly', True)]}),
            'company_id': fields.many2one('res.company', 'Company', states={'done': [('readonly', True)]}),
            'state': fields.selection([('draft','Draft'), ('done','Done')], 'State', readonly=True),
            'close_date': fields.datetime('Dates of close', states={'done': [('readonly', True)]}),
             }
    
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.energy.stock.receive', context=c),
            'date': lambda *a:time.strftime('%Y-%m-%d 00:00:00'),
            'state': 'draft',
    }        
            
    def _check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount'])
        if value['amount'] <= 0 :
            return False
        return True

    _constraints = [
        (_check_value, 'Error! Amount should be bigger than zero.', ['amount'])

    ]
    _sql_constraints = [
                        ('name_uniq','unique(number, energy_source_id, date,company_id )', 'Number and energy source must be unique!'),
                        ('number_date_uniq','unique(number, date,company_id )', 'Number and date must be unique!'),
                        ]

    
    def onchange_stock_move(self, cr, uid, ids, stock_move_id):
        v={}
        if stock_move_id:
            stock_move=self.pool.get('stock.move').browse(cr,uid,stock_move_id)
            v['date'] = stock_move.date
            v['amount'] = stock_move.product_qty
            v['number'] = stock_move.picking_id.name
            v['product_name'] = stock_move.product_id.name
        return {'value': v}

    
df_energy_stock_receive()

#----------------

#df.energy.stock.consume
class df_energy_stock_consume(osv.osv):
    _name = 'df.energy.stock.consume'
    
    _columns = {
            'stock_move_id': fields.many2one('stock.move', 'Stock Move Reference', states={'done': [('readonly', True)]}),
            'product_name': fields.related('stock_move_id', 'product_id', 'name', readonly = True, string = 'Product name', type = 'char' , states={'done': [('readonly', True)]}),            
            'number': fields.char('Number', size=10, required=True, states={'done': [('readonly', True)]}),
            'date': fields.date('Date', required=True, states={'done': [('readonly', True)]}),
            'energy_source_id': fields.many2one('df.energy.source', 'Energy Source', required=True, states={'done': [('readonly', True)]}),
            'consume_type': fields.selection ([('D','Direct'),('I','Indirect'),('O','Other outputs')], 'Consume type',required=True, states={'done': [('readonly', True)]}),
            'company_id': fields.many2one('res.company', 'Company', states={'done': [('readonly', True)]}),
            'consume_line_ids': fields.one2many('df.energy.stock.consume.lines', 'consume_id', 'Consume Lines',required=True, states={'done': [('readonly', True)]}),
            'state': fields.selection([('draft','Draft'), ('done','Done')], 'State', readonly=True),
            'close_date': fields.datetime('Dates of close', states={'done': [('readonly', True)]}),
           }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.energy.stock.consume', context=c),
            'date': lambda *a:time.strftime('%Y-%m-%d 00:00:00'),   
            'state': 'draft',  
    }

    _sql_constraints = [
                        ('name_uniq','unique(number, energy_source_id, date,company_id )', 'Number and energy source must be unique!'),
                        ('number_date_uniq','unique(number, date,company_id )', 'Number and date must be unique!'),
                        ]
    
    def onchange_stock_move(self, cr, uid, ids, stock_move_id):
        v={}
        if stock_move_id:
            stock_move=self.pool.get('stock.move').browse(cr,uid,stock_move_id)
            v['date'] = stock_move.date
            v['number'] = stock_move.picking_id.name
            v['product_name'] = stock_move.product_id.name
        return {'value': v}
 
    
df_energy_stock_consume()


class df_energy_stock_consume_lines(osv.osv):
    _name = 'df.energy.stock.consume.lines'
   
    _columns = {
                'consume_id': fields.many2one('df.energy.stock.consume', 'Consume details', required=True, ondelete='cascade', readonly = True),
                'amount': fields.float('Amount', required=True),
                'activity_id':fields.many2one('df.energy.activities.company', 'Activity', required=True),
                'ccost_id': fields.many2one('account.analytic.account', 'Cost Center', required=True ),
                }

    def _check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount'])
        if value['amount'] <= 0 :
            return False
        return True

    _constraints = [
        (_check_value, 'Error! Amount should be bigger than zero.', ['amount'])

    ]             
        
    
df_energy_stock_consume_lines()    
#----------------

