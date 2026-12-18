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


class report_plan_purchase_voucher(osv.osv):
    _name = "report.plan.purchase.voucher"
    _description = "Operational Plan Purchase - Voucher"
    _auto = False
    _columns = {
        'partner':fields.many2one('res.partner', 'Supplier', readonly=True),
        'proyected': fields.float('proyected', readonly=True),
        'invoiced': fields.float('invoiced', readonly=True),
        'date': fields.date('Order Date', readonly=True, help="Date on which this document has been created"),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True),
        'number': fields.text('purchase/invoice', readonly=True),
        'pay': fields.float('pay', readonly=True),           
    }
  
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'report_plan_purchase_voucher')
        cr.execute("""
            create or replace view report_plan_purchase_voucher as (
                Select row_number() over() as id , nro, partner, state, type, proyected, invoiced, date, month, number, pay
                from ((SELECT p.id as nro , p.partner_id as partner, p.state, 'p' as type, p.amount_total as proyected, null as invoiced, p.date_order as date, to_char(p.date_order, 'MM') as month, p.name as number, null as pay
                    FROM purchase_order as p 
                        where p.state = 'approved' or p.state = 'except_invoice' or p.state = 'approved_request')
                union all
                 (SELECT i.id as nro , i.partner_id as partner, i.state as state, 'f' as type, null as proyected, i.amount_total as invoiced, i.date_invoice as date, to_char(i.date_invoice, 'MM') as month, i.number as number, sum(vl.amount) as pay  
                    FROM account_invoice as i 
                        left join account_voucher_line vl on (vl.name = i.internal_number)                                             
                        where i.type = 'in_invoice' and (i.state = 'open' or i.state = 'paid')
                        group by nro , partner, state, invoiced, date, month, number)) lista 
            )
        """)
report_plan_purchase_voucher()