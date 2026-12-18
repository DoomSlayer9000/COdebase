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


from osv import osv

#----------------------------------------------------------------------------
# Stock Picking for Sale Contract Integration
#----------------------------------------------------------------------------
class df_stock_sale_contract_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"

    def _prepare_invoice(self, cr, uid, picking, partner, inv_type, journal_id, context=None):
        res = super(df_stock_sale_contract_picking, self)._prepare_invoice(cr, uid, picking, partner, inv_type,
                                                                           journal_id, context)
        if picking.sale_id:
            res['contract_id'] = picking.sale_id.contract_id.id
            try:
                payment_instrument = picking.sale_id.contract_id.payment_instrument.id

            except:
                payment_instrument = picking.sale_id.contract_id.payment_instrument
            res['payment_instrument'] = payment_instrument
        return res

        # def _prepare_invoice_line(self, cr, uid, group, picking, move_line, invoice_id, invoice_vals, context=None):
        #     res = super(df_stock_sale_picking, self)._prepare_invoice_line(self, cr, uid, group, picking, move_line, invoice_id, invoice_vals, context=None)
        #     res['price_unit'] = 0
        #     return res


df_stock_sale_contract_picking()
