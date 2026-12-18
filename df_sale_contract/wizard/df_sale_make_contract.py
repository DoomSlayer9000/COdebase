# -*- coding: utf-8 -*-


from osv import fields, osv
from tools.translate import _
import time
import netsvc
from datetime import datetime,date,timedelta
import df_contract.df_contract
import decimal_precision as dp
from sets import Set


class df_sale_make_contract(osv.osv_memory):
    """ Make contract form sale """

    _name = 'df.sale.make.contract'
    _description = 'Make contract form sale'
    
    def onchange_contract_parent_id(self, cr, uid, ids, contract_parent_id, context = None):       
        res = {}
        if contract_parent_id:
            parent_obj = self.pool.get('df.contract').browse(cr, uid, contract_parent_id, context=context)  
            res['filing_date']= parent_obj.filing_date
            res['validity_date']= parent_obj.validity_date               
            
        return {'value': res }
        
    def onchange_contract_type(self, cr, uid, ids, contract_type, context = None):       
            res = {}
            if contract_type:
                res['contract_parent_id']= ''
                res['supplement_validity']= False
                res['supplement_amount']= ''
                res['filing_date']= ''
                res['validity_date']= ''               
                
            return {'value': res }

    def make_contract(self, cr, uid, ids, context=None):
        """
        This function create Contract from on given Offer.
        """
        wf_service = netsvc.LocalService("workflow")
        contract_create_id = self.pool.get('df.contract')
        sale_order_line_id = self.pool.get('sale.order.line')
        sale_order = self.pool.get("sale.order").browse(cr, uid, context['active_id'], context)
        res_partner_id = self.pool.get('res.partner')
        cur_obj = self.pool.get('res.currency')      
        obj = self.browse(cr, uid, ids[0], context)
        
        if not obj.contract_type:
            raise osv.except_osv('Warning !', 
                 _('You must specicate a contract type.'))
        
        if context is None:
            context = {}
        
        if context.get('active_id', False):
            
            new_ids = []
            order_lines = sale_order.order_line
            
            partner_ids = []
        
            for line in order_lines:
                partner_id = line.line_partner_id.id
                if not partner_id in partner_ids:
                    partner_ids.append(partner_id)
            
            for partner_id in partner_ids:
                
                lines_ids = sale_order_line_id.search(cr, uid, [('line_partner_id', '=', partner_id),('order_id','=',sale_order.id)])
        
                lines_to_create = []
                
                for line in sale_order_line_id.browse(cr, uid, lines_ids, context):
                    
                    data = self.create_contract_line(cr, uid, line, sale_order, context=context)
                    
                    lines_to_create.append((0, 0, data))
        
                res = self.create_contract_proform(cr, uid, partner_id, lines_to_create, obj, sale_order, context=context)
                context.update({'type': obj.contract_type})
                contract_id = contract_create_id.create(cr, uid, res, context=context)
                
                if obj.contract_type=='fcontract':
                    type_prof = _('Frame Contract')
                elif obj.contract_type=='contract':
                    type_prof = _('Contract')
                else:
                    type_prof = _('Supplement')
                
                message = _("Created %s from Offer %s, go to the Procurement menu to manage it.") % (type_prof, res['name'])
                self.pool.get("sale.order").log(cr, uid, sale_order.id, message)
                self.pool.get("sale.order").write(cr, uid, sale_order.id, {'contract_converted':True,'contract_id':contract_id,'contract_type':obj.contract_type}, context=context)
#                wf_service.trg_validate(uid, 'sale.order', sale_order.id, 'order_contract_done', cr)
                
#                self.pool.get('sale.order.line').write(cr, uid, [l.id for l in  sale_order.order_line], {'state': 'done'})
        
        return {'type':'ir.actions.act_window_close'}
    
    def create_contract_proform(self, cr, uid, partner_id, lines_to_create, obj, sale_order, context=None):
        
