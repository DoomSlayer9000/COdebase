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
import decimal_precision as dp

class df_contract_advance_payment_inv(osv.osv_memory):
    
    _name = "df.sale.advance.payment.inv"
    _inherit = "df.sale.advance.payment.inv"
    _description = "Sales Advance Payment Invoice"

    def set_invoice_vals(self, sale, create_ids):
        inv = {}
        inv = super(df_contract_advance_payment_inv,self).set_invoice_vals(sale,create_ids)
        if sale.contract_id:
#            inv['contract_id'] = sale.contract_id.id
            inv.update({'contract_id': sale.contract_id.id})
            try:
                payment_instrument = sale.contract_id.payment_instrument.id

            except:
                payment_instrument = sale.contract_id.payment_instrument

            inv.update({'payment_instrument': payment_instrument})
        return inv
     
    def compute_advance_lines(self, cr, uid, ids,context=None):
        return True

df_contract_advance_payment_inv()
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
