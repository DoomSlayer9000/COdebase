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

import pooler
from osv import fields, osv, orm
from tools.translate import _

class df_invoice_contract(osv.osv):
    _name = "account.invoice"
    _inherit = 'account.invoice'
    _description = 'Invoice'

    def create(self, cr, uid, vals, context={}):
        purchase_order_id = vals.get('purchase_order_id')

        if purchase_order_id:
            purchase_order_obj = self.pool.get('purchase.order')
            purchase_order = purchase_order_obj.browse(cr, uid, purchase_order_id, context)
            if purchase_order.contract_id:
                vals.update({'contract_id': purchase_order.contract_id.id})
                if purchase_order.contract_id.payment_instrument:
                    num = 0
                    for p in purchase_order.contract_id.payment_instrument:
                        num+=1
                    if num == 1:
                        payment_instrument = p.id
                    else:
                        payment_instrument = False
                    vals.update({'payment_instrument': payment_instrument})

        return super(df_invoice_contract, self).create(cr, uid, vals, context)
    
df_invoice_contract()

class df_purchase_order(osv.osv):
    _name = "purchase.order"
    _inherit = 'purchase.order'
    _description = 'Purchase Order'
    
    def action_invoice_create(self, cr, uid, ids, context=None):
        if not context:
            context={}
        data = self.read(cr,uid,ids[0],['contract_id'],context)
        purchase_contract_id = data['contract_id'][0]
        context.update({'contract_id': purchase_contract_id})
        return super(df_purchase_order,self).action_invoice_create(cr, uid, ids, context)


df_purchase_order()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