#        proform = contract_create_id.search(cr, uid, [('name', '=', sale_order.name)])
#        if proform:
#                raise osv.except_osv(_("Error !"),
#                                     _("This offer was converted in proform."))
                    
        res = {
            'partner_id': partner_id,
            'partner_address_id': sale_order.partner_order_id.id,
            'name': sale_order.name,
#            'number': proform_number,
            'user_id': uid,
            'client_ref': sale_order.client_order_ref,
            'parent_id': obj.contract_parent_id.id,
            'type': obj.contract_type,
            'supplement_validity': obj.supplement_validity,
            'supplement_amount': obj.supplement_amount or 'execution',
            'filing_date': obj.filing_date if obj.filing_date else date.today().strftime('%Y-%m-%d'),
            'validity_date': obj.validity_date if obj.validity_date else (date.today()+timedelta(365)).strftime('%Y-%m-%d'),
            'sales': True,
            'state': 'draft',
            'lines_ids': lines_to_create,
            'pricelist_id': sale_order.pricelist_id.id,
            'origin': sale_order.name,
            'account_analytic_id': sale_order.project_id.id if sale_order.project_id else False,
        }
        return res
    
    def create_contract_line(self, cr, uid, line, sale_order, context=None):
        
        data = {
            'line_product': line.product_id.id,
            'price': line.price_unit,
            'currency_id': sale_order.pricelist_id.currency_id.id,
            'amount': line.product_uom_qty * line.price_unit,
            'quantity': line.product_uom_qty,
#            'description': line.notes if line.notes!=False else ' ',
            'description': line.name,
            'account_analytic_id': line.account_analytic_id.id if line.account_analytic_id else False,
        }
        return data

    _columns = {
        'contract_type': fields.selection(df_contract.df_contract.AVAILABLE_TYPES, 'Contract Type', help="Type is used to separate different types of contract"),
        'contract_parent_id': fields.many2one('df.contract', 'Parent Contract', domain=[('state', '=', 'active'), ('sales', '=', True)]),
        'supplement_validity': fields.boolean('Update Parent Validity Date'),
        'supplement_amount': fields.selection([
                ('execution', 'Execution'),
                ('extension', 'Extension'),
                ('reduction', 'Reduction'),
            ], 'Supplement Contract Type'),
        'filing_date': fields.date('Start Date'),
        'validity_date': fields.date('Initial End Date'),     
    }
    
df_sale_make_contract()

