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
from datetime import datetime, date, timedelta
from tools.translate import _
from lxml import etree
import tools
import re
from tools import DEFAULT_SERVER_DATE_FORMAT, DEFAULT_SERVER_DATETIME_FORMAT

import time

class df_contract_purchases_order2proform(osv.osv_memory):
    _name = 'df.contract.purchases.order2proform'
    _description = 'Make contract from purchase order'
   

    def _serie_default(self,cr, uid, context=None):
        
        sql = "select c.serie from df_contract as c "
        
        if 'parent_id' in context:
            sql = sql + " where c.parent_id = '%d'" % context['parent_id']
        
        cr.execute(sql)
        numbers = map(lambda data: data[0], cr.fetchall())
        numbers.sort()
        if len(numbers) == 0:
            max = 0
        else:
            max = numbers[len(numbers)-1]
        
        return max + 1
    
    def onchange_type(self, cr, uid, ids, type, context=None):
        
        res = {}
        var = []
        res['supplement_amount']= ''
        res['supplement_validity']= False
        res['filing_date']= ''
        res['validity_date']= ''
        
        domain = [('state', '=', 'active'),('purchases', '=', 'True')]
        contract_model = self.pool.get('df.contract')
        
        if type == 'contract' :
            domain.append(('type','=','fcontract'))
            list_contract = contract_model.search(cr, uid, domain)
            if list_contract:
                var.append((0, ''))
            for obj in contract_model.browse(cr, uid, list_contract, context):
                var.append((obj.id, obj.number))
            
        if type == 'supplement' :
            domain.append('|')
            domain.append(('type','=','fcontract'))
            domain.append(('type','=','contract'))
            list_contract = contract_model.search(cr, uid, domain)
            if list_contract:
                var.append((0, ''))
            for obj in contract_model.browse(cr, uid, list_contract, context):
                var.append((obj.id, obj.number))
           
        if var == []:
            var = ''
        res['parent_id'] = var
        
        return { 'value': res }
        

    def onchange_parent_id(self, cr, uid, ids, parent_id, context = None):       
            res = {}
            if parent_id:
                parent_obj = self.pool.get('df.contract').browse(cr, uid, parent_id, context=context)  
                res['filing_date']= parent_obj.filing_date
                res['validity_date']= parent_obj.validity_date               
                
            return {'value': res }
        
#    def onchange_type(self, cr, uid, ids, type, context = None):       
#            res = {}
#            if type:
#                res['parent_id']= ''
#                res['supplement_validity']= False
#                res['supplement_amount']= ''
#                res['filing_date']= ''
#                res['validity_date']= ''               
#                
#            return {'value': res }
        
    def onchange_supplement(self, cr, uid, ids, type, parent_id, context = None):
            res = {}
            if type == 'execution':                    
                res['supplement_validity']= False                    
                res['filing_date']= ''
                res['validity_date']= ''              
            else: 
                if parent_id:
                    parent_obj = self.pool.get('df.contract').browse(cr, uid, parent_id, context=context)  
                    res['filing_date']= parent_obj.filing_date
                    res['validity_date']= parent_obj.validity_date              
               
            return {'value': res }
      
    
    _columns = {
        'type': fields.selection([('fcontract', 'Frame Contract'), ('contract', 'Contract'), ('supplement', 'Supplement') ], 'Contract Type', help="Type is used to separate diferent types of contract"),
        'parent_id': fields.many2one('df.contract', 'Parent Contract', ),
        'supplement_validity': fields.boolean('Update Parent Validity Date'),
        'supplement_amount': fields.selection([
                ('execution', 'Execution'),
                ('extension', 'Extension'),
                ('reduction', 'Reduction'),
            ], 'Supplement Contract Amount'),
        'filing_date': fields.date('Start Date'),
        'validity_date': fields.date('Initial End Date'),
        }

    def _prepare_lines(self, cr, uid, ids, line, cur_id, context=None):
        
        data = {
            "line_product": line.product_id.id,                        
            "quantity": line.product_qty,
            "currency_id": cur_id, 
            "amount": line.product_qty * line.price_unit,                     
            "price": line.price_unit,
            "description": line.name, 
            "start_date": line.date_planned,
            "account_analytic_id":line.account_analytic_id.id                   
        }
        return data
    
    def _prepare_contract(self, cr, uid, ids, purchase_order, name, order2proform_id, contract_lines, context):
        
        pricelist_id = purchase_order.pricelist_id.id            
            
            
        data = {
            'partner_id': purchase_order.partner_id.id,
            'name': name,
            'number': name,
            'parent_id': order2proform_id.parent_id.id,
            'type': order2proform_id.type,
            'supplement_validity': order2proform_id.supplement_validity,
            'supplement_amount': order2proform_id.supplement_amount or 'execution',
            'filing_date': order2proform_id.filing_date or date.today().strftime('%Y-%m-%d'),
            'validity_date': order2proform_id.validity_date or (date.today()+timedelta(365)).strftime('%Y-%m-%d'),
            'user_id': uid,                
            'partner_address_id': purchase_order.partner_address_id.id,
            'serie':self._serie_default(cr, uid, context),
            'purchases': True,
            'state': 'draft',                    
            'lines_ids': contract_lines,
            'pricelist_id': pricelist_id,
            'origin':purchase_order.name,
            'payment_instrument': False,  
        }
        return data
    
    def _get_currency(self, cr, uid, ids, purchase_order, context=None):
        return purchase_order.pricelist_id.currency_id.id
    
    def action_apply(self, cr, uid, ids, context=None):
        """
        This function create Contract from on Offer.
        """
        obj_contract = self.pool.get("df.contract")               
        purchase_order_line_obj = self.pool.get('purchase.order.line')        
        order2proform_id = self.browse(cr, uid, ids[0], context)
        
        if context.get('active_id', False):
            purchase_order = self.pool.get("purchase.order").browse(cr, uid, context['active_id'], context) 
     
            contract_lines = []        
            contract_line = self.pool.get("df.contract.detail_line")
            
                        
            order_lines = purchase_order.order_line
            if not order_lines:
                raise osv.except_osv("Error !", "You cannot convert a proform of contract which has no line.")
                                                 
            cur_id = self._get_currency(cr, uid, ids, purchase_order, context)
            
            name = purchase_order.name
            
            contract = obj_contract.search(cr, uid, [( 'number','=', name)])            
            if contract:
                name = name + '_1'
            
            for line in order_lines:
                
                data_lines = self._prepare_lines(cr, uid, ids, line, cur_id, context)
               
                contract_lines.append((0, 0, data_lines))
                
            data_contract = self._prepare_contract(cr, uid, ids, purchase_order, name, order2proform_id, contract_lines, context)
            contract_id = obj_contract.create(cr, uid, data_contract, context=context)
            
            self.pool.get("purchase.order").write(cr, uid, purchase_order.id, {'convert':True, 'contract_id':contract_id}, context=context)
                        
            message = _("Created Proform of Contract from Offer %s, go to the Procurement menu to manage it") % name
            
            self.pool.get("purchase.order").log(cr, uid, purchase_order.id, message)
#            self.pool.get("purchase.order").message_append(cr, uid, [purchase_order.id], message )
            
            return {'type':'ir.actions.act_window_close'} 

        
        
df_contract_purchases_order2proform()


