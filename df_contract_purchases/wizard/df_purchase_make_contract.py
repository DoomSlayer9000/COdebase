# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
import time
import netsvc
from datetime import datetime,date,timedelta
import df_contract.df_contract
import decimal_precision as dp
from sets import Set

class df_purchase_order(osv.osv):
    
    _inherit = 'purchase.order'
    _description = ''

    # action create an order from a contract
    def action_order_create(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
                
        obj_purchase_order = self.browse(cr, uid, ids[0], context=context)
        
        if obj_purchase_order.contract_id.id==False or obj_purchase_order.contract_type==False:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a purchase without contract reference."))

        return super(df_purchase_order, self).action_order_create(cr, uid, ids, context=context)
    
    def create_order(self, cr, uid, partner_id, lines_to_create, obj, context=None):
        res = {}
        
        res = super(df_purchase_order, self).create_order(cr, uid, partner_id, lines_to_create, obj, context=context)
        
        res.update({
            'contract_type':obj.contract_type, 
            'contract_parent_types':obj.contract_parent_types, 
            'contract_id': obj.contract_id.id
         })
        return res

    def action_make_contract(self, cr, uid, ids, context=None):#208
            obj_purchase_order = self.browse(cr, uid, ids[0], context)
        
            order_lines = obj_purchase_order.order_line
            if not order_lines:
                raise osv.except_osv(_("Error !"),
                                     _("You cannot process a sale offer without detail line."))
            if obj_purchase_order.contract_id and obj_purchase_order.contract_type:
                raise osv.except_osv(_("Error !"), 
                                     _("You cannot create a proform if the offer has a contract document related. First you must delete this reference."))
            else:
                return {
                        'name':_("Make Proform"),
                        'view_mode':'form',
                        'view_id':False,
                        'view_type':'form',
                        'res_model':'df.purchase.make.contract',
                        'type':'ir.actions.act_window',
#                    'nodestroy': True,
                        'target':'new',
#                        'domain':'[]',
#                        'context': '[]'
                }
            
    def order_done(self, cr, uid, ids, context=None):
        
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        
        order = self.browse(cr, uid, ids[0], context=context)
        
        if isinstance(ids, (int, long)):
            ids = [ids]
        
        if order.contract_id.id==False or order.contract_type==False:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a purchase without contract reference."))
            
        if not order.order_line:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot create a purchase order without detail lines."))
        # obtain the view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_purchase_contract', 'view_purchase_contract_relation_form')
        value = {}
        # retrieve the associated view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # create the respectie action wizard that must be launched
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                'name':_("Validate detail lines"),
                'view_mode':'form',
                'view_type': 'form',
                'res_model': 'df.purchase.make.contract.relation',
                'view_id': False,
                'context': context,
                'views': [(view_id, 'form')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'nodestroy': True
            }
        return value

    def onchange_contract_ref(self, cr, uid, ids, contract_id, context = None):
        contract_obj = self.pool.get('df.contract')
        
        parents = []
        res = {
               'contract_parent_types': False,
               'contract_id': False,
               'contract_type': False,
               }
        
        if contract_id==False:
            return {'value': res, 'domain': {'contract_id': [('state', '=', 'active'), ('sales', '=', True)]}}
        elif contract_id:
            ctto = contract_obj.browse(cr, uid, contract_id, context=context)

            if ctto.type=='contract':
                parents = ['fcontract']
            elif ctto.type=='supplement':
                parents = ['fcontract', 'contract']
            else:
                pass
            res['contract_parent_types'] = parents
            res['contract_type'] = ctto.type
            res['contract_id'] = [ctto.id]
        
        domain = ctto.type and [('type', '=', ctto.type), ('state', '=', 'active'), ('sales', '=', True)] or []
        
        return {'value': res, 'domain': {'contract_id': domain}}
    
    def onchange_contract_parent_type(self, cr, uid, ids, contract_type, context = None):       
        parents = contracts = []
        res = {
               'contract_parent_types': False,
               'contract_id': False,
               'contract_type': False,
               }
        contract_obj = self.pool.get('df.contract')
        
        if contract_type==False:
            return {'value': res, 'domain': {'contract_id': [('state', '=', 'active'), ('sales', '=', True)]}  }
        elif contract_type:
            contracts = [c.id for c in contract_obj.browse(cr, uid, contract_obj.search(cr, uid, [('type', '=', contract_type), ('state', '=', 'active'), ('purchase', '=', True)], context=context), context=context)]
            contracts_ids = contracts and contracts[0] or False

            if contract_type=='contract':
                parents = ['fcontract']
            elif contract_type=='supplement':
                parents = ['fcontract', 'contract']
            else:
                pass
            
            res['contract_parent_types'] = parents
            res['contract_id'] = contracts_ids
            res['contract_type'] = contract_type
            
            domain = contract_type and [('type', '=', contract_type), ('state', '=', 'active'), ('purchase', '=', True)] or []
               
            return {'value': res, 'domain': {'contract_id': domain} }
        

    _columns = {
        'contract_type': fields.selection(df_contract.df_contract.AVAILABLE_TYPES, 'Contract Type', help="Type is used to separate different types of contract."),
        'contract_parent_types': fields.char('Contract Parent Types', size=64, help="Type is used to separate different types of contract"),
#        'contract_ref': fields.many2one('df.contract', 'Contract Reference'),
        'contract_lines':fields.related('contract_id', 'lines_ids', type="one2many", relation="df.contract", string="Contract lines"),
    }

df_purchase_order()


class df_purchase_make_contract_relation(osv.osv_memory):

    _name = 'df.purchase.make.contract.relation'
    _description = 'Details of the purchase order and contract'
    _rec_name = 'contract_id'
    
    def clean_contract_detail_line(self, cr,uid, contract_line,context=None):
        res = {}
        if contract_line:
            res = self.contract_detail_line(cr,uid,contract_line,context)
            
            if contract_line.purchase_order_lines_ids:
                for offer_line in contract_line.purchase_order_lines_ids:
                    if offer_line.state in ['approved']:
                        res['quantity'] = res['quantity'] - offer_line.product_qty
                        
                        if res['quantity'] <= 0:
                            return False
            res['quantity_selected'] = res['quantity']
            res['amount'] = res['quantity'] * res['price']
        return res
    
    def contract_detail_line(self, cr, uid, contract_line, context=None):
        spt_ids = [s.id for s in contract_line.line_id.supplement_ids]
        supplement_obj = self.pool.get("df.contract").browse(cr, uid, spt_ids, context) if spt_ids else False
        res = {
            "quantity": contract_line.quantity,
            "price":contract_line.price,
            "amount":contract_line.amount,
            "currency_id": contract_line.currency_id.id,
            "line_product": contract_line.line_product.id,
            'contract_line_id':contract_line.id
        }
        if supplement_obj != False:
            quantity = contract_line.quantity
            product = contract_line.line_product.id
            for s in supplement_obj:
                if s.supplement_amount == 'execution':
                    for s_line in s.lines_ids:
                        if product == s_line.line_product.id:
                            quantity -= s_line.quantity
                            res['quantity'] = quantity
                            res['amount'] = quantity * contract_line.price
                if s.supplement_amount == 'extension':
                    for s_line in s.lines_ids:
                        if product == s_line.line_product.id:
                            quantity += s_line.quantity
                            res['quantity'] = quantity
                            res['amount'] = quantity * contract_line.price 
                if s.supplement_amount == 'reduction':
                    for s_line in s.lines_ids:
                        if product == s_line.line_product.id:
                            quantity -= s_line.quantity
                            res['quantity'] = quantity
                            res['amount'] = quantity * contract_line.price
        return res
    
    def default_get(self, cr, uid, fields, context=None):
        if context is None: 
            context = {'lang': self.pool.get('res.users').browse(cr, uid, [uid], context=context)[0].context_lang}
        
        """
        This function gets default values
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current userâ€™s ID for security checks,
        @param fields: List of fields for default value
        @param context: A standard dictionary for contextual values

        @return : default values of fields.
        """
        inconsistencies = False
        offer_obj = self.pool.get('purchase.order')
        offer_ids = context and context.get('active_ids', []) or []
        res = super(df_purchase_make_contract_relation, self).default_get(cr, uid, fields, context=context)
        for offer in offer_obj.browse(cr, uid, offer_ids, context=context):
            if 'offer_id' in fields:
                res.update({'offer_id': offer.id or 0})
            if 'contract_id' in fields:
                res.update({'contract_id': offer.contract_id.id or 0})
            if 'contract_lines_ids' in fields or 'order_lines_ids' in fields:
                data_ctto = {}
                data_ctto_line = {}
                data_contract_line = {}
                data_contract = {}
                contract = []
                data_order = {}
                amounts_by_product = {}
                contract_lines = []
                order_lines = []
                alert = 1
                
                if offer.contract_id:
                    contract_offer = offer.contract_id
                    for contract_line in offer.contract_id.lines_ids:
                        ctto_line_ = self.clean_contract_detail_line(cr,uid,contract_line,context)
                        if ctto_line_:
                            data = self.create_contract(cr, uid, ctto_line_, context=context)
                            data_ctto = {
                                    ctto_line_['line_product']: data
                                    }
                            data_contract_line.update(data_ctto)
                            
                     #agregando las lineas a partir del suplemnto de extensión
                    spt_extension_ids = [s.id for s in contract_offer.supplement_ids if s.supplement_amount == 'extension']
                    contract_offer_lines = [l for l in contract_offer.lines_ids]
                    if spt_extension_ids:
                        for s in self.pool.get('df.contract').browse(cr, uid, spt_extension_ids, context):
                            for s_line in s.lines_ids:
                                if s_line.line_product.id not in [line.line_product.id for line in contract_offer_lines]:
                                    line_name = s_line.name
                                    if line_name == False:
                                        line_name = self.pool.get("ir.sequence").next_by_id(cr, uid, s_line.id)
                                    data_ext = {
                                            "contract_quantity": s_line.quantity,
                                            "contract_price": s_line.price,
                                            "contract_amount": s_line.amount,
                                            'contract_product_id': s_line.line_product.id,
                                            'contract_currency_id': s_line.currency_id.id,
                                            'contract_line_id':s_line.id
                                        }
                                    data_ctto = {s_line.line_product.id: data_ext}
                                    data_contract_line.update(data_ctto)
                
                for line in offer.order_line:
                    
                    alert_message = ''
                    if line.product_qty < 0:
                        alert_message = _("Adjust your product quantities line. Your product quantities line could not be smaller than 0.")
                        alert = -1
                    if line.product_qty == 0:
                        alert_message = _("Adjust your product quantities line or delete this line. Your product quantities line could not be 0.")
                        alert = 0
                        
                    data_order = self.create_order_line(cr, uid, line, alert, alert_message, context=context)
                        
                    order_lines.append(data_order)
                    
                    if line.product_id.id in amounts_by_product:
                        amount_total = amounts_by_product.get(line.product_id.id)
                    else:
                        amount_total = reduce(lambda x, y: x + ((y['product_qty']) * y['price_unit']),
                                              filter(lambda l: l.product_id.id == line.product_id.id, offer.order_line),
                                              0)
                        amounts_by_product.update({line.product_id.id: amount_total})
                    
                    message = _("Accepted")
                    diference = 0.0
                    if data_order['product_id'] in data_contract_line:
                        diference = (data_contract_line[data_order['product_id']]['contract_amount'] - (amount_total))
                        if diference < 0:
                            message = _("Adjust your product quantities, the total amount could not be more than %s." % data_contract_line[data_order['product_id']]['contract_amount'])
                            inconsistencies = True
                        if diference > 0 and alert == -1:
                            message = _("Adjust your product quantities, it could not be smaller than 0 in any of the product lines.")
                            inconsistencies = True
                        if diference > 0 and alert == 0:
                            message = _("Adjust your product quantities, it could not be 0 in any of the product lines.")
                            inconsistencies = True
                            
                        data_contract = self.create_contract_line(cr, uid, data_contract_line, amount_total, diference, message, alert, data_order, context=context)
                        
                        order_lines[len(order_lines) - 1]['contract_line_id'] = data_contract_line[data_order['product_id']]['contract_line_id']
                    else:
                        message = _("Must delete this product into the offer lines, it does not exist in contract lines.")
                        inconsistencies = True
                        data_contract = self.create_contract_line(cr, uid, data_contract_line, amount_total, diference, message, alert, data_order, context=context)
                        
                    
                    
                    if contract_lines:
                        if data_order['product_id'] in contract:
                            pass
                        else:
                            contract_lines.append(data_contract)
                            contract.append(data_order['product_id'])
                    else:
                        contract_lines.append(data_contract)
                        contract.append(data_order['product_id'])
                    
                                                       
#                    if contract_lines:
#                        for l in contract_lines:
#                            if l['product_id'] == data_contract['product_id']:
#                                continue
#                            else:
#                                contract_lines.append(data_contract)
#                    else:
##                        for l in data_contract:
##                            if data_order['product_id'] == l['product_id']:
##                                continue
##                            else:
#                        contract_lines.append(data_contract)                       
                        
                        
                if 'contract_lines_ids' in fields:
                    res.update({'contract_lines_ids': contract_lines})
                if 'order_lines_ids' in fields:
                    res.update({'order_lines_ids': order_lines})
            if 'inconsistencies' in fields:
                res.update({'inconsistencies': inconsistencies})
        return res
    
    def create_contract(self, cr, uid, ctto_line_, context=None):

        data = {
#            ctto_line_['line_product']: {
                "contract_quantity": ctto_line_['quantity'],
                "contract_price": ctto_line_['price'],
                "contract_amount": ctto_line_['amount'],
                'contract_product_id': ctto_line_['line_product'],
                'contract_currency_id': ctto_line_['currency_id'],
                'contract_line_id':ctto_line_['contract_line_id']
#                }
            }
        return data
    
    def create_contract_line(self, cr, uid, data_contract_line, amount_total, diference, message, alert, data_order, context=None):
        
        data = {
            'contract_line_quantity': data_contract_line[data_order['product_id']]['contract_quantity'] if data_order['product_id'] in data_contract_line else 0,
            'contract_line_amount': data_contract_line[data_order['product_id']]['contract_amount'] if data_order['product_id'] in data_contract_line else 0,
            'amount_total': ((amount_total)) if amount_total else 0,
            'dif_line_amount': diference if diference else 0,
            'status_message': message,
            'alert': alert,
            'product_id': data_order['product_id'],
            'product_price': data_order['product_price'],
        }
        return data
    
    def create_order_line(self, cr, uid, line, alert, alert_message, context=None):

        data = {
            'alert': alert,
            'alert_message': alert_message,
            'purchase_line_id': line.id,
            'product_name': line.product_id.name,
            'product_id': line.product_id.id,
            'product_price': line.price_unit,
            'purchase_line_quantity': line.product_qty,
            'purchase_line_amount': line.product_qty * line.price_unit,
            'line_quantity': line.product_qty,
            'line_amount': line.product_qty * line.price_unit,
        }
        return data
    
#    def action_reset_validate(self, cr, uid, ids, context=None):
#        
#        order_memory = self.browse(cr, uid, ids[0], context)
#        
#        lines = []
#        
#        if order_memory:
#            if order_memory.order_id:
#                order = self.pool.get("sale.order").browse(cr, uid, order_memory.order_id, context)
#                for line in order.lines_ids:
#                    data = data = clean_contract_detail_line(self,cr,uid,line.id,context)
#                    if data != False:
#                        lines.append(data)
#            for line in order_memory.lines_ids:
#                lines.append((2, line.id))
#            
#        self.write(cr, uid, ids[0], {'lines_ids': lines})
#        return True
                 
    def action_validate(self, cr, uid, ids, context=None):
        inconsistencies = True
        inconsistencies = self.compute_advance_lines(cr, uid, ids, context)
        if inconsistencies:
            return
        
        wf_service = netsvc.LocalService("workflow")
        
        model_purchase = self.pool.get("purchase.order")
        obj_memory = self.browse(cr, uid, ids[0], context)
        
        order = []
        order_lines = []
        memory_order_lines = []
        unlink_order_lines = []
        
        order = model_purchase.browse(cr, uid, obj_memory.offer_id, context)
        order_lines = [line.id for line in order.order_line] or []
        memory_order_lines = [line.purchase_line_id for line in obj_memory.order_lines_ids] or []
        lines_dif = Set(order_lines).difference(memory_order_lines)
        
        if lines_dif:
            for l in lines_dif:
                unlink_order_lines.append(l)

#        contract = {
#                    'contract_id':order.contract_id
#                    }
#        self.pool.get("purchase.order").write(cr, uid, [order.id], contract)
           
        self.pool.get("purchase.order.line").unlink(cr, uid, unlink_order_lines)                    

        for line in obj_memory.order_lines_ids:
            if line.purchase_line_id not in lines_dif:
                data = self.action_validate_line(cr, uid, line, obj_memory, context=context)
                
                self.pool.get("purchase.order.line").write(cr, uid, [line.purchase_line_id], data)
            else:
                pass
            
        wf_service.trg_validate(uid, 'purchase.order', obj_memory.offer_id, 'purchase_confirm', cr)
        
        return {'type':'ir.actions.act_window_close'}
    
    def action_validate_line(self, cr, uid, line, obj_memory, context=None):
        
        data = {
            "name": line.product_name,
            "product_qty":line.purchase_line_quantity,
            "product_id":line.product_id.id,
            "price_unit": line.product_price,
#            'id':line.purchase_line_id,
            'order_id': obj_memory.offer_id,
            'contract_line_id': line.contract_line_id,
        }
        return data
    
    def compute_advance_lines(self, cr, uid, ids, context=None):
        if context is None: 
            context = {'lang': self.pool.get('res.users').browse(cr, uid, [uid], context=context)[0].context_lang}
            
        if not ids:
            return True
        if isinstance(ids, (int, long)):
            ids = [ids]
            
        offer_obj = self.pool.get('purchase.order')
        memory_ctto = self.pool.get('df.purchase.make.contract.relation.line')
        memory_offer = self.pool.get('df.purchase.make.contract.relation.line.order')
        offer_ids = context and context.get('active_ids', []) or []
        this = self.browse(cr, uid, ids[0], context=context)
        inconsistencies = this.inconsistencies
        
        alert = 1
        res = {} 
        
        for offer in offer_obj.browse(cr, uid, offer_ids, context=context):
            data_ctto = {}
            data_contract_line = {}
            amounts_by_product = {}
            contract_lines = []
            offer_lines = []
            
            if offer.contract_id:
                contract_offer = offer.contract_id
                for contract_line in offer.contract_id.lines_ids:
                    ctto_line_ = self.clean_contract_detail_line(cr,uid,contract_line,context)
                    if ctto_line_:
                        data = self.create_contract(cr, uid, ctto_line_, context=context)
                        data_ctto = {
                                     ctto_line_['line_product']: data
                                     }
                        data_contract_line.update(data_ctto)
                        
                
                #Data contratos con suplementos hijos
                spt_extension_ids = [s.id for s in contract_offer.supplement_ids if s.supplement_amount == 'extension']
                contract_offer_lines = [l for l in contract_offer.lines_ids]
                if spt_extension_ids:
                    for s in self.pool.get('df.contract').browse(cr, uid, spt_extension_ids, context):
                        for s_line in s.lines_ids:
                            if s_line.line_product.id not in [line.line_product.id for line in contract_offer_lines]:
                                line_name = s_line.name
                                if line_name == False:
                                    line_name = self.pool.get("ir.sequence").next_by_id(cr, uid, s_line.id)
                                data_ext = {
                                        "contract_quantity": s_line.quantity,
                                        "contract_price": s_line.price,
                                        "contract_amount": s_line.amount,
                                        'contract_product_id': s_line.line_product.id,
                                        'contract_currency_id': s_line.currency_id.id,
                                        'contract_line_id':s_line.id
                                    }
                                data_ctto = {s_line.line_product.id: data_ext}
                                data_contract_line.update(data_ctto)
            
            order_lines = [line.product_id.id for line in this.order_lines_ids] or []
            # eliminando la linea de contrato cuyo producto no se encuentra en las lineas de la oferta
            for line in this.contract_lines_ids:
                if not line.product_id.id in order_lines:
                    contract_lines.append((3, line.id))

            order_lines = Set(order_lines).difference(data_contract_line.keys())
            inconsistencies = True if order_lines else False
            
            for line in this.order_lines_ids:
                if line.product_id.id in amounts_by_product:
                    amount_total = amounts_by_product.get(line.product_id.id)
                else:
                    amount_total = reduce(lambda x, y: x + ((y.purchase_line_quantity) * y.product_price),
                                          filter(lambda l: l.product_id.id == line.product_id.id, this.order_lines_ids),
                                          0)
                    amounts_by_product.update({line.product_id.id: amount_total})

                alert_message = ''
                if line.purchase_line_quantity < 0:
                    alert_message = _("Adjust your product quantities line. Your product quantities line could not be smaller than 0.")
                    alert = -1
                if line.purchase_line_quantity == 0:
                    alert_message = _("Adjust your product quantities line or delete this line. Your product quantities line could not be 0.")
                    alert = 0
                moffer_ids = memory_offer.search(cr, uid, [('parent_id', '=', this.id), ('product_id', '=', line.product_id.id), ('purchase_line_quantity', '=', line.purchase_line_quantity)], context=context)
                offer_lines.append((1, moffer_ids[0], {'alert_message': alert_message, 'alert': alert}))
                
                message = _("Accepted")
                
                if line.product_id.id in data_contract_line:
                    diference = (data_contract_line[line.product_id.id]['contract_amount'] - (amount_total))
                    if diference < 0:
                        message = _("Adjust your product quantities, the total amount could not be more than %s." % data_contract_line[line.product_id.id]['contract_amount'])
                        inconsistencies = True
                    if diference > 0 and alert == -1: #or diference > 0 and alert == -1:
                        message = _("Adjust your product quantities, it could not be smaller than 0 in any of the product lines.")
                        inconsistencies = True
                    if diference > 0 and alert == 0:
                        message = _("Adjust your product quantities, it could not be 0 in any of the product lines.")
                        inconsistencies = True

                    mctto_ids = memory_ctto.search(cr, uid, [('parent_id', '=', this.id),('product_id', '=', line.product_id.id)], context=context)
                    contract_lines.append((1, mctto_ids[0], {'amount_total': ((amount_total)), 'dif_line_amount':diference, 'status_message': message, 'alert': alert}))
        
        self.write(cr, uid, ids[0], {'contract_lines_ids': contract_lines, 'inconsistencies': inconsistencies, 'order_lines_ids': offer_lines}, context=context)
        return inconsistencies
        
         
    _columns = {
        'inconsistencies': fields.boolean('inconsistencies', invisible=True, readonly=True),
        'offer_id':fields.integer('Offer Id'),
        'contract_id':fields.integer("Contract Id", required=False),
        'contract_lines_ids': fields.one2many('df.purchase.make.contract.relation.line', 'parent_id', 'Contract_Detail lines', priority=1),
        'order_lines_ids': fields.one2many('df.purchase.make.contract.relation.line.order', 'parent_id', 'Offer Detail lines', help="Update the selected quantity of the offer detail lines that you will include in the order and delete the other ones.", priority=2),
    }
    
    _defaults = {
        'inconsistencies': False,
    }
    
df_purchase_make_contract_relation()

class df_sale_make_contract_relation_line(osv.osv_memory):

    _name = 'df.purchase.make.contract.relation.line'
    _rec_name = 'product_id'
    
    _description = 'Detail lines of the purchase contract'

    def _amount_line(self, cr, uid, ids, field_name, arg, context=None):

        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            price = line.product_price * line.contract_line_quantity
            res[line.id] = price
        return res
    
    _columns = {
        'parent_id': fields.many2one('df.purchase.make.contract.relation', '', ondelete='cascade', required=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'product_name': fields.char('Product', size=64, readonly=True),
        'product_price': fields.float('Price', readonly=True),
        'contract_line_quantity': fields.integer('Quantity Available', readonly=True),
        'contract_line_amount': fields.function(_amount_line, string='Amount', digits_compute= dp.get_precision('Purchase Price')),
        'amount_total': fields.float('Total Amount Selected', readonly=True),
        'dif_line_amount': fields.float('Diference Amount', readonly=True),
        'contract_line_id':fields.integer('Contract Line Id', readonly=True),
        'alert': fields.integer('Alert', invisible=True, readonly=True),
        'status_message': fields.char('Status Message', size=512, readonly=True),
    }
    _constraints = {
    }
    _sql_constraints = {
    }
    _defaults = {
    }
    
df_sale_make_contract_relation_line()

class df_sale_make_contract_relation_line_order(osv.osv_memory):

    _name = 'df.purchase.make.contract.relation.line.order' 
    _rec_name = 'product_id'
    
    _description = 'Detail lines of the purchase offer'
    
    def _amount_line(self, cr, uid, ids, field_name, arg, context=None):

        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            price = line.product_price * line.purchase_line_quantity
            res[line.id] = price
        return res
    
    def onchange_line_quantity(self, cr, uid, ids, purchase_line_quantity, product_price, context = None):
        res = {}
        amount = 0
        if purchase_line_quantity and product_price:
            amount = purchase_line_quantity * product_price
            res = {
                'purchase_line_quantity': purchase_line_quantity,
                'product_price': product_price,
                'purchase_line_amount': amount,
           }
        return res
        
    _columns = {
        'parent_id': fields.many2one('df.purchase.make.contract.relation', '', ondelete='cascade', required=True),
        'contract_line_id': fields.integer('contract line id', readonly=True),
        'purchase_line_id':fields.integer('Purchase Line Id', readonly=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'product_name': fields.char('Product', size=64, readonly=True),
        'product_price': fields.float('Price', readonly=True),
        'line_quantity': fields.integer('Quantity', readonly=True),
        'purchase_line_quantity': fields.integer('Quantity Selected'),
        'line_amount': fields.float('Amount', readonly=True),
        'purchase_line_amount': fields.function(_amount_line, string='Amount Selected', digits_compute= dp.get_precision('Amount Line'), readonly=True),
        'alert_message': fields.char('Alert Message', size=512, readonly=True),
        'alert': fields.integer('Alert', invisible=True, readonly=True),
    }
    
df_sale_make_contract_relation_line_order()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
