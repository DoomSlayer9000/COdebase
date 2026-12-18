# -*- coding: utf-8 -*-


from osv import fields, osv
from tools.translate import _
from copy import copy
import netsvc

def _clean_contract_detail_line(self, cr, uid, contract_detail_line_id, spt_ids, context=None):
    contract_line_obj = self.pool.get("df.contract.detail_line")
    
    contract_line = contract_line_obj.browse(cr, uid, contract_detail_line_id, context)
    supplement_obj = self.pool.get("df.contract").browse(cr, uid, spt_ids, context) if spt_ids else False
    if contract_line and contract_line.line_product.id != False:
        
        line_name = contract_line.name
        if line_name == False:
            line_name = self.pool.get("ir.sequence").next_by_id(cr, uid, contract_line.id)
        data = {
                "name": line_name,
                "quantity": contract_line.quantity,
                "quantity_selected": contract_line.quantity,
                "price":contract_line.price,
                "amount":contract_line.amount,
                "amount_selected":contract_line.amount,
                "currency_id": contract_line.currency_id.id,
                "line_product": contract_line.line_product.id,
                'contract_line_id':contract_line.id
            }
        
        if contract_line.sale_order_lines_ids:
            for offer_line in contract_line.sale_order_lines_ids:
                if offer_line.state in ['confirmed']:
                    data['quantity'] = data['quantity'] - offer_line.product_uom_qty
                    
                    if data['quantity'] <= 0:
                        return False
                    
        data['quantity_selected'] = data['quantity']
        data['amount'] = data['quantity'] * data['price']
        data['amount_selected'] = data['quantity_selected'] * data['price']
        
        if supplement_obj != False:
            quantity = contract_line.quantity
            for s in supplement_obj:
                if s.supplement_amount == 'execution':
                    for s_line in s.lines_ids:
                        if contract_line.line_product.id == s_line.line_product.id:
                            quantity -= s_line.quantity
                            data['quantity'] = quantity
                            data['quantity_selected'] = quantity
                if s.supplement_amount == 'extension':
                    for s_line in s.lines_ids:
                        if contract_line.line_product.id == s_line.line_product.id:
                            quantity += s_line.quantity
                            data['quantity'] = quantity 
                            data['quantity_selected'] = quantity
                if s.supplement_amount == 'reduction':
                    for s_line in s.lines_ids:
                        if contract_line.line_product.id == s_line.line_product.id:
                            quantity -= s_line.quantity
                            data['quantity'] = quantity
                            data['quantity_selected'] = quantity
            
        return (0,0,data)
    else:
        return False

class df_contract_sale_detail_line(osv.osv_memory):
    _name = "df.contract.sale.detail.line.memory"
    _description = 'Detail lines of the proform and contract'
    
    _columns = {
        'name': fields.char('Name', size=64),
        'quantity': fields.integer('Quantity Available', readonly=True),
        'quantity_selected': fields.integer('Quantity Selected'),
        'price': fields.float('Price', readonly=True),
        'amount': fields.float('Current Amount', readonly=True),
        'amount_selected': fields.float('Amount Selected'),
        #    Muchos a Uno
        'line_id': fields.many2one('df.contract.sale.contract.memory', 'contract', required=True),
        'currency_id': fields.many2one('res.currency', 'Currency', readonly=True), # Moneda
        'line_product': fields.many2one('product.product', 'Product', readonly=True),
        'contract_line_id':fields.integer('Contract Line Id')
    }
    def onchange_product_units(self, cr, uid, ids, quantity, price, available_quantity, context=None):
        amount = 0.0
        price = price if price else 0.0
        quantity = quantity if quantity else 0
        if quantity > available_quantity:
            quantity = available_quantity
        
        amount = price * quantity
        
        return {'value': {'amount_selected' : amount, 'quantity_selected': quantity}}
    
    def write(self, cr, uid, ids, vals, context=None):
        
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang':user.context_lang})
        
        line = self.browse(cr, uid, ids[0], context)
        
        if 'quantity_selected' in vals:
            vals.update({'amount_selected': vals.get('quantity_selected') * line.price})
        else:
            vals.update({'amount_selected': 0})
            
        return super(df_contract_sale_detail_line, self).write(cr, uid, ids, vals, context)


df_contract_sale_detail_line();

class df_contract_sale_contract(osv.osv_memory):
    """ Make sale form contract """

    _name = 'df.contract.sale.contract.memory'
    _description = ''

    _order = 'id desc'
    _columns = {
        'contract_id':fields.integer("Contract Id"),
        'lines_ids': fields.one2many('df.contract.sale.detail.line.memory', 'line_id', 'Detail lines', help="Update the selected quantity of the detail lines that you will include in the offer and delete the other ones"),
#        'shop_id': fields.many2one('sale.shop', 'Shop'),
    }
