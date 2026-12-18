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
from tools.translate import _
import addons
import time
import pooler
import tools

#Company
class res_company(osv.osv):
    _name = 'res.company'
    _inherit = 'res.company' 
    _columns = {                
                'energy_initial_load': fields.boolean('Energy initial load'),                
                }
    _defaults = {
         'energy_initial_load': False,
    }

#Magnetic card
class df_magnetic_card(osv.osv):
    _name = 'df.magnetic.card'
    
    def _get_ids(self,cr,uid,ids,context={}):
        res = {}
        object_ids = self.browse(cr,uid,ids,context=context)
        for v in object_ids:
            if v.magnetic_card_id.id:
                res[v.magnetic_card_id.id] = True # 
            
        return res.keys()
    
    def _get_transfer(self,cr,uid,ids,context={}):
        res = {}
        object_ids = self.browse(cr,uid,ids,context=context)
        for v in object_ids:
            res[v.origin_magnetic_card_id.id] = True #
            res[v.destiny_magnetic_card_id.id] = True # 
        return res.keys()

    def _compute(self,cr,uid,ids,field_name,arg,context={}):
       
        res = {}
        
        for magnetic_card in self.browse(cr,uid,ids,context=context):
            
            amount_all = 0
            amount = 0
        
            
            #para las cargas 
            amount = sum(n.amount for n in magnetic_card.load_ids)
            
            amount_all = amount + magnetic_card.initial_balance          
            
            #para los consume
            for consume in magnetic_card.consume_ids:
                for v in consume.consume_line_id:
                    amount_all -= v.amount
            
            #para los transfer           
            for v in magnetic_card.transfer_ids:                
                amount_all -= v.amount_sent
                amount_all += v.amount_received        
            
            #para los adjust           
            for v in magnetic_card.adjust_ids:                
                amount_all += v.increasing_amount
                amount_all -= v.lower_amount
                
            #para las traspaso de saldo
            #origen
            transfer_origin_card_id = self.pool.get('df.magnetic.card.transfer.amount').search(cr, uid, [('origin_magnetic_card_id', '=', magnetic_card.id)])
            transfer_origin_card = self.pool.get('df.magnetic.card.transfer.amount').browse(cr, uid, transfer_origin_card_id, context=context)
            for t in transfer_origin_card:
                amount_all -= t.amount
            #destino
            transfer_destiny_card_id = self.pool.get('df.magnetic.card.transfer.amount').search(cr, uid, [('destiny_magnetic_card_id', '=', magnetic_card.id)])
            transfer_destiny_card = self.pool.get('df.magnetic.card.transfer.amount').browse(cr, uid, transfer_destiny_card_id, context=context)
            for t in transfer_destiny_card:
                amount_all += t.amount
                
            
            if amount_all < 0:
                raise osv.except_osv(("Warning !"), _("You can not leave the card with negative balance."))
            
            res[magnetic_card.id] = amount_all

        return res
    
    def _current_balance_inv_write(self, cursor, user, id, name, value, arg, context=None):
        
        sql_str = """update df_magnetic_card set
                    current_balance='%s'
                where
                    id=%s """ % (value, id)
        
        cursor.execute(sql_str)
        
        return True
    
    _columns = {
            'name': fields.char('Nro Card', size=16, required=True),
            'supplier_id': fields.many2one('res.partner', 'Supplier', required=True),
            'worker_id': fields.many2one('hr.employee', 'Responsible', required=True),
            'current_balance': fields.function(_compute, fnct_inv=_current_balance_inv_write, method=True, string='Current balance', type='float', 
                               store = {                                        
                                        'df.magnetic.card.load': (_get_ids,[],10),
                                        'df.magnetic.card.consume': (_get_ids,[],10),
                                        'df.magnetic.card.transfer.dependence': (_get_ids,[],10),                                        
                                        'df.magnetic.card.adjustment.amount': (_get_ids,[],10),
                                        'df.magnetic.card.transfer.amount': (_get_transfer,[],10),                                        
                                        }
                                       ),

            'dates_expiration': fields.date('Dates expiration'),
            'card_reservation': fields.boolean('Card of the reservation'),
            'active': fields.boolean('Active'),
            'company_id': fields.many2one('res.company', 'Company',select=1),
            'load_ids': fields.one2many('df.magnetic.card.load', 'magnetic_card_id', 'Load'), 
            'consume_ids': fields.one2many('df.magnetic.card.consume', 'magnetic_card_id', 'Consume'),
            'transfer_ids': fields.one2many('df.magnetic.card.transfer.dependence', 'magnetic_card_id', 'Transfer dependence'),  
            'transfer_amount_origin_ids': fields.one2many('df.magnetic.card.transfer.amount', 'origin_magnetic_card_id', 'Transfer amount origin'),
            'transfer_amount_destiny_ids': fields.one2many('df.magnetic.card.transfer.amount', 'destiny_magnetic_card_id', 'Transfer amount destiny'),
            'adjust_ids': fields.one2many('df.magnetic.card.adjustment.amount', 'magnetic_card_id', 'Adjustment amount'),
            'type': fields.selection([('energy_source','Energy Source')], 'Type', required=True),
            'state': fields.selection([('new','Initial load'), ('assigned','Initiate')], 'State', readonly=True),
            'initial_balance': fields.float('Current initial', readonly=True, states={'new': [('readonly', False)]}),                           
           }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card', context=c),     
            'active': True,
            'card_reservation': 0,
            'current_balance': 0.00,
    }
    
    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['current_balance'])
        if value['current_balance'] < 0:             
            return False
        return True
    
    
    _constraints = [
        (check_value, 'The current balance must be greater than 0.', ['current_balance'])
    ]
    
    _sql_constraints = [('name_uniq','unique(name)', 'Nro Card must be unique!')]
     
        
