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
import decimal_precision as dp
from tools.translate import _
from datetime import datetime, date, timedelta
import netsvc

class df_account_invoice(osv.osv):

    _inherit = 'account.invoice'

    def _invoice_lines_vals(self, cr, uid, invoice, context=None):
        obj_invoice_line = self.pool.get('account.invoice.line')
        invoice_lines = obj_invoice_line.read(cr, uid, invoice['invoice_line'])
        invoice_lines = self._refund_cleanup_lines(cr, uid, invoice_lines)
        for line in invoice_lines:
            line[2].update({
            'from_picking': True
        })
        return invoice_lines

df_account_invoice()

class df_account_invoice_line(osv.osv):

    _inherit = 'account.invoice.line'

    def write(self, cr, uid, ids, vals, context=None):
        """Modifies the state of the need to step if this is linked to the line,
        unlinked the old need and modifies the state to pending"""
        if context is None:
            context = {}
        if ids and 'sync' not in context:
            if not isinstance(ids, list):
                ids = [ids]
            invoice = self.pool.get('account.invoice.line').browse(cr, uid, ids[0], context)
            if not 'from_picking' in vals and not 'from_contract' in context and \
                            invoice.invoice_id.type in ('in_invoice', 'in_refund'):
                lines_invoice = self.browse(cr, uid, ids, context)
                
                for line in lines_invoice:
                    exclude = {'quantity':line.quantity, 'product_id':line.product_id.id, 'uos_id': line.uos_id.id}
                    product = line.product_id
                    if product.type == 'product':
                        for item in exclude:
                            if item in vals and vals.get(item) != exclude.get(item):
                                raise osv.except_osv(_('Error!'), _('You can not change the unit price or quantity of a storable product, in a detail line.'))

        return super(df_account_invoice_line, self).write(cr, uid, ids, vals, context)

    def create(self, cr, uid, vals, context=None):
        if 'invoice_id' in vals and vals['invoice_id']:
            invoice = self.pool.get('account.invoice').browse(cr, uid, vals['invoice_id'], context)
            if not 'from_picking' in vals and invoice.type in ('in_invoice', 'in_refund'):
                product = self.pool.get('product.product').browse(cr, uid, vals['product_id'], context)
                if product.type == 'product':
                    raise osv.except_osv(_('Error!'), _('Do not create a detail lines with a product.'))

        return super(df_account_invoice_line, self).create(cr, uid, vals, context)

    def unlink(self, cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              aacount.invoice.line node if this is not linked with a picking'.
        @return: Returns to delete node.
        '''
        if ids:
            if not isinstance(ids,list):
                ids = [ids]
            lines_invoice = self.pool.get('account.invoice.line').browse(cr, uid, ids[0], context)
            if lines_invoice.invoice_id.type in ('in_invoice', 'in_refund'):
                for line in lines_invoice:
                    product = line.product_id
                    if product.type == 'product':
                        raise osv.except_osv(_('Error!'), _('Do not delete a detail lines linked with a picking.'))

        return super(df_account_invoice_line, self).unlink(cr, uid, ids, context=context)

df_account_invoice_line()

# class account_invoice_refund(osv.osv_memory):
#
#     _inherit = "account.invoice.refund"
#
#
# account_invoice_refund()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: