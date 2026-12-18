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

    def onchange_sale_order(self, cr, uid, ids, sale_order_id, invoice_lines, context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        res = super(df_invoice_contract, self).onchange_sale_order(cr, uid, ids, sale_order_id, invoice_lines, context)

        if sale_order_id:
            sale_order_obj = self.pool.get('sale.order')
            sale_order = sale_order_obj.browse(cr, uid, sale_order_id, context)
            if sale_order.contract_id:
                res['value']['contract_id'] = sale_order.contract_id.id
        return res

    def create(self, cr, uid, vals, context={}):
        sale_order_id = vals.get('sale_order_id')

        if sale_order_id:
            sale_order_obj = self.pool.get('sale.order')
            sale_order = sale_order_obj.browse(cr, uid, sale_order_id, context)
            if sale_order.contract_id:
                vals.update({'contract_id': sale_order.contract_id.id})
                if sale_order.contract_id.payment_instrument:
                    num = 0
                    for p in sale_order.contract_id.payment_instrument:
                        num+=1
                    if num == 1:
                        payment_instrument = p.id
                    else:
                        payment_instrument = False
                    vals.update({'payment_instrument': payment_instrument})

        return super(df_invoice_contract, self).create(cr, uid, vals, context)

df_invoice_contract()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