df_magnetic_card()

#Magnetic card load
class df_magnetic_card_load(osv.osv):
    _name = 'df.magnetic.card.load'
    _columns = {
            'number': fields.char('Number of load ticket', size=10, required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'date': fields.datetime('Dates of load ticket', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'amount': fields.float('Amount of load ticket', required=True, digits=(16,2), readonly=True, states={'draft':[('readonly',False)]}),
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic card',required=True),
            'current_balance_card': fields.float('Current balance', readonly=True),
            'updated_balance_card': fields.float('Final balance', readonly=True),
            'visibility':fields.boolean('', required=False),
            'state': fields.selection([('draft','Draft'), ('confirmed','Confirmed'), ('done','Done')], 'State', readonly=True),
            'company_id': fields.many2one('res.company', 'Company',select=1),
          
            
    }
    _sql_constraints = [('uniq','unique(number, date, magnetic_card_id)', 'Number, date and magnetic card  in this load ticket must be unique!'),
                        ('uniq_number','unique(number)', 'Number must be unique!')
                    ]
    
    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount'])
        if value['amount'] <= 0:             
            return False
        return True

    _constraints = [
        (check_value, 'The balance should be bigger than zero.', ['amount'])
    ]
    
    
    def onchange_magnetic_card(self, cr, uid, ids, magnetic_card_id, amount):        
        if magnetic_card_id and amount:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            
            return {'value': {'current_balance_card':card.current_balance, 'updated_balance_card':card.current_balance + amount}}
            
            
        elif magnetic_card_id:
            
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
        
            return {'value': {'current_balance_card':card.current_balance}}
        

    
    def onchange_amount(self, cr, uid, ids, magnetic_card_id, amount):        
        if amount and magnetic_card_id:    
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            
            return {'value': {'updated_balance_card':card.current_balance + amount}}  
    
    
    _defaults = { 
                 #'date': lambda cr,uid,ctx: self._current_user_date(cr,uid,ctx),
                 'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'), 
                 'visibility': True,
                 'state': 'draft',
                 'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card.load', context=c),
                 }
    
    def create(self, cr, uid, vals, context=None):        
        vals.update({'visibility': False})
        res = super(df_magnetic_card_load, self).create(cr, uid, vals, context)
                
        return res 
    
    
