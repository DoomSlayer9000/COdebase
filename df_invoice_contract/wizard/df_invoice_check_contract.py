# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
import time
import netsvc
from datetime import datetime,date,timedelta
import df_contract.df_contract
import decimal_precision as dp
from sets import Set


class df_account_invoice_line(osv.osv):
    _name = "account.invoice.line"
    _inherit = "account.invoice.line"
    
    _columns = {
                "contract_line_id": fields.many2one('df.contract.detail_line', 'Contract Detail Line')
                }

df_account_invoice_line()

class df_account_invoice(osv.osv):
    
    _inherit = 'account.invoice'
    _description = 'Invoice'
    
#    def action_move_create(self, cr, uid, ids, context=None):
#        if context is None:
#            context = {}
#        context.update({'active_ids': ids})
#        
#        invoice = self.browse(cr, uid, ids[0], context=context)
#        
#        if isinstance(ids, (int, long)):
#            ids = [ids]
#        
#        if invoice.contract_id.id==False:
#            raise osv.except_osv(_("Error !"),
#                                 _("You cannot process an invoice without contract reference."))
#            
#        if not invoice.invoice_line:
#            raise osv.except_osv(_("Error !"),
#                                 _("You cannot validate an invoice without detail lines."))
#        # obtain the view model
#        data_obj = self.pool.get('ir.model.data')
#        data_id = data_obj._get_id(cr, uid, 'df_invoice_contract', 'view_invoice_contract_relation_form')
#        value = {}
#        # retrieve the associated view
#        view_id = False
#        if data_id:
#            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
#        # create the respectie action wizard that must be launched
#        for case in self.browse(cr, uid, ids):
#            context.update({'active_id': case.id})
#            value = {
#                    'name':_("Validate detail lines"),
#                    'view_mode':'form',
#                    'view_type': 'form',
#                    'res_model': 'df.invoice.check.contract.relation',
#                    'view_id': False,
#                    'context': context,
#                    'views': [(view_id, 'form')],
#                    'type': 'ir.actions.act_window',
#                    'target': 'new',
#                    'nodestroy': True
#                    }
#        return value
    
    
    def invoice_open(self, cr, uid, ids, context=None):
        
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        
        invoice = self.browse(cr, uid, ids[0], context=context)
        
        context.update({'type': invoice.type})
        
        if isinstance(ids, (int, long)):
            ids = [ids]
        
        if invoice.contract_id.id==False:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process an invoice without contract reference."))
            
        if not invoice.invoice_line:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot validate an invoice without detail lines."))
        # obtain the view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_invoice_contract', 'view_invoice_contract_relation_form')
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
                    'res_model': 'df.invoice.check.contract.relation',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'nodestroy': True
                    }
        return value
    
df_account_invoice()


class df_invoice_check_contract_relation(osv.osv_memory):

    _name = 'df.invoice.check.contract.relation'
    _description = 'Details of the sale offer and contract'
    _rec_name = 'contract_id'
    
    def clean_contract_detail_line(self, cr, uid, contract_line, context=None):
        if contract_line:
            data = self.contract_detail_line(cr, uid, contract_line, context)
            