#    def onchange_shop_id(self, cr, uid, ids, shop_id):
#        v = {}
#        if shop_id:
#            shop = self.pool.get('sale.shop').browse(cr, uid, shop_id)
#            
#            # Que faire si le client a une pricelist a lui ?
#            if shop.pricelist_id.id:
#                v['pricelist_id'] = shop.pricelist_id.id
#        return {'value': v}
#    _constraints = {
#    }
#    _sql_constraints = {
#    }


    def _prepare_lines(self, cr, uid, ids, line, partner_id, context):
        
        data = {
            'name': line.line_product.name,
            'product_uom_qty': line.quantity_selected,
            'product_id': line.line_product.id,
#            'product_uom':line.line_product.uom_id.id,
            "price_unit": line.price,
#            'date_planned': dt,
            'line_partner_id': partner_id,
#            'contract_line_id': line.contract_line_id
        }
        return data
    
    def _prepare_offer(self, cr, uid, ids, contract, offer_lines, contract_memory, context):
        
        res_partner_id = self.pool.get("res.partner")
        
        offer_data = {
#            'name': self.pool.get("ir.sequence").get(cr, uid, "sale.order"),
#             "state":"draft",
             "date_order": fields.datetime.now(),
#             'shop_id':contract_memory.shop_id.id,
             "partner_id" : contract.partner_id.id,
             'partner_invoice_id': res_partner_id.address_get(cr, uid, [contract.partner_id.id], ['invoice'])['invoice'],
             'partner_order_id':res_partner_id.address_get(cr, uid, [contract.partner_id.id], ['contact'])['contact'],
             'partner_shipping_id':res_partner_id.address_get(cr, uid, [contract.partner_id.id], ['delivery'])['delivery'],
             'order_line': offer_lines,
             'user_id': contract.user_id.id,
             'origin': contract.name,
             'pricelist_id':contract.pricelist_id.id,
             'contract_id': contract.id,
             'contract_type': contract.type,
             'document_type': 'offer',
        }
        return offer_data
    
    
    def action_create_offer(self, cr, uid, ids, context=None):
        
        obj_sale = self.pool.get("sale.order")
        contract_line_obj = self.pool.get('df.contract.detail_line')
        wf_service = netsvc.LocalService("workflow")
        if not isinstance(ids, list):
            ids = [ids]
        contract_memory = self.browse(cr, uid, ids[0], context)
        
        contract = self.pool.get("df.contract").browse(cr, uid, contract_memory.contract_id, context)
        
        res_partner_id = self.pool.get("res.partner")
        
        offer_lines = []
        
        for line in contract_memory.lines_ids:
            if line.quantity_selected > 0:
                
                partner_id = contract.partner_id.id
                
                data_lines = self._prepare_lines(cr, uid, ids, line, partner_id,  context)
                offer_lines.append((0, 0, data_lines))
            
        if len(offer_lines) == 0 and contract.type!='fcontract':
            raise osv.except_osv(_("Error"),_("You hasn't yet select."))
        
        offer_data = self._prepare_offer(cr, uid, ids, contract, offer_lines, contract_memory, context)
        offer_id = obj_sale.create(cr ,uid, offer_data, {'partner_id': contract.partner_id.id, 'contract_converted': True, 'contract_id': contract.id, 'contract_type': contract.type})
#        wf_service.trg_validate(uid, 'sale.order', offer_id, 'order_confirm', cr)
        offer = obj_sale.browse(cr, uid, offer_id, context)
        message = _("Created offer '%s' from contract '%s', go to the sales offer menu to manage it.") % (offer.name, contract.number)
        self.pool.get("df.contract").log(cr, uid, contract.id, message)
        self.pool.get("df.contract").message_append(cr, uid, [contract], message )
        
        return {'type':'ir.actions.act_window_close'}
    
    def action_reset_offer(self, cr, uid, ids, context=None):
        
        contract_memory = self.browse(cr, uid, ids[0], context)
        lines = []
        if contract_memory:
            if contract_memory.contract_id:
                contract = self.pool.get("df.contract").browse(cr, uid, contract_memory.contract_id, context)
                spt_ids = [s.id for s in contract.supplement_ids if s.state == 'active']
                for line in contract.lines_ids:
                    data = data = _clean_contract_detail_line(self,cr,uid,line.id,spt_ids,context)
                    if data != False:
                        lines.append(data)
            for line in contract_memory.lines_ids:
                lines.append((2, line.id))
            
        self.write(cr, uid, ids[0], {'lines_ids': lines})
        return True
    _defaults = {
    }
    