df_magnetic_card_load() 
#------------------------------------------------------------------------------------------------

#Magnetic card consume
class df_magnetic_card_consume(osv.osv):
    _name = 'df.magnetic.card.consume'
    _balance = 0
    _columns = {
            'number': fields.char('Ticket number', size=10, required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'date': fields.datetime('Ticket date', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic card',required=True),
            'observations': fields.char('Observations', size=255, required=False),
            'consume_line_id': fields.one2many('df.magnetic.card.consume.line', 'consume_id', 'consume Lines',required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'state': fields.selection([('draft','Draft'), ('confirmed','Confirmed'), ('done','Done')], 'State', readonly=True),
            'company_id': fields.many2one('res.company', 'Company',select=1),
           
    }
    _defaults = {
                 'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'), 
                 'state': 'draft',
                 'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card.consume', context=c),
                 }

    _rec_name = 'number'
    _sql_constraints = [('uniq','unique(magnetic_card_id, date)', 'Magnetic card and date of consume must be unique!'),
                        ('uniq_number','unique(number)', 'Number must be unique!')] 
   
          
    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        self._balance = 0
        res = super(df_magnetic_card_consume,self).fields_view_get(cr, uid, view_id, view_type, context, toolbar=toolbar, submenu=submenu)
        return res
   
   
    def view_init(self, cr, uid, fields_list, context=None):
        self._balance = 0
        return super(df_magnetic_card_consume, self).view_init(cr, uid, fields_list, context=context)
    
    def consume_new(self, cr, uid, ids):
        return True
    
    def consume_close(self, cr, uid, ids):
        self.write(cr, uid, ids, {'state':'confirmed'})

df_magnetic_card_consume()

#Magnetic card consume line
class df_magnetic_card_consume_line(osv.osv):
    _name = 'df.magnetic.card.consume.line'
   
    def _balance_magnetic_card(self, cursor, user, context=None):        
        if context.get('magnetic_card_id') and self.pool.get('df.magnetic.card.consume')._balance == 0:
            card=self.pool.get('df.magnetic.card').browse(cursor,user, context.get('magnetic_card_id'))
            self.pool.get('df.magnetic.card.consume')._balance = card.current_balance
        return self.pool.get('df.magnetic.card.consume')._balance
    
    _columns = {
                'consume_id': fields.many2one('df.magnetic.card.consume', 'Consume ticket', required=True, ondelete='cascade', readonly = True),
                #'current_balance': fields.function(_balance_card, string='Current balance', type='float'),
                'current_balance': fields.related('consume_id','magnetic_card_id', 'current_balance', string='Current balance', type='float', readonly=True),
                'amount': fields.float('Amount', required=True),
                'updated_balance_card': fields.float('Final balance', readonly=True),                
                'visibility':fields.boolean('', required=False),
                
                }

    def _check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount'])
        if value['amount'] <= 0 :
            return False
        return True

    _constraints = [
        (_check_value, 'Error! The balance should be bigger than zero.', ['amount'])
    ]
    
    

    _defaults = {
         'current_balance': _balance_magnetic_card,
         'visibility': True
    }
    
    def onchange_amount(self, cr, uid, ids, current_balance, amount):
        if amount:
            saldo = current_balance - amount
            self.pool.get('df.magnetic.card.consume')._balance = saldo
            return {'value': {'updated_balance_card':saldo}}
        
    def create(self, cr, uid, vals, context=None):        
        vals.update({'visibility': False})
        res = super(df_magnetic_card_consume_line, self).create(cr, uid, vals, context)
        return res    
    
df_magnetic_card_consume_line()    
#---------------------------------------------------------------------------------------------------------

#Magnetic card transfer amount
class df_magnetic_card_transfer_amount(osv.osv):
    _name = 'df.magnetic.card.transfer.amount'
    _columns = {
            'number': fields.char('Number of transfer', size=10, required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'date': fields.datetime('Dates of transfer', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'amount': fields.float('Amount of transfer', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'origin_magnetic_card_id': fields.many2one('df.magnetic.card', 'Origin magnetic card', required=True),
            'current_balance_card_origin': fields.float('Current balance', readonly=True),
            'updated_balance_card_origin': fields.float('Final balance', readonly=True),
            'destiny_magnetic_card_id': fields.many2one('df.magnetic.card', 'Destiny magnetic card', required=True),
            'current_balance_card_destiny': fields.float('Current balance', readonly=True),
            'updated_balance_card_destiny': fields.float('Final balance', readonly=True),
            'visibility':fields.boolean('', required=False),  
            'state': fields.selection([('draft','Draft'), ('confirmed','Confirmed'), ('done','Done')], 'State', readonly=True),
            'company_id': fields.many2one('res.company', 'Company',select=1),
          
    }
    
    _sql_constraints = [('uniq','unique(number, date, origin_magnetic_card_id)', 'Number, date and Magnetic card in this transfer amount must be unique!'),
                        ('uniq_number','unique(number)', 'Number must be unique!')]  
    
    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount'])
        if value['amount'] <= 0:             
            return False
        return True
    
    def onchange_magnetic_card_origin(self, cr, uid, ids, origin_magnetic_card_id):
        if origin_magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,origin_magnetic_card_id)
            return {'value': {'current_balance_card_origin':card.current_balance , 'destiny_magnetic_card_id': ''}}
    
    def onchange_magnetic_card_destiny(self, cr, uid, ids, destiny_magnetic_card_id):
        if destiny_magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,destiny_magnetic_card_id)
            return {'value': {'current_balance_card_destiny':card.current_balance}}
    
    def onchange_amount(self, cr, uid, ids, origin_magnetic_card_id, destiny_magnetic_card_id, amount):
        if amount:    
            card_origin=self.pool.get('df.magnetic.card').browse(cr,uid,origin_magnetic_card_id)
            card_destiny=self.pool.get('df.magnetic.card').browse(cr,uid,destiny_magnetic_card_id)
            return {'value': {'updated_balance_card_origin':card_origin.current_balance - amount, 'updated_balance_card_destiny':card_destiny.current_balance + amount}}
        
    _constraints = [
        (check_value, 'The balance should be bigger than zero.', ['amount'])
    ]
    
    _defaults = { 
                 'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),                 
                 'visibility': True,
                 'state': 'draft',
                 'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card.transfer.amount', context=c),
    }
    
    def create(self, cr, uid, vals, context=None):
        
        magnetic_card_origin = self.pool.get('df.magnetic.card').browse(cr,uid,vals['origin_magnetic_card_id'],context=context)
        magnetic_card_destiny = self.pool.get('df.magnetic.card').browse(cr,uid,vals['destiny_magnetic_card_id'],context=context)
        
        value = magnetic_card_origin.current_balance - vals['amount']
        cr.execute ( """UPDATE df_magnetic_card
                    SET current_balance = """+str(value)+ """ WHERE id="""+str(vals['origin_magnetic_card_id']))
        
        value = magnetic_card_destiny.current_balance + vals['amount']
        cr.execute ("""UPDATE df_magnetic_card
                    SET current_balance = """+str(value)+ """ WHERE id="""+str(vals['destiny_magnetic_card_id'])) 
        
        vals.update({'visibility': False})
        res = super(df_magnetic_card_transfer_amount, self).create(cr, uid, vals, context)
        return res
    
       
df_magnetic_card_transfer_amount()
#------------------------------------------------------------------------------------------------

#Magnetic card transfer dependence
class df_magnetic_card_transfer_dependence(osv.osv):
    _name = 'df.magnetic.card.transfer.dependence'
    _columns = {
            'number': fields.char('Number of transfer', size=10, required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'date': fields.datetime('Dates of transfer', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'amount_sent': fields.float('Amount sent of transfer', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'amount_received': fields.float('Amount received of transfer', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic card', required=True),
            'current_balance_card': fields.float('Current balance', readonly=True),
            'updated_balance_card': fields.float('Final balance', readonly=True),
            'dependence_id': fields.many2one('res.company', 'Dependence', required=True, readonly=True, states={'draft':[('readonly',False)]}), 
            'visibility':fields.boolean('', required=False),
            'state': fields.selection([('draft','Draft'), ('confirmed','Confirmed'), ('done','Done')], 'State', readonly=True),
            'company_id': fields.many2one('res.company', 'Company',select=1),
           
    }
    _defaults = {  
                 'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
                 'amount_sent': 0.00,
                 'amount_received': 0.00,
                 'visibility': True,
                 'state': 'draft',
                 'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card.transfer.dependence', context=c), 
    } 
    _sql_constraints = [('uniq','unique(number, date, magnetic_card_id)', 'Number, date and Magnetic card in this transfer dependence must be unique!'),
                        ('uniq_number','unique(number)', 'Number must be unique!')]    

    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount_sent', 'amount_received'])
        if value['amount_sent'] <= 0 and value['amount_received'] <= 0:             
            return False
        return True
    
    
    def check_value_excluye(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['amount_received', 'amount_sent'])        
        if value['amount_sent'] > 0 and value['amount_received'] > 0:             
            return False
        return True

    _constraints = [
		(check_value, 'The balance should be bigger than zero.', ['amount_sent', 'amount_received']),         
        (check_value_excluye, 'The two amounts can not be different from zero.', ['amount_sent','amount_received' ] )
    ]
    
    def onchange_magnetic_card(self, cr, uid, ids, magnetic_card_id):
        if magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)

            return {'value': {'current_balance_card':card.current_balance}}
    
    def onchange_amount(self, cr, uid, ids, magnetic_card_id, amount_sent, amount_received, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        if magnetic_card_id: 
            if not (amount_sent == 0 and amount_received == 0): 
                if not ( amount_sent <> 0 and amount_received <> 0): 
                    if amount_sent or amount_received:  
                        card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
                        if (card.current_balance - amount_sent + amount_received) < 0:
                            raise osv.except_osv(("Warning !"), _("The balance should be bigger than zero.")) 
                        return {'value': {'updated_balance_card':card.current_balance - amount_sent + amount_received}}
                else: 
                    raise osv.except_osv(("Warning !"), _("The two amounts can not be different from zero."))  
            else:        
                raise osv.except_osv(("Warning !"), _("The two amounts can not be zero.")) 


    def create(self, cr, uid, vals, context=None):        
        vals.update({'visibility': False})
        res = super(df_magnetic_card_transfer_dependence, self).create(cr, uid, vals, context)
        return res
    
df_magnetic_card_transfer_dependence()
#------------------------------------------------------------------------------------------------

#Magnetic card adjustment amount
class df_magnetic_card_adjustment_amount(osv.osv):
    _name = 'df.magnetic.card.adjustment.amount'
    _columns = {
            'number': fields.char('Number of adjustment', size=10, required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'date': fields.datetime('Adjustment date', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic card', required=True),
            'current_balance': fields.float('Current balance', readonly=True),
            'updated_balance': fields.float('Final balance', readonly=True),              
            'increasing_amount': fields.float('Increasing amount', readonly=True, states={'draft':[('readonly',False)]}),            
            'lower_amount': fields.float('Lower amount', readonly=True, states={'draft':[('readonly',False)]}),
            'expense': fields.boolean('Expense adjustment', readonly=True, states={'draft':[('readonly',False)]}),
            'ccost_id': fields.many2one('account.analytic.account', 'Cost Center', readonly=True, states={'draft':[('readonly',False)]}),
            'observations': fields.char('Observations', size=255),
            'visibility':fields.boolean('', required=False),
            'state': fields.selection([('draft','Draft'), ('confirmed','Confirmed'), ('done','Done')], 'State', readonly=True),
            'company_id': fields.many2one('res.company', 'Company',select=1),
                
                
    }
    
    def onchange_magnetic_card(self, cr, uid, ids, magnetic_card_id):
        
        if magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
        
            return {'value': {'current_balance':card.current_balance}}
    
    
    
    def onchange_increasing_amount(self, cr, uid, ids, magnetic_card_id, increasing_amount):
        
        if increasing_amount < 0:
            raise osv.except_osv(("Warning !"), ("The amount should be bigger than zero."))            
        
        if increasing_amount:    
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            
            return {'value': {'updated_balance':card.current_balance + increasing_amount}}
        
    def onchange_lower_amount(self, cr, uid, ids, magnetic_card_id, lower_amount):
        
        if lower_amount < 0:
            raise osv.except_osv(("Warning !"), ("The amount should be bigger than zero."))            
        
        if lower_amount:    
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            
            return {'value': {'updated_balance':card.current_balance - lower_amount}}   

        
    _defaults = {  
                 'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
                 'increasing_amount': 0.00,
                 'lower_amount': 0.00,
                 'expense': False,
                 'visibility': True,
                 'state':'draft',
                 'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card.adjustment.amount', context=c),
                  } 
    _sql_constraints = [('uniq','unique(number, date)', 'Number and Date in this adjustment amount must be unique!'),
                        ('uniq_number','unique(number)', 'Number must be unique!')] 
    
    def create(self, cr, uid, vals, context=None):        
        vals.update({'visibility': False})
        res = super(df_magnetic_card_adjustment_amount, self).create(cr, uid, vals, context)
        return res
      
df_magnetic_card_adjustment_amount()

#Magnetic card deliver 
class df_magnetic_card_deliver(osv.osv):
    _name = 'df.magnetic.card.deliver'
    _columns = {
            
            'number':fields.char('Number', size=10, required=True, readonly=True, states={'draft':[('readonly',False)]}),  
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic card', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'deliver_date': fields.datetime('Delivery Date', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'deliver_balance':fields.float('Delivery balance', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'giveback_date': fields.datetime('Give back date', readonly=True, states={'draft' :[('readonly',False)], 'waiting' :[('readonly',False)]}),
            'giveback_balance': fields.float('Give back balance', readonly=True, states={'draft' :[('readonly',False)], 'waiting' :[('readonly',False)]}),
            'visibility':fields.boolean('', required=False),
            'state': fields.selection([('draft','Draft'), ('waiting','Deliver'), ('confirmed','Devolution'), ('done','Done')], 'State', readonly=True),
            'company_id': fields.many2one('res.company', 'Company',select=1),
            
    }
    
    _defaults = {
            'deliver_date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
            'visibility': True,
            'state':'draft',
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card.deliver', context=c),
                }
    _sql_constraints = [('uniq','unique(magnetic_card_id, deliver_date,number)', 'Delivery number  must be unique!'),
                        ('uniq_number','unique(number)', 'Number must be unique!')]
    
    def onchange_magnetic_card(self, cr, uid, ids, magnetic_card_id):
        
        if magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            return {'value': {'deliver_balance':card.current_balance}} 
 
    def onchange_giveback_date(self, cr, uid, ids, magnetic_card_id):
        
        if magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            return {'value': {'giveback_balance':card.current_balance}} 
        
    def check_dates(self, cr, uid, ids, context=None):
        deliver = self.read(cr, uid, ids[0], ['deliver_date', 'giveback_date'])
        if deliver['deliver_date'] and deliver['giveback_date']:
            if deliver['deliver_date'] > deliver['giveback_date']:
                return False
        return True

    def check_balance(self, cr, uid, ids, context=None):
        deliver = self.read(cr, uid, ids[0], ['deliver_balance', 'giveback_balance'])
        if deliver['deliver_balance'] and deliver['giveback_balance']:
            if deliver['deliver_balance'] < deliver['giveback_balance']:
                return False
        if deliver['deliver_balance'] <= 0:
                return False  
        return True
     
    _constraints = [
        (check_dates, 'Error!  deliver date must be lower then give back date.', ['deliver_date', 'giveback_date']),
        (check_balance, 'Error!  giveback balance must be lower then deliver balance.', ['deliver_balance', 'giveback_balance'])
    ]
df_magnetic_card_deliver()