#            if contract_line.sale_order_lines_ids:
#                for offer_line in contract_line.sale_order_lines_ids:
#                    if offer_line.state in ['confirmed']:
#                        data['quantity'] = data['quantity'] - offer_line.product_uom_qty
#                        
#                        if data['quantity'] <= 0:
#                            return False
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
        """
        This function gets default values
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: List of fields for default value
        @param context: A standard dictionary for contextual values

        @return : default values of fields.
        """
        inconsistencies = False
        invoice_obj = self.pool.get('account.invoice')
        invoice_ids = context and context.get('active_ids', []) or []
        res = super(df_invoice_check_contract_relation, self).default_get(cr, uid, fields, context=context)
        for invoice in invoice_obj.browse(cr, uid, invoice_ids, context=context):
            if 'invoice_id' in fields:
                res.update({'invoice_id': invoice.id or 0})
            if 'contract_id' in fields:
                res.update({'contract_id': invoice.contract_id.id or 0})
            if 'contract_lines_ids' in fields or 'invoice_lines_ids' in fields:
                data_ctto = {}
                data_ctto_line = {}
                data_contract_line = {}
                data_contract = {}
                contract = []
                data_invoice = {}
                amounts_by_product = {}
                contract_lines = []
                invoice_lines = []
                alert = 1
                
                if invoice.contract_id:
                    contract_invoice = invoice.contract_id
                    for contract_line in invoice.contract_id.lines_ids:
                        ctto_line_ = self.clean_contract_detail_line(cr, uid, contract_line, context)
                        if ctto_line_:
                            data = self.create_contract(cr, uid, ctto_line_, context=context)
                            data_ctto = {
                                    ctto_line_['line_product']: data
                                    }
                            data_contract_line.update(data_ctto)
                    
                    #agregando las lineas a partir del suplemnto de extensión
                    spt_extension_ids = [s.id for s in contract_invoice.supplement_ids if s.supplement_amount == 'extension']
                    contract_invoice_lines = [l for l in contract_invoice.lines_ids]
                    if spt_extension_ids:
                        for s in self.pool.get('df.contract').browse(cr, uid, spt_extension_ids, context):
                            for s_line in s.lines_ids:
                                if s_line.line_product.id not in [line.line_product.id for line in contract_invoice_lines]:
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
                
                for line in invoice.invoice_line:
                    diff = {}
                    alert_message = ''
                    if line.quantity < 0:
                        alert_message = _("Adjust your product quantities line. Your product quantities line could not be smaller than 0.")
                        alert = -1
                    if line.quantity == 0:
                        alert_message = _("Adjust your product quantities line or delete this line. Your product quantities line could not be 0.")
                        alert = 0
                        
                    data_invoice = self.create_invoice_line(cr, uid, line, alert, alert_message, context=context)
                        
                    invoice_lines.append(data_invoice)
                    
                    if line.product_id.id in amounts_by_product:
                        amount_total = amounts_by_product.get(line.product_id.id)
                    else:
                        amount_total = reduce(lambda x, y: x + ((y['quantity']) * y['price_unit']),
                                              filter(lambda l: l.product_id.id == line.product_id.id, invoice.invoice_line),
                                              0)
                        amounts_by_product.update({line.product_id.id: amount_total})
                    
                    message = _("Accepted")
                    diference = 0.0
                    
                    if data_invoice['product_id'] in data_contract_line:
                        diference = data_contract_line[data_invoice['product_id']]['contract_amount'] - amount_total
                        if diference < 0:
                            message = _("Adjust your product quantities, the total amount could not be more than %s." % data_contract_line[data_invoice['product_id']]['contract_amount'])
                            inconsistencies = True
                        if diference > 0 and alert == -1:
                            message = _("Adjust your product quantities, it could not be smaller than 0 in any of the product lines.")
                            inconsistencies = True
                        if diference > 0 and alert == 0:
                            message = _("Adjust your product quantities, it could not be 0 in any of the product lines.")
                            inconsistencies = True
                            
                        data_contract = self.create_contract_line(cr, uid, data_contract_line, amount_total, diference, message, alert, data_invoice, context=context)
                        invoice_lines[len(invoice_lines) - 1]['contract_line_id'] = data_contract_line[data_invoice['product_id']]['contract_line_id']
                    else:
                        message = _("Must delete this product into the invoice lines, it does not exist in contract lines.")
                        inconsistencies = True
                        data_contract = self.create_contract_line(cr, uid, data_contract_line, amount_total, diference, message, alert, data_invoice, context=context)
                    
                    if contract_lines:
                        if data_invoice['product_id'] in contract:
                            pass
                        else:
                            contract_lines.append(data_contract)
                            contract.append(data_invoice['product_id'])
                    else:
                        contract_lines.append(data_contract)
                        contract.append(data_invoice['product_id'])
                
                if 'contract_lines_ids' in fields:
                    res.update({'contract_lines_ids': contract_lines})
                if 'invoice_lines_ids' in fields:
                    res.update({'invoice_lines_ids': invoice_lines})
            if 'inconsistencies' in fields:
                res.update({'inconsistencies': inconsistencies})
            res.update({'type': invoice.type})
        return res
    
    
    def create_contract(self, cr, uid, ctto_line_, context=None):

        data = {
                "contract_quantity": ctto_line_['quantity'],
                "contract_price": ctto_line_['price'],
                "contract_amount": ctto_line_['amount'],
                'contract_product_id': ctto_line_['line_product'],
                'contract_currency_id': ctto_line_['currency_id'],
                'contract_line_id':ctto_line_['contract_line_id']
            }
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
    
    def create_invoice_line(self, cr, uid, line, alert, alert_message, context=None):

        data = {
            'alert': alert,
            'alert_message': alert_message,
            'invoice_line_id': line.id,
            'product_name': line.product_id.name,
            'product_id': line.product_id.id,
            'product_type': line.product_id.type,
            'product_price': line.price_unit,
            'invoice_line_quantity': line.quantity,
            'invoice_line_amount': line.quantity * line.price_unit,
            'line_quantity': line.quantity,
            'line_amount': line.quantity * line.price_unit,
            }
        return data

    def action_validate(self, cr, uid, ids, context=None):
        inconsistencies = True
        res = {}
        res = self.compute_advance_lines(cr, uid, ids, context)
        
        if res['inconsistencies'] and not res['to_force']:
            return
        elif res['inconsistencies'] and res['to_force']:
            pass
        
        wf_service = netsvc.LocalService("workflow")
        
        model_invoice = self.pool.get("account.invoice")
        obj_memory = self.browse(cr, uid, ids[0], context)
        
        invoice = []
        invoice_lines = []
        memory_invoice_lines = []
        unlink_invoice_lines = []
        
        invoice = model_invoice.browse(cr, uid, obj_memory.invoice_id, context)
        invoice_lines = [line.id for line in invoice.invoice_line] or []
        memory_invoice_lines = [line.invoice_line_id for line in obj_memory.invoice_lines_ids] or []
        lines_dif = Set(invoice_lines).difference(memory_invoice_lines)
        
        if lines_dif:
            for l in lines_dif:
                unlink_invoice_lines.append(l)
        self.pool.get("account.invoice.line").unlink(cr, uid, unlink_invoice_lines, context=context)
        
        for line in obj_memory.invoice_lines_ids:
            if line.invoice_line_id not in lines_dif:
                context.update({'from_contract': True})
                data = self.action_validate_line(cr, uid, line, obj_memory, context=context)
                
                self.pool.get("account.invoice.line").write(cr, uid, [line.invoice_line_id], data, context=context)
            else:
                pass
        
        wf_service.trg_validate(uid, 'account.invoice', obj_memory.invoice_id, 'invoice_open', cr)
        
        return {'type':'ir.actions.act_window_close'}
    
    def action_validate_line(self, cr, uid, line, obj_memory, context=None):
        
        data = {
            "name": line.product_name,
            "quantity":line.invoice_line_quantity,
            "product_id":line.product_id.id,
            "price_unit": line.product_price,
            #'id':line.invoice_line_id,
            'invoice_id': obj_memory.invoice_id,
            'contract_line_id': line.contract_line_id,
            }
        return data
    
    def compute_advance_lines(self, cr, uid, ids, context=None):
        if not ids:
            return True
        if isinstance(ids, (int, long)):
            ids = [ids]
        
        invoice_obj = self.pool.get('account.invoice')
        memory_ctto = self.pool.get('df.invoice.contract.relation.line')
        memory_invoice = self.pool.get('df.invoice.relation.line')
        invoice_ids = context and context.get('active_ids', []) or []
        this = self.browse(cr, uid, ids[0], context=context)
        inconsistencies = this.inconsistencies
        to_force = this.to_force
        alert = 1
        res = {}
        
        for invoice in invoice_obj.browse(cr, uid, invoice_ids, context=context):
            data_ctto = {}
            data_contract_line = {}
            amounts_by_product = {}
            contract_lines = []
            invo_lines = []
            
            if invoice.contract_id:
                contract_invoice = invoice.contract_id
                for contract_line in invoice.contract_id.lines_ids:
                    ctto_line_ = self.clean_contract_detail_line(cr, uid, contract_line, context)
                    if ctto_line_:
                        data = self.create_contract(cr, uid, ctto_line_, context=context)
                        data_ctto = {
                                ctto_line_['line_product']: data
                                }
                        data_contract_line.update(data_ctto)
                
                #Data contratos con suplementos hijos
                spt_extension_ids = [s.id for s in contract_invoice.supplement_ids if s.supplement_amount == 'extension']
                contract_invoice_lines = [l for l in contract_invoice.lines_ids]
                if spt_extension_ids:
                    for s in self.pool.get('df.contract').browse(cr, uid, spt_extension_ids, context):
                        for s_line in s.lines_ids:
                            if s_line.line_product.id not in [line.line_product.id for line in contract_invoice_lines]:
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
            
            invoice_lines = [line.product_id.id for line in this.invoice_lines_ids] or []
            # eliminando la linea de contrato cuyo producto no se encuentra en las lineas de la oferta
            for line in this.contract_lines_ids:
                if not line.product_id.id in invoice_lines:
                    contract_lines.append((3, line.id))

            invoice_lines = Set(invoice_lines).difference(data_contract_line.keys())
            inconsistencies = True if invoice_lines else False
            
            for line in this.invoice_lines_ids:
                if line.product_id.id in amounts_by_product:
                    amount_total = amounts_by_product.get(line.product_id.id)
                else:
                    amount_total = reduce(lambda x, y: x + ((y.invoice_line_quantity) * y.product_price),
                                          filter(lambda l: l.product_id.id == line.product_id.id, this.invoice_lines_ids),
                                          0)
                    amounts_by_product.update({line.product_id.id: amount_total})

                alert_message = ''
                if line.invoice_line_quantity < 0:
                    alert_message = _("Adjust your product quantities line. Your product quantities line could not be smaller than 0.")
                    alert = -1
                if line.invoice_line_quantity == 0:
                    alert_message = _("Adjust your product quantities line or delete this line. Your product quantities line could not be 0.")
                    alert = 0
                minvoice_ids = memory_invoice.search(cr, uid, [('parent_id', '=', this.id), ('product_id', '=', line.product_id.id), ('invoice_line_quantity', '=', line.invoice_line_quantity)], context=context)
                invo_lines.append((1, minvoice_ids[0], {'alert_message': alert_message, 'alert': alert}))
                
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
                    message = _("Must delete this product into the invoice lines, it does not exist in contract lines.")
                    inconsistencies = True

                    mctto_ids = memory_ctto.search(cr, uid, [('parent_id', '=', this.id),('product_id', '=', line.product_id.id)], context=context)
                    contract_lines.append((1, mctto_ids[0], {'amount_total': ((amount_total)), 'dif_line_amount':diference, 'status_message': message, 'alert': alert}))
        