df_contract_sale_contract()


class df_contract_sale_contract_extend(osv.osv):
    _name = "df.contract"
    _inherit = "df.contract"

    def _remainder_amount(self, cr, uid, ids, field_name, args, context={}):
        result = {}
        contracts = self.browse(cr, uid, ids, context)
        for contract in contracts:
            contract_amount = contract.import_amount
            sales_related = [offer.id for offer in contract.offers_ids if offer.state == 'manual']
            order_amount = 0
            for order in self.pool.get('sale.order').browse(cr, uid, sales_related, context=context):
                for line in order.order_line:
                    order_amount += line.product_uom_qty * line.price_unit
            remainder = contract_amount - order_amount
            result[contract.id] = remainder
        return result

    def _sale_order_state(self, cr, uid, ids, context={}):
        result = {}
        for order in self.pool.get('sale.order').browse(cr, uid, ids, context=context):
            if order.contract_id:
                result[order.contract_id.id] = True
        return result.keys()

    _columns = {
        "offers_ids": fields.one2many("sale.order", "contract_id", "Offers"),
        'remainder_amount': fields.function(_remainder_amount, string='Remainder Amount', type='float',
            store={
                'sale.order': (_sale_order_state, ['state'], 50),
                }),
    }

    _defaults = {
        'remainder_amount': lambda *a: float(1)
    }


    def action_create_offer(self, cr, uid, ids, context=None):
        offer_memory_obj = self.pool.get("df.contract.sale.contract.memory")
        
        lines = []
        if context and 'contract_id' in context:
            contract = self.browse(cr, uid, context.get('contract_id'), context)
            spt_ids = [s.id for s in contract.supplement_ids if s.state == 'active']            
            for line in contract.lines_ids:
                data = _clean_contract_detail_line(self,cr,uid,line.id, spt_ids, context)
                if data != False:
                    lines.append(data)
            #Data de contratos con suplementos hijos
            spt_extension_ids = [s.id for s in contract.supplement_ids if s.supplement_amount == 'extension']
            contract_lines = [l for l in contract.lines_ids]
            if spt_extension_ids:
                for s in self.browse(cr, uid, spt_extension_ids, context):
                    for s_line in s.lines_ids:
                        if s_line.line_product.id not in [line.line_product.id for line in contract_lines]:
                            line_name = s_line.name
                            if line_name == False:
                                line_name = self.pool.get("ir.sequence").next_by_id(cr, uid, s_line.id)
                            data_ext = {
                                    "name":line_name,
                                    "quantity": s_line.quantity,
                                    "quantity_selected": s_line.quantity,
                                    "price":s_line.price,
                                    "amount":s_line.amount,
                                    "amount_selected":s_line.amount,
                                    "currency_id": s_line.currency_id.id,
                                    "line_product": s_line.line_product.id,
                                    'contract_line_id':s_line.id
                                }
                            lines.append((0,0,data_ext))
                            
            if len(lines) == 0:
                if contract.type!='fcontract':
                    raise osv.except_osv(_("Error"),_("There is not available detail lines with products for create an offer or you already created offers with all the products of the contract detail lines"))
                else:
                    vals = {'lines_ids':lines, 'contract_id': contract.id}
                    offer_memory = offer_memory_obj.create(cr, uid, vals, context={})
                    return offer_memory_obj.action_create_offer(cr, uid, offer_memory, context)
                        
            vals = {'lines_ids':lines, 'contract_id': contract.id}
            offer_memory = offer_memory_obj.create(cr, uid, vals, context={})
            return {
                'name':_("Create Offer from Contract"),
                'view_mode':'form',
                'view_id':False,
                'view_type':'form',
                'res_model':'df.contract.sale.contract.memory',
                'res_id':offer_memory,
                'type':'ir.actions.act_window',
                'nodestroy': True,
                'target':'new',
                'domain':'[]',
                'context': '[]'
            }

df_contract_sale_contract_extend()

class df_saleorder_line_contract_line_extend(osv.osv):
    _name = "sale.order.line"
    _inherit = "sale.order.line"
    
    _columns = {
                "contract_line_id": fields.many2one('df.contract.detail_line', 'Contract Detail Line')
                }

df_saleorder_line_contract_line_extend()

class df_contract_line_saleorder_line_extend(osv.osv):
    _name = "df.contract.detail_line"
    _inherit = "df.contract.detail_line"
    
    _columns = {
                "sale_order_lines_ids": fields.one2many("sale.order.line", "contract_line_id", "Offer Detail Lines")
                }
    
df_contract_line_saleorder_line_extend()
