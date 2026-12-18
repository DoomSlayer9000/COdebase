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
from lxml import etree
from datetime import datetime
from dateutil.relativedelta import relativedelta
import decimal_precision as dp
import netsvc

class df_asset_move_invoice_line_wizard(osv.osv):
    _name = 'df.asset.move.invoice.line.wizard'
    _description = "Asset sale generate invoice line."
    _rec_name = 'id'

    _columns = {
        'df_asset_move_id': fields.many2one('df.asset.move', 'Asset move'),
        'account_asset_asset_id': fields.many2one('account.asset.asset', "Asset",help='Asset'),
        'value_residual': fields.float('Gross value ', required=True, digits_compute=dp.get_precision('Account')),
        'sale_value': fields.float('Sale Price ', digits_compute=dp.get_precision('Account')),
        'asset_invoice_wizard_id': fields.many2one('df.asset.move.invoice.wizard', 'Invoice Wizard'),
    }

df_asset_move_invoice_line_wizard()

class df_asset_move_invoice_wizard(osv.osv):
    _name = 'df.asset.move.invoice.wizard'
    _description = "Asset sale generate invoice."
    _rec_name = 'id'

    def _get_default_asset_move(self, cr, uid, context=None):
        line_obj = self.pool.get('df.asset.move.invoice.line.wizard')
        if context.get('active_ids', False):
            ctx_key = context.get('active_ids', False)
            asset_moves = self.pool.get('df.asset.move').browse(cr, uid,ctx_key,None)
            ids=[]
            for line in asset_moves:
                vals = {}
                vals['df_asset_move_id'] = line.id
                vals['account_asset_asset_id'] = line.account_asset_asset_id.id
                vals['value_residual'] = line.account_asset_asset_id.value_residual
                vals['sale_value'] = line.account_asset_asset_id.value_residual
                #id = line_obj.create(cr,uid,vals,context)
                ids.append([0,0,vals])
        return ids


    def _get_default_case(self, cr, uid, context=None):
        asset_move_obj = self.pool.get('df.asset.move')
        if context.get('active_ids', False):
            for asset_move in asset_move_obj.browse(cr, uid, context.get('active_ids', False),
                                                                      context=context):
                if asset_move.state != 'confirmed':
                    return 1
                if asset_move.asset_move_category_code != '07':
                    return 2
                if asset_move.invoice_state != '2binvoiced' and asset_move.invoice_state != 'invoiced_cancel':
                    return 3
                if not asset_move.account_asset_asset_id.category_id.account_provisions_id or not\
                    asset_move.account_asset_asset_id.category_id.account_income_sale_id or not\
                    asset_move.account_asset_asset_id.category_id.account_expense_sale_id :
                    return 4
                if not asset_move.account_asset_asset_id.category_id.income_indicator_id or not \
                    asset_move.account_asset_asset_id.category_id.outcome_indicator_id:
                    return 5

        return 0

    _columns = {
        'df_asset_move_invoice_line_ids': fields.one2many('df.asset.move.invoice.line.wizard', 'asset_invoice_wizard_id','Asset move'),
        'journal_id': fields.many2one('account.journal', 'Journal', required=True, domain=[('type', '=', 'asset_sale')], help="Journal where collected daily accounting entries."),
        'payment_term': fields.many2one('account.payment.term', 'Payment Term'),
        'date_invoice':fields.date("Date Reception Invoice"),
        'partner_id': fields.many2one('res.partner', 'Partner', change_default=True, required=True, domain=[('customer', '=', True)] ),
        'partner_address_id': fields.many2one('res.partner.address', 'Invoice Address', change_default=True, required=True ),
        'case':fields.integer('Case', size=1),
    }
    _defaults = {
        'df_asset_move_invoice_line_ids': _get_default_asset_move,
        'case':_get_default_case,
    }

    def onchange_partner_id(self, cr, uid, ids,partner_id,context):
        invoice_addr_id = False

        opt = [('uid', str(uid))]
        if partner_id:
            opt.insert(0, ('id', partner_id))
            res = self.pool.get('res.partner').address_get(cr, uid, [partner_id], ['invoice'])
            invoice_addr_id = res['invoice']

        result = {'value': {
            'partner_address_id': invoice_addr_id
            }
        }

        return result

    def create_assets_module(self, cr, uid, ids, context=None):
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        df_asset_move_obj = self.pool.get('df.asset.move')
        account_invoice_obj = self.pool.get('account.invoice')
        res_partner_obj = self.pool.get('res.partner')
        account_invoice_line_obj = self.pool.get('account.invoice.line')
        product_obj = self.pool.get('product.product')
        line_obj = self.pool.get('df.asset.move.invoice.line.wizard')
        period_obj = self.pool.get('account.period')
        alta_move_id= self.pool.get('df.asset.move.category').search(cr,uid,[('code', '=', '01')])
        baja_move_id= self.pool.get('df.asset.move.category').search(cr,uid,[('code', '=', '09')])
        account_asset_asset_list = []
        if context is None:
            context = {}
        data = self.read(cr, uid, ids, [], context=context)
        result = mod_obj.get_object_reference(cr, uid, 'df_asset_invoice', 'df_action_invoice_asset')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        if data[0]['df_asset_move_invoice_line_ids']:
            res_partner = res_partner_obj.browse(cr, uid, data[0]['partner_id'][0], context=context)
            if not res_partner.property_account_various_receivable:
                raise osv.except_osv(_('Warning !'),
                                 _('The client must have configured accounts receivable diverse.'))
            invoices = []
            for move_invoice_line in line_obj.browse(cr, uid, data[0]['df_asset_move_invoice_line_ids'],
                                                                      context):
                if move_invoice_line.account_asset_asset_id:
                    product_id = False
                    asset_income_indicator_id = False
                    if move_invoice_line.account_asset_asset_id.category_id.income_indicator_id:
                        asset_income_indicator_id = move_invoice_line.account_asset_asset_id.category_id.income_indicator_id.id
                    asset_outcome_indicator_id = False
                    if move_invoice_line.account_asset_asset_id.category_id.outcome_indicator_id:
                        asset_outcome_indicator_id = move_invoice_line.account_asset_asset_id.category_id.outcome_indicator_id.id
                    account_provisions_id =  False
                    if move_invoice_line.account_asset_asset_id.category_id.account_provisions_id:
                        account_provisions_id = move_invoice_line.account_asset_asset_id.category_id.account_provisions_id.id
                    if move_invoice_line.account_asset_asset_id.product_id:
                        product_id = move_invoice_line.account_asset_asset_id.product_id.id
                        if not move_invoice_line.account_asset_asset_id.product_id.asset_income_indicator_id:
                            product_obj.write(cr, uid, [product_id], {'asset_income_indicator_id':asset_income_indicator_id})
                        if not move_invoice_line.account_asset_asset_id.product_id.asset_outcome_indicator_id:
                            product_obj.write(cr, uid, [product_id], {'asset_outcome_indicator_id':asset_outcome_indicator_id})
                        if not move_invoice_line.account_asset_asset_id.product_id.account_provisions_id:
                            product_obj.write(cr, uid, [product_id], {'account_provisions_id':account_provisions_id})
                    else:
                        product = {
                            'name': move_invoice_line.account_asset_asset_id.name,
                            'type': 'consu',
                            'cost_method': 'standard',
                            'uom_id': self.pool.get('product.uom').search(cr, uid, [('name','=','PCE')])[0],
                            'active': False,
                            'sale_ok':True,
                            'purchase': False,
                            'asset_income_indicator_id':asset_income_indicator_id,
                            'asset_outcome_indicator_id':asset_outcome_indicator_id,
                            'account_provisions_id':account_provisions_id,
                        }
                        product_id = product_obj.create(cr, uid, product,context)

                    product = product_obj.browse(cr, uid,product_id, context)

                    price_unit = move_invoice_line.value_residual
                    if move_invoice_line.sale_value:
                        price_unit = move_invoice_line.sale_value
                    account_id = move_invoice_line.account_asset_asset_id.category_id.account_provisions_id.id
                    # if product.account_provisions_id:
                    #     account_id = product.account_provisions_id.id
                    invoice_line = {
                        'product_id':product_id,
                        'name': move_invoice_line.account_asset_asset_id.category_id.name + ' / ' + \
                                move_invoice_line.account_asset_asset_id.name + ' - ' \
                                + move_invoice_line.account_asset_asset_id.code,
                        'quantily': 1,
                        'uos_id':self.pool.get('product.uom').search(cr, uid, [('name','=','PCE')])[0],
                        'price_unit': price_unit,
                        'account_id': account_id,
                        'asset_id': move_invoice_line.account_asset_asset_id.id,
                        'account_analytic_id': move_invoice_line.account_asset_asset_id.category_id.account_analytic_id.id
                    }
                    account_invoice_line_id = account_invoice_line_obj.create(cr, uid, invoice_line,context)
                    invoices.append(account_invoice_line_id)
                if move_invoice_line.df_asset_move_id:
                    df_asset_move_obj.write(cr, uid, move_invoice_line.df_asset_move_id.id, {'invoice_state':'invoiced'}, context)

            res = self.pool.get('res.partner').address_get(cr, uid, [data[0]['partner_id'][0]], ['contact', 'invoice'])
            if data[0]['partner_address_id'][0]:
                invoice_addr_id = data[0]['partner_address_id'][0]
            else:
                invoice_addr_id = res.get('invoice', False)
            contact_addr_id = res.get('contact', False)
            if data[0]['date_invoice']:
                date_now = data[0]['date_invoice']
            else:
                date_now = datetime.now().strftime('%Y-%m-%d')
            period_ids = period_obj.find(cr, uid, date_now, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_object = [period_id for period_id in period_object if not period_id.special and period_id.state == 'draft'] or False
            if not period_object:
                raise osv.except_osv(_('Warning !'),
                                 _('You can not create invoice asset in period close.'))

            invoice = {
                'journal_id': data[0]['journal_id'][0],
                'name':'Venta de Activos',
                'currency_id': move_invoice_line.account_asset_asset_id.currency_id.id,
                'partner_id': res_partner.id,
                'address_invoice_id':invoice_addr_id,
                'emission_date_invoice':datetime.now(),
                'date_invoice':date_now,
                'period_id': period_object[0].id,
                'account_id':res_partner.property_account_various_receivable.id,
                'payment_term':data[0]['payment_term'][0],
                'address_contact_id':contact_addr_id,
                'state':'draft',
                'type':'out_asset_invoice'
            }
            account_invoice_id = account_invoice_obj.create(cr, uid, invoice,context)
            for account_invoice in invoices:
                account_invoice_line_obj.write(cr, uid,account_invoice, {'invoice_id':account_invoice_id})

            wf_service = netsvc.LocalService("workflow")
            wf_service.trg_validate(uid, 'account.invoice', account_invoice_id, 'invoice_open', cr)

        return result
df_asset_move_invoice_wizard