#        if inconsistencies and to_force:
#            inconsistencies = False
        res = {
               'inconsistencies':inconsistencies,
               'to_force':to_force
               }
        self.write(cr, uid, ids[0],{'contract_lines_ids':contract_lines,'inconsistencies':inconsistencies,'invoice_lines_ids':invo_lines,'to_force':to_force}, context=context)
        return res
    
    _columns = {
        'inconsistencies': fields.boolean('inconsistencies', invisible=True, readonly=True),
        'invoice_id':fields.integer('Invoice Id'),
        'contract_id':fields.integer("Contract Id", required=False),
        'contract_lines_ids': fields.one2many('df.invoice.contract.relation.line', 'parent_id', 'Contract_Detail lines', priority=1),
        'invoice_lines_ids': fields.one2many('df.invoice.relation.line', 'parent_id', 'Invoice Detail lines', help="Update the selected quantity of the invoice detail lines that you will include in the invoice and delete the other ones.", priority=2),
        'to_force': fields.boolean('To Force'),
        'type': fields.selection([
            ('out_invoice', 'Customer Invoice'),
            ('in_invoice', 'Supplier Invoice'),
            ('out_refund', 'Customer Refund'),
            ('in_refund', 'Supplier Refund'),
            ], 'Type', select=True, change_default=True, invisible=True),
    }
    
    _defaults = {
        'inconsistencies': False,
        }
    