class df_sale_make_contract_relation(osv.osv_memory):

    _name = 'df.sale.make.contract.relation'
    _description = 'Details of the sale offer and contract'
    _rec_name = 'contract_id'
    
    def clean_contract_detail_line(self,cr,uid, contract_line, context=None):
        if contract_line:
            data = self.contract_detail_line(cr,uid,contract_line,context)
            
            if contract_line.sale_order_lines_ids:
                for offer_line in contract_line.sale_order_lines_ids:
                    if offer_line.state in ['confirmed']:
                        data['quantity'] = data['quantity'] - offer_line.product_uom_qty
                        
                        if data['quantity'] <= 0:
                            return False
                    
            data['quantity_selected'] = data['quantity']
            data['amount'] = data['quantity'] * data['price']
            return data
        else:
            return False
    
    def contract_detail_line(self, cr, uid, contract_line, context=None):
        spt_ids = [s.id for s in contract_line.line_id.supplement_ids]
        supplement_obj = self.pool.get("df.contract").browse(cr, uid, spt_ids, context) if spt_ids else False
        data = {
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
                            data['quantity'] = quantity
                            data['amount'] = quantity * contract_line.price
                if s.supplement_amount == 'extension':
                    for s_line in s.lines_ids:
                        if product == s_line.line_product.id:
                            quantity += s_line.quantity
                            data['quantity'] = quantity
                            data['amount'] = quantity * contract_line.price 
                if s.supplement_amount == 'reduction':
                    for s_line in s.lines_ids:
                        if product == s_line.line_product.id:
                            quantity -= s_line.quantity
                            data['quantity'] = quantity
                            data['amount'] = quantity * contract_line.price
        return data
    
    def default_get(self, cr, uid, fields, context=None):

        inconsistencies = False
        offer_obj = self.pool.get('sale.order')
        offer_ids = context and context.get('active_ids', []) or []
        res = super(df_sale_make_contract_relation, self).default_get(cr, uid, fields, context=context)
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
                    spt_ids = [s.id for s in contract_offer.supplement_ids if s.state == 'active']
                    for contract_line in contract_offer.lines_ids:
                        ctto_line_ = self.clean_contract_detail_line(cr,uid,contract_line,context)
                        if ctto_line_:
                            data = self.create_contract(cr, uid, ctto_line_, spt_ids, context=context)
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
                    diff = {}
                    alert_message = ''
                    if line.product_uom_qty < 0:
                        alert_message = _("Adjust your product quantities line. Your product quantities line could not be smaller than 0.")
                        alert = -1
                    if line.product_uom_qty == 0:
                        alert_message = _("Adjust your product quantities line or delete this line. Your product quantities line could not be 0.")
                        alert = 0
                        
                    data_order = self.create_order_line(cr, uid, line, alert, alert_message, context=context)
                        
                    order_lines.append(data_order)
                    
                    if line.product_id.id in amounts_by_product:
                        amount_total = amounts_by_product.get(line.product_id.id)
                    else:
                        amount_total = reduce(lambda x, y: x + ((y['product_uom_qty']) * y['price_unit']),
                                              filter(lambda l: l.product_id.id == line.product_id.id, offer.order_line),
                                              0)
                        amounts_by_product.update({line.product_id.id: amount_total})
                    
                    message = _("Accepted")
                    diference = 0.0
                    
                    if data_order['product_id'] in data_contract_line:
                        diference = data_contract_line[data_order['product_id']]['contract_amount'] - amount_total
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
                
                if 'contract_lines_ids' in fields:
                    res.update({'contract_lines_ids': contract_lines})
                if 'order_lines_ids' in fields:
                    res.update({'order_lines_ids': order_lines})
            if 'inconsistencies' in fields:
                res.update({'inconsistencies': inconsistencies})
        return res
    
    def create_contract(self, cr, uid, ctto_line_, spt_ids, context=None):
#        supplement_obj = self.pool.get("df.contract").browse(cr, uid, spt_ids, context) if spt_ids else False
        data = {
            "contract_quantity": ctto_line_['quantity'],
            "contract_price": ctto_line_['price'],
            "contract_amount": ctto_line_['amount'],
            'contract_product_id': ctto_line_['line_product'],
            'contract_currency_id': ctto_line_['currency_id'],
            'contract_line_id':ctto_line_['contract_line_id']
            }
#        if supplement_obj != False:
#            quantity = ctto_line_['quantity']
#            product = ctto_line_['line_product']
#            for s in supplement_obj:
#                if s.supplement_amount == 'execution':
#                    for s_line in s.lines_ids:
#                        if product == s_line.line_product.id:
#                            quantity -= s_line.quantity
#                            data['contract_quantity'] = quantity
#                            data['contract_amount'] = quantity * ctto_line_['price']
#                if s.supplement_amount == 'extension':
#                    for s_line in s.lines_ids:
#                        if product == s_line.line_product.id:
#                            quantity += s_line.quantity
#                            data['contract_quantity'] = quantity
#                            data['contract_amount'] = quantity * ctto_line_['price'] 
#                if s.supplement_amount == 'reduction':
#                    for s_line in s.lines_ids:
#                        if product == s_line.line_product.id:
#                            quantity -= s_line.quantity
#                            data['contract_quantity'] = quantity
#                            data['contract_amount'] = quantity * ctto_line_['price']
        return data
    
    def create_contract_line(self, cr, uid, data_contract_line, amount_total, diference, message, alert, data_order, context=None):
        data = {
            'contract_line_quantity': data_contract_line[data_order['product_id']]['contract_quantity'] if data_order['product_id'] in data_contract_line else 0,
            'contract_line_amount': data_contract_line[data_order['product_id']]['contract_amount'] if data_order['product_id'] in data_contract_line else 0,
            'amount_total': amount_total if amount_total else 0,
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
            'sale_line_id': line.id,
            'product_name': line.product_id.name,
            'product_id': line.product_id.id,
            'product_price': line.price_unit,
            'sale_line_quantity': line.product_uom_qty,
            'sale_line_amount': line.product_uom_qty * line.price_unit,
            'line_quantity': line.product_uom_qty,
            'line_amount': line.product_uom_qty * line.price_unit,
            }
        return data
    
    def action_validate(self, cr, uid, ids, context=None):
        inconsistencies = True
        inconsistencies = self.compute_advance_lines(cr, uid, ids, context)
        if inconsistencies:
            return
        
        wf_service = netsvc.LocalService("workflow")
        
        model_sale = self.pool.get("sale.order")
        obj_memory = self.browse(cr, uid, ids[0], context)
        
        order = []
        order_lines = []
        memory_order_lines = []
        unlink_order_lines = []
        
        order = model_sale.browse(cr, uid, obj_memory.offer_id, context)
        order_lines = [line.id for line in order.order_line] or []
        memory_order_lines = [line.sale_line_id for line in obj_memory.order_lines_ids] or []
        lines_dif = Set(order_lines).difference(memory_order_lines)
        
        if lines_dif:
            for l in lines_dif:
                unlink_order_lines.append(l)
        self.pool.get("sale.order.line").unlink(cr, uid, unlink_order_lines)
        
        for line in obj_memory.order_lines_ids:
            if line.sale_line_id not in lines_dif:
                data = self.action_validate_line(cr, uid, line, obj_memory, context=context)
                
                self.pool.get("sale.order.line").write(cr, uid, [line.sale_line_id], data)
            else:
                pass
        
        wf_service.trg_validate(uid, 'sale.order', obj_memory.offer_id, 'order_done', cr)
        
        return {'type':'ir.actions.act_window_close'}
    
    def action_validate_line(self, cr, uid, line, obj_memory, context=None):
        
        data = {
            "name": line.product_id.name,
            "product_uom_qty":line.sale_line_quantity,
            "product_id":line.product_id.id,
            "price_unit": line.product_price,
            'id':line.sale_line_id,
            'order_id': obj_memory.offer_id,
            'contract_line_id': line.contract_line_id,
            }
        return data
    
    def compute_advance_lines(self, cr, uid, ids, context=None):
        if not ids:
            return True
        if isinstance(ids, (int, long)):
            ids = [ids]
        offer_obj = self.pool.get('sale.order')
        memory_ctto = self.pool.get('df.sale.make.contract.relation.line')
        memory_offer = self.pool.get('df.sale.make.contract.relation.line.order')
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
                spt_ids = [s.id for s in contract_offer.supplement_ids if s.state == 'active']
                for contract_line in offer.contract_id.lines_ids:
                    ctto_line_ = self.clean_contract_detail_line(cr,uid,contract_line,context)
                    if ctto_line_:
                        data = self.create_contract(cr, uid, ctto_line_, [], context=context)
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
                    amount_total = reduce(lambda x, y: x + ((y.sale_line_quantity) * y.product_price),
                                          filter(lambda l: l.product_id.id == line.product_id.id, this.order_lines_ids),
                                          0)
                    amounts_by_product.update({line.product_id.id: amount_total})

                alert_message = ''
                if line.sale_line_quantity < 0:
                    alert_message = _("Adjust your product quantities line. Your product quantities line could not be smaller than 0.")
                    alert = -1
                if line.sale_line_quantity == 0:
                    alert_message = _("Adjust your product quantities line or delete this line. Your product quantities line could not be 0.")
                    alert = 0
                moffer_ids = memory_offer.search(cr, uid, [('parent_id', '=', this.id), ('product_id', '=', line.product_id.id), ('sale_line_quantity', '=', line.sale_line_quantity)], context=context)
                offer_lines.append((1, moffer_ids[0], {'alert_message': alert_message, 'alert': alert}))
                
                message = _("Accepted")
                diference = 0.0
                
                if line.product_id.id in data_contract_line:
                    diference = data_contract_line[line.product_id.id]['contract_amount'] - amount_total
                    if diference < 0:
                        message = _("Adjust your product quantities, the total amount could not be more than %s." % data_contract_line[line.product_id.id]['contract_amount'])
                        inconsistencies = True
                    if diference > 0 and alert == -1:
                        message = _("Adjust your product quantities, it could not be smaller than 0 in any of the product lines.")
                        inconsistencies = True
                    if diference > 0 and alert == 0:
                        message = _("Adjust your product quantities, it could not be 0 in any of the product lines.")
                        inconsistencies = True
                
                    mctto_ids = memory_ctto.search(cr, uid, [('parent_id', '=', this.id),('product_id', '=', line.product_id.id)], context=context)
                    contract_lines.append((1, mctto_ids[0], {'amount_total': ((amount_total)), 'dif_line_amount':diference, 'status_message': message, 'alert': alert}))
            
                else:
                    message = _("Must delete this product into the offer lines, it does not exist in contract lines.")
                    inconsistencies = True

                    mctto_ids = memory_ctto.search(cr, uid, [('parent_id', '=', this.id),('product_id', '=', line.product_id.id)], context=context)
                    contract_lines.append((1, mctto_ids[0], {'amount_total': ((amount_total)), 'dif_line_amount':diference, 'status_message': message, 'alert': alert}))
            
        self.write(cr, uid, ids[0], {'contract_lines_ids': contract_lines, 'inconsistencies': inconsistencies, 'order_lines_ids': offer_lines}, context=context)
        return inconsistencies
    
    _columns = {
        'inconsistencies': fields.boolean('inconsistencies', invisible=True, readonly=True),
        'offer_id':fields.integer('Offer Id'),
        'contract_id':fields.integer("Contract Id", required=False),
        'contract_lines_ids': fields.one2many('df.sale.make.contract.relation.line', 'parent_id', 'Contract_Detail lines', priority=1),
        'order_lines_ids': fields.one2many('df.sale.make.contract.relation.line.order', 'parent_id', 'Offer Detail lines', help="Update the selected quantity of the offer detail lines that you will include in the order and delete the other ones.", priority=2),
    }
    
    _defaults = {
        'inconsistencies': False,
        }
    
df_sale_make_contract_relation()

class df_sale_make_contract_relation_line(osv.osv_memory):

    _name = 'df.sale.make.contract.relation.line'
    _rec_name = 'product_id'
    
    _description = 'Detail lines of the sale contract'

    def _amount_line_contract(self, cr, uid, ids, field_name, arg, context=None):

        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            price = line.product_price * line.contract_line_quantity
            res[line.id] = price
        return res
    
    _columns = {
        'parent_id': fields.many2one('df.sale.make.contract.relation', '', ondelete='cascade', required=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'product_name': fields.char('Product', size=64, readonly=True),
        'product_price': fields.float('Price', readonly=True),
        'contract_line_quantity': fields.float('Quantity Available', readonly=True),
        'contract_line_amount': fields.function(_amount_line_contract, string='Amount', digits_compute= dp.get_precision('Sale Price')),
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

    _name = 'df.sale.make.contract.relation.line.order' 
    _rec_name = 'product_id'
    
    _description = 'Detail lines of the sale offer'
    
    def _amount_line_order(self, cr, uid, ids, field_name, arg, context=None):

        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            price = line.product_price * line.sale_line_quantity
            res[line.id] = price
        return res
    
    def onchange_line_quantity(self, cr, uid, ids, sale_line_quantity, product_price, context=None):
        res = {}
        amount = 0
        if sale_line_quantity and product_price:
            amount = sale_line_quantity * product_price
            res.update({
                'sale_line_quantity': sale_line_quantity,
                'product_price': product_price,
                'sale_line_amount': amount,
                })
        return {'value': res }
        
    _columns = {
        'parent_id': fields.many2one('df.sale.make.contract.relation', '', ondelete='cascade', required=True),
        'contract_line_id': fields.integer('contract line id', readonly=True),
        'sale_line_id':fields.integer('Sale Line Id', readonly=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'product_name': fields.char('Product', size=64, readonly=True),
        'product_price': fields.float('Price', readonly=True),
        'line_quantity': fields.float('Quantity', readonly=True),
        'sale_line_quantity': fields.float('Quantity Selected'),
        'line_amount': fields.float('Amount', readonly=True),
        'sale_line_amount': fields.function(_amount_line_order, string='Amount Selected', digits_compute= dp.get_precision('Amount Line'), readonly=True),
        'alert_message': fields.char('Alert Message', size=512, readonly=True),
        'alert': fields.integer('Alert', invisible=True, readonly=True),
    }
    
df_sale_make_contract_relation_line_order()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
