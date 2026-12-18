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

#
# Please note that these reports are not multi-currency !!!
#

from osv import fields,osv
import tools


class report_plan(osv.osv):
    _name = "report.plan"
    _description = "Operational Plan"
    _auto = False
    _columns = {
        'partner':fields.many2one('res.partner', 'Supplier', readonly=True),
        'amount': fields.float('amount', readonly=True),
        'type': fields.text('type', readonly=True),
        'product':fields.many2one('product.product', 'Product', readonly=True),
        'cant_product': fields.float('cant_product', readonly=True),
        'price_unit': fields.float('price_unit', readonly=True),
        'proyected': fields.float('proyected', readonly=True),
        'invoiced': fields.float('invoiced', readonly=True),
        'date': fields.date('Order Date', readonly=True, help="Date on which this document has been created"),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True),
        'categ': fields.many2one('product.category','Category of Product', readonly=True),
        'number': fields.text('purchase/invoice', readonly=True),
        'analytic': fields.many2one('account.analytic.account','Analytic Accountt', readonly=True), 
        'contracted': fields.float('contracted', readonly=True)              
    }
  
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'report_plan')
        cr.execute("""
            create or replace view report_plan as (
                 Select row_number() over() as id , partner, state, type, product, cant_product, proyected, invoiced, date, month, categ, number, analytic, contract, contracted
                from ((SELECT p.id as id , p.partner_id as partner, p.state, 'p' as type, l.product_id as product, l.product_qty as cant_product, (l.price_unit*l.product_qty)::decimal(16,2) as proyected, null as invoiced, p.date_order as date, to_char(p.date_order, 'MM') as month, pt.categ_id as categ, p.name as number, l.account_analytic_id as analytic, p.contract_id as contract, dtl.quantity as contracted
                    FROM purchase_order as p 
                        left join purchase_order_line l on (p.id = l.order_id)
                        left join product_template pt on (pt.id = l.product_id)
                        left join df_contract_detail_line dtl on (dtl.id = l.contract_line_id)                                                   
                        where p.state = 'approved' or p.state = 'except_invoice' or p.state = 'approved_request')
                union all
                (SELECT i.id as id , i.partner_id, i.state, 'f', il.product_id, il.quantity, null as proyected , (il.price_unit * il.quantity)::decimal(16,2) as price_total, i.date_invoice, to_char(i.date_invoice, 'MM') as month, pt.categ_id, i.number as number, il.account_analytic_id as analytic, null as contract, null as contracted  
                    FROM account_invoice as i 
                        left join account_invoice_line il on (i.id = il.invoice_id)
                        left join product_template pt on (pt.id = il.product_id)
                        where i.type = 'in_invoice' and (i.state = 'open' or i.state = 'paid'))) lista                   
            )
        """)
report_plan()