df_invoice_check_contract_relation()

class df_invoice_contract_relation_line(osv.osv_memory):

    _name = 'df.invoice.contract.relation.line'
    _rec_name = 'product_id'
    
    _description = 'Detail lines of the sale contract'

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
        'parent_id': fields.many2one('df.invoice.check.contract.relation', '', ondelete='cascade', required=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'product_name': fields.char('Product', size=64, readonly=True),
        'product_price': fields.float('Price', readonly=True),
        'contract_line_quantity': fields.float('Quantity Available', readonly=True),
        'contract_line_amount': fields.function(_amount_line, string='Amount', digits_compute= dp.get_precision('Sale Price')),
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
    
df_invoice_contract_relation_line()

class df_invoice_relation_line(osv.osv_memory):

    _name = 'df.invoice.relation.line' 
    _rec_name = 'product_id'
    
    _description = 'Detail lines of the sale invoice'
    
    def _amount_line(self, cr, uid, ids, field_name, arg, context=None):

        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            price = line.product_price * line.invoice_line_quantity
            res[line.id] = price
        return res
    
    def onchange_line_quantity(self, cr, uid, ids, invoice_line_quantity, product_price, context = None):
        res = {}
        amount = 0
        if invoice_line_quantity and product_price:
            amount = invoice_line_quantity * product_price
            res = {
                'invoice_line_quantity': invoice_line_quantity,
                'product_price': product_price,
                'invoice_line_amount': amount,
                }
        return {'value': res}
        
    _columns = {
        'parent_id': fields.many2one('df.invoice.check.contract.relation', '', ondelete='cascade', required=True),
        'contract_line_id': fields.integer('contract line id', readonly=True),
        'invoice_line_id':fields.integer('Sale Line Id', readonly=True),
        'product_id': fields.many2one('product.product', 'Product', readonly=True),
        'product_type': fields.char('Product Type', size=64),
        'product_name': fields.char('Product', size=64, readonly=True),
        'product_price': fields.float('Price', readonly=True),
        'line_quantity': fields.float('Quantity', readonly=True),
        'invoice_line_quantity': fields.float('Quantity Selected'),
        'line_amount': fields.float('Amount', readonly=True),
        'invoice_line_amount': fields.function(_amount_line, string='Amount Selected', digits_compute= dp.get_precision('Amount Line'), readonly=True),
        'alert_message': fields.char('Alert Message', size=512, readonly=True),
        'alert': fields.integer('Alert', invisible=True, readonly=True),
    }
    
df_invoice_relation_line()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
