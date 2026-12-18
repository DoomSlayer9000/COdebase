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
import tools
from tools.sql import drop_view_if_exists

class report_stock_lines_date(osv.osv):
    _name = "report.stock.lines.date"
    _inherit = "report.stock.lines.date"
    _description = "Dates of Inventories"
    _auto = False
    _order = "date"
    _columns = {
        'id': fields.integer('Inventory Line Id', readonly=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True, select=True),
        'location_id': fields.many2one('stock.location', 'Location', readonly=True, select=True),
        'date': fields.datetime('Latest Inventory Date', readonly=True),
    }
    
    def unlink(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        raise osv.except_osv(_("Error!"), _('Can not delete a report!'))
    
    def init(self, cr):
        drop_view_if_exists(cr, 'report_stock_lines_date')
        cr.execute("""
                create or replace view report_stock_lines_date as (
                     SELECT (product_product.id+stock_location.id) as id, product_product.id AS product_id, max(stock_inventory.date) AS date, stock_location.id  AS location_id
                      FROM product_product, stock_inventory_line, stock_location, stock_inventory
                      WHERE product_product.id = stock_inventory_line.product_id AND stock_inventory_line.inventory_id = stock_inventory.id AND stock_inventory.state::text = 'done'::text AND stock_inventory_line.location_id = stock_location.id AND product_product.active = true
                      GROUP BY product_product.id, stock_location.id
                  )""")
        
report_stock_lines_date()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
