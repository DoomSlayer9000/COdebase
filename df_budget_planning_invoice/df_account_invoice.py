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

from osv import fields
from osv import osv
from tools.translate import _
import time


class df_account_tax(osv.osv):
    _name = 'account.tax'
    _inherit = 'account.tax'
    _description = 'Account Tax'
    
#    def _unit_compute(self, cr, uid, taxes, price_unit, address_id=None, product=None, partner=None, quantity=0):
#        taxes = self._applicable(cr, uid, taxes, price_unit, address_id, product, partner)
#        res = []
#        cur_price_unit=price_unit
#        obj_partener_address = self.pool.get('res.partner.address')
#        for tax in taxes:
#            # we compute the amount for the current tax object and append it to the result
#            data = {'id':tax.id,
#                    'name':tax.description and tax.description + " - " + tax.name or tax.name,
#                    'account_collected_id':tax.account_collected_id.id,
#                    'account_paid_id':tax.account_paid_id.id,
#                    'base_code_id': tax.base_code_id.id,
#                    'ref_base_code_id': tax.ref_base_code_id.id,
#                    'sequence': tax.sequence,
#                    'base_sign': tax.base_sign,
#                    'tax_sign': tax.tax_sign,
#                    'ref_base_sign': tax.ref_base_sign,
#                    'ref_tax_sign': tax.ref_tax_sign,
#                    'price_unit': cur_price_unit,
#                    'tax_code_id': tax.tax_code_id.id,
#                    'ref_tax_code_id': tax.ref_tax_code_id.id,
#                    'indicator_id': tax.indicator_id.id,
#            }
#            res.append(data)
#            if tax.type=='percent':
#                amount = cur_price_unit * tax.amount
#                data['amount'] = amount
#
#            elif tax.type=='fixed':
#                data['amount'] = tax.amount
#                data['tax_amount']=quantity
#               # data['amount'] = quantity
#            elif tax.type=='code':
#                address = address_id and obj_partener_address.browse(cr, uid, address_id) or None
#                localdict = {'price_unit':cur_price_unit, 'address':address, 'product':product, 'partner':partner}
#                exec tax.python_compute in localdict
#                amount = localdict['result']
#                data['amount'] = amount
#            elif tax.type=='balance':
#                data['amount'] = cur_price_unit - reduce(lambda x,y: y.get('amount',0.0)+x, res, 0.0)
#                data['balance'] = cur_price_unit
#
#            amount2 = data.get('amount', 0.0)
#            if tax.child_ids:
#                if tax.child_depend:
#                    latest = res.pop()
#                amount = amount2
#                child_tax = self._unit_compute(cr, uid, tax.child_ids, amount, address_id, product, partner, quantity)
#                res.extend(child_tax)
#                if tax.child_depend:
#                    for r in res:
#                        for name in ('base','ref_base'):
#                            if latest[name+'_code_id'] and latest[name+'_sign'] and not r[name+'_code_id']:
#                                r[name+'_code_id'] = latest[name+'_code_id']
#                                r[name+'_sign'] = latest[name+'_sign']
#                                r['price_unit'] = latest['price_unit']
#                                latest[name+'_code_id'] = False
#                        for name in ('tax','ref_tax'):
#                            if latest[name+'_code_id'] and latest[name+'_sign'] and not r[name+'_code_id']:
#                                r[name+'_code_id'] = latest[name+'_code_id']
#                                r[name+'_sign'] = latest[name+'_sign']
#                                r['amount'] = data['amount']
#                                latest[name+'_code_id'] = False
#            if tax.include_base_amount:
#                cur_price_unit+=amount2
#        return res

df_account_tax()

class df_account_invoice_tax(osv.osv):
    _name = 'account.invoice.tax'
    _inherit = 'account.invoice.tax'
    _description = 'Account Invoice Tax'

#    def compute(self, cr, uid, invoice_id, context=None):
#        tax_grouped = {}
#        tax_obj = self.pool.get('account.tax')
#        cur_obj = self.pool.get('res.currency')
#        inv = self.pool.get('account.invoice').browse(cr, uid, invoice_id, context=context)
#        cur = inv.currency_id
#        company_currency = inv.company_id.currency_id.id
#
#        for line in inv.invoice_line:
#            for tax in tax_obj.compute_all(cr, uid, line.invoice_line_tax_id, (line.price_unit* (1-(line.discount or 0.0)/100.0)), line.quantity, inv.address_invoice_id.id, line.product_id, inv.partner_id)['taxes']:
#                tax['price_unit'] = cur_obj.round(cr, uid, cur, tax['price_unit'])
#                val={}
#                val['invoice_id'] = inv.id
#                val['name'] = tax['name']
#                val['amount'] = tax['amount']
#                val['manual'] = False
#                val['sequence'] = tax['sequence']
#                val['base'] = tax['price_unit'] * line['quantity']
#                val['indicator_id'] = tax['indicator_id']
#
#                if inv.type in ('out_invoice','in_invoice'):
#                    val['base_code_id'] = tax['base_code_id']
#                    val['tax_code_id'] = tax['tax_code_id']
#                    val['base_amount'] = cur_obj.compute(cr, uid, inv.currency_id.id, company_currency, val['base'] * tax['base_sign'], context={'date': inv.date_invoice or time.strftime('%Y-%m-%d')}, round=False)
#                    val['tax_amount'] = cur_obj.compute(cr, uid, inv.currency_id.id, company_currency, val['amount'] * tax['tax_sign'], context={'date': inv.date_invoice or time.strftime('%Y-%m-%d')}, round=False)
#                    val['account_id'] = tax['account_collected_id'] or line.account_id.id
#                else:
#                    val['base_code_id'] = tax['ref_base_code_id']
#                    val['tax_code_id'] = tax['ref_tax_code_id']
#                    val['base_amount'] = cur_obj.compute(cr, uid, inv.currency_id.id, company_currency, val['base'] * tax['ref_base_sign'], context={'date': inv.date_invoice or time.strftime('%Y-%m-%d')}, round=False)
#                    val['tax_amount'] = cur_obj.compute(cr, uid, inv.currency_id.id, company_currency, val['amount'] * tax['ref_tax_sign'], context={'date': inv.date_invoice or time.strftime('%Y-%m-%d')}, round=False)
#                    val['account_id'] = tax['account_paid_id'] or line.account_id.id
#
#                key = (val['tax_code_id'], val['base_code_id'], val['account_id'])
#                if not key in tax_grouped:
#                    tax_grouped[key] = val
#                else:
#                    tax_grouped[key]['amount'] += val['amount']
#                    tax_grouped[key]['base'] += val['base']
#                    tax_grouped[key]['base_amount'] += val['base_amount']
#                    tax_grouped[key]['tax_amount'] += val['tax_amount']
#
#        for t in tax_grouped.values():
#            t['base'] = cur_obj.round(cr, uid, cur, t['base'])
#            t['amount'] = cur_obj.round(cr, uid, cur, t['amount'])
#            t['base_amount'] = cur_obj.round(cr, uid, cur, t['base_amount'])
#            t['tax_amount'] = cur_obj.round(cr, uid, cur, t['tax_amount'])
#        return tax_grouped
    
df_account_invoice_tax()

