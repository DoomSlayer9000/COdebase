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
import decimal_precision as dp
import pooler
import tools

#Tarjeta magnetica.
class df_energy_magnetic_card(osv.osv):
    _name = 'df.energy.magnetic.card'
    _inherits = {'df.magnetic.card':'magnetic_card_id'}
   
    def initial_load(self, cr, uid, context=None):          
        
        user = self.pool.get('res.users').browse(cr, uid , uid)
        
        if self.search(cr, uid, [('state', '=', 'assigned'), ('company_id', '=', user.company_id.id)], count = True) != 0:
            return 'assigned'
        else:
            return 'new'

    _columns = {
            #'name': fields.char('Nro Card', size=16, required=True, readonly=True, states={'new': [('readonly', False)]}),
            #'supplier_id': fields.many2one('res.partner', 'Supplier', required=True, readonly=True, states={'new': [('readonly', False)]}),
            #'worker_id': fields.many2one('hr.employee', 'Responsible', required=True, readonly=True, states={'new': [('readonly', False)]}),
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic Card', required=True, ondelete='cascade'),
            'energy_source_id': fields.many2one('df.energy.source', 'Energy Source', required=True),
            'change_ids': fields.one2many('df.energy.card.change.energy', 'magnetic_card_id', 'Change energy', ondelete='cascade'),
            'save': fields.boolean('Save'),
           }
    _defaults = {
         'state': initial_load,
         'type': 'energy_source',
         'save': False,

    }
    _sql_constraints = [('name_uniq','unique(name, energy_source_id )', 'Nro Card and energy source must be unique!')] 
    
    def magnetic_card_new(self, cr, uid, ids, context=None):
        list_magnetic_card = self.search(cr, uid, [('state', '=', 'assigned')])
        if len(list_magnetic_card) != 0:
            self.write(cr, uid, ids, { 'state' : 'assigned' })
        else:            
            self.write(cr, uid, ids, { 'state' : 'new' })
        return True

    def magnetic_card_assigned(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, { 'state' : 'assigned' })
        return True
    
    def create(self, cr, uid, vals, context=None):
        res = {}
        if self.search(cr, uid, [('name', '=',  vals['name']), ('active', '=', True )], count = True) !=0:

            raise osv.except_osv(_("Warning !"), _("For the same card, can only be one active!"))       
            return res          
                  
        if self.search(cr, uid, [('state', '=',  'assigned')], count = True) !=0:    
            vals.update({'initial_balance': '0.00'})
        
        vals.update({'save': True})
        
        res = super(df_energy_magnetic_card, self).create(cr, uid, vals, context)
        
        d = {'date': ('2000-01-01 00:00:00'), 'magnetic_card_id':res, 'energy_source_id':vals['energy_source_id'], 'visibility': True}
        self.pool.get('df.energy.card.change.energy').create(cr, uid, d, context=context)
        
        return res
    
    
    def unlink(self, cr, uid, ids, context=None):
        
        res = {}
        for id_unlink in ids:          
            
            magnetic_card = self.browse(cr, uid, id_unlink)
            self.pool.get('df.magnetic.card').unlink(cr, uid, magnetic_card.magnetic_card_id.id)
            
        res = super(df_energy_magnetic_card, self).unlink(cr, uid, ids)
        return res
        
df_energy_magnetic_card()

#Magnetic card consume line
class df_energy_magnetic_card_consume_line(osv.osv):
    _name = 'df.magnetic.card.consume.line'
    _inherit = 'df.magnetic.card.consume.line'   
    _columns = {                
                'chauffeur_id': fields.many2one('hr.employee', 'Chauffeur', required=True),
                'vehicle_id': fields.many2one('fleet.vehicle', 'Vehicle', required=True),
                'activity_id':fields.many2one('df.energy.activities.company', 'Activity', required=True),
                'ccost_id': fields.many2one('account.analytic.account', 'Cost Center', required=True ),
                }
    
    def onchange_chauffeur(self, cr, uid, ids, chauffeur_id):
        if chauffeur_id:
            chauffeur=self.pool.get('hr.employee').browse(cr,uid,chauffeur_id)
            vehicle = chauffeur.vehicle_id.id
            ccost = chauffeur.ccost_id.id
            return {'value': {'vehicle_id':vehicle, 'ccost_id':ccost}}
        
    def onchange_vehicle(self, cr, uid, ids, vehicle_id):
        if vehicle_id:
            vehicle=self.pool.get('fleet.vehicle').browse(cr,uid,vehicle_id)
            activity = vehicle.activity_id.id
            return {'value': {'activity_id':activity}}
        
    _sql_constraints = [('uniq','unique(chauffeur_id, vehicle_id, activity_id, ccost_id)', 'Chauffer, Vehicle, Activity and Cost center must be unique!')]
    
df_energy_magnetic_card_consume_line()    
#---------------------------------------------------------------------------------------------------------

#Deliver
class df_energy_magnetic_card_deliver(osv.osv):
    _name = 'df.magnetic.card.deliver'
    _inherit = 'df.magnetic.card.deliver'
    
    _columns = {
            'chauffeur_id': fields.many2one('hr.employee', 'Chauffeur', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'vehicle_id': fields.many2one('fleet.vehicle', 'Vehicle', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'account_move_del_id': fields.many2one('account.move', 'Account Move'),
            'account_move_ret_id': fields.many2one('account.move', 'Account Move') ,
            'close_date': fields.datetime('Dates of close'),           
           }
    
    def onchange_magnetic_card(self, cr, uid, ids, magnetic_card_id):
        
        if magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            return {'value': {'deliver_balance':card.current_balance}} 
 
    def onchange_giveback_date(self, cr, uid, ids, magnetic_card_id):
        
        if magnetic_card_id:
            card=self.pool.get('df.magnetic.card').browse(cr,uid,magnetic_card_id)
            return {'value': {'giveback_balance':card.current_balance}}
        
    
    def unlink(self, cr, uid, ids, context=None):
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_del_id.id != False or obj[0].account_move_ret_id.id != False:
            if obj[0].account_move_del_id.state != 'draft' or obj[0].account_move_ret_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
        
        return super(df_energy_magnetic_card_deliver, self).unlink(cr, uid, ids, context)
    
    def deliver_new(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_del_id.id != False:
            if obj[0].account_move_del_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(obj[0].account_move_del_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'draft', 'account_move_del_id':''})
        
        return True
    
    def deliver_waiting(self, cr, uid, ids, context= None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        period_obj = self.pool.get('account.period')
        journal = self.pool.get('account.journal')        
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        
        if obj[0].account_move_ret_id.id != False:
            if obj[0].account_move_ret_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(obj[0].account_move_ret_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'waiting', 'account_move_ret_id':''})
                return True
        
        #TODO arreglar esto para cuando se arregle lo de los diarios
        journal_id =journal.search(cr, uid, [('code', '=', 'TMC')])
        journal_obj = journal.browse(cr,uid,journal_id) 
        
        #Para las cuentas en el debito
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
        card_account_setup__debit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup__debit_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the debit account."))
            
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup__debit_obj[0].magnetic_card_id.id
        energy_source = card_account_setup__debit_obj[0].energy_source_id.id
        supplier = card_account_setup__debit_obj[0].supplier_id.id
        worker = card_account_setup__debit_obj[0].worker_id.id
        
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup__debit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup__debit_obj[0].account_id
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup__debit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup__debit_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup__debit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup__debit_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup__debit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup__debit_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
            card_account_setup__debit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup__debit_obj[0].account_id
        
        #Para las cuentas en el haber
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A')])
        card_account_setup_credit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_credit_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the credit account."))
        
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup_credit_obj[0].magnetic_card_id.id
        energy_source = card_account_setup_credit_obj[0].energy_source_id.id
        supplier = card_account_setup_credit_obj[0].supplier_id.id
        worker = card_account_setup_credit_obj[0].worker_id.id
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup_credit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_credit_obj[0].account_id    
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup_credit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_credit_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup_credit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_credit_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup_credit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_credit_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A')])
            card_account_setup_credit_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_credit_obj[0].account_id
        
        #date = obj[0].date
        reference = obj[0].number
        #period_ids = period_obj.find(cr, uid, date, context=None)
        
    
        date = obj[0].deliver_date
        period_ids = period_obj.find(cr, uid, date, context=None)
        name = self.pool.get('ir.sequence').next_by_id(cr,uid,journal_obj[0].sequence_id.id)
        #name = 'LOAD/'+energy_magnetic_card_obj[0].name+'/'+load[0].number
        
        move_vals = {
                'name': name,
                'date': date,
                'ref': reference,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                'module': 'df_energy_magnetic_card',
                'narration': 'Entrega de tarjeta',
                }
        move_id = move_obj.create(cr, uid, move_vals, context=None)
        move_line_obj.create(cr, uid, {
                'name': 'Prueba',
                'ref': reference,
                'move_id': move_id,
                'account_id': debit_account.id,
                'debit': 0.0,
                'credit': obj[0].deliver_balance,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                'date': date,
            })
        move_line_obj.create(cr, uid, {
                'name': 'Prueba2',
                'ref': reference,
                'move_id': move_id,
                'account_id': credit_account.id,
                'credit': 0.0,
                'debit': obj[0].deliver_balance,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                #'analytic_account_id': line.asset_id.category_id.account_analytic_id.id,
                'date': date,
            })
        self.write(cr, uid, ids, {'state':'waiting', 'account_move_del_id':move_id})
         
        return True
    
    def deliver_close(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        period_obj = self.pool.get('account.period')
        journal = self.pool.get('account.journal')        
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        #TODO arreglar esto para cuando se arregle lo de los diarios
        journal_id =journal.search(cr, uid, [('code', '=', 'TMC')])
        journal_obj = journal.browse(cr,uid,journal_id) 
        
        #Para las cuentas en el debito
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the debit account."))
            
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
        energy_source = card_account_setup_obj[0].energy_source_id.id
        supplier = card_account_setup_obj[0].supplier_id.id
        worker = card_account_setup_obj[0].worker_id.id
        
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        
        #Para las cuentas en el haber
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the credit account."))
        
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
        energy_source = card_account_setup_obj[0].energy_source_id.id
        supplier = card_account_setup_obj[0].supplier_id.id
        worker = card_account_setup_obj[0].worker_id.id
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id    
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        
        #date = obj[0].date
        reference = obj[0].number
        #period_ids = period_obj.find(cr, uid, date, context=None)
        
    
        date = obj[0].deliver_date
        period_ids = period_obj.find(cr, uid, date, context=None)
        name = self.pool.get('ir.sequence').next_by_id(cr,uid,journal_obj[0].sequence_id.id)
        #name = 'LOAD/'+energy_magnetic_card_obj[0].name+'/'+load[0].number
        
        move_vals = {
                'name': name,
                'date': date,
                'ref': reference,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                'module': 'df_energy_magnetic_card',
                'narration': 'Devolucion de tarjeta',
                }
        move_id = move_obj.create(cr, uid, move_vals, context=None)
        move_line_obj.create(cr, uid, {
                'name': 'Prueba',
                'ref': reference,
                'move_id': move_id,
                'account_id': debit_account.id,
                'debit': obj[0].giveback_balance,
                'credit': 0.0,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                'date': date,
            })
        move_line_obj.create(cr, uid, {
                'name': 'Prueba2',
                'ref': reference,
                'move_id': move_id,
                'account_id': credit_account.id,
                'credit': obj[0].giveback_balance,
                'debit': 0.0,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                #'analytic_account_id': line.asset_id.category_id.account_analytic_id.id,
                'date': date,
            })
        self.write(cr, uid, ids, {'state':'confirmed','account_move_ret_id':move_id})
         
        return True
    
    def deliver_waiting2(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_ret_id.id != False:
            if obj[0].account_move_ret_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(obj[0].account_move_ret_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'waiting', 'account_move_ret_id':''})
        
        return True
   
df_energy_magnetic_card_deliver()

#Magnetic card transfer amount
class df_magnetic_card_transfer_amount(osv.osv):
    _name = 'df.magnetic.card.transfer.amount'
    _inherit = 'df.magnetic.card.transfer.amount'
    
    _columns = {
                'origin_magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Origin magnetic card', required=True, readonly=True, states={'draft':[('readonly',False)]}),
                'destiny_magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Destiny magnetic card', required=True, readonly=True, states={'draft':[('readonly',False)]}),
                'close_date': fields.datetime('Dates of close'),
                }
    
    def create(self, cr, uid, vals, context=None):
        
        magnetic_card_origin = self.pool.get('df.magnetic.card').browse(cr,uid,vals['origin_magnetic_card_id'],context=context)
        magnetic_card_destiny = self.pool.get('df.magnetic.card').browse(cr,uid,vals['destiny_magnetic_card_id'],context=context)
        
        if (self.pool.get('df.energy.magnetic.card').search(cr, uid, [('id', '=', vals['origin_magnetic_card_id'])], count = True)) != 0:
            magnetic_card_origin_energy = self.pool.get('df.energy.magnetic.card').browse(cr,uid,vals['origin_magnetic_card_id'],context=context)
        if (self.pool.get('df.energy.magnetic.card').search(cr, uid, [('id', '=', vals['destiny_magnetic_card_id'])], count = True)) != 0:
            magnetic_card_destiny_energy = self.pool.get('df.energy.magnetic.card').browse(cr,uid,vals['destiny_magnetic_card_id'],context=context)
            
            if magnetic_card_origin_energy.energy_source_id.name != magnetic_card_destiny_energy.energy_source_id.name:
                raise osv.except_osv(_("Error !"), _("The destiny magnetic card must have the same energy source that origin magnetic card."))
                
        value = magnetic_card_origin.current_balance - vals['amount']
        cr.execute ( """UPDATE df_magnetic_card
                    SET current_balance = """+str(value)+ """ WHERE id="""+str(vals['origin_magnetic_card_id']))
        
        value = magnetic_card_destiny.current_balance + vals['amount']
        cr.execute ("""UPDATE df_magnetic_card
                    SET current_balance = """+str(value)+ """ WHERE id="""+str(vals['destiny_magnetic_card_id'])) 
        
        vals.update({'visibility': False})
        res = super(df_magnetic_card_transfer_amount, self).create(cr, uid, vals, context)

        return res
    
    
    def write(self, cr, uid, ids, vals, context=None):
        magnetic_card_obj = self.pool.get('df.energy.magnetic.card')
        obj = self.pool.get('df.magnetic.card.transfer.amount').browse(cr, uid, ids[0], context=context)
        
        
        if vals.has_key('origin_magnetic_card_id') and vals.has_key('destiny_magnetic_card_id'):
            magnetic_card_origin_energy = magnetic_card_obj.browse(cr,uid,vals['origin_magnetic_card_id'],context=context)
            magnetic_card_destiny_energy = magnetic_card_obj.browse(cr,uid,vals['destiny_magnetic_card_id'],context=context)
            
            if magnetic_card_origin_energy.energy_source_id.name != magnetic_card_destiny_energy.energy_source_id.name:
                raise osv.except_osv(_("Error !"), _("The destiny magnetic card must have the same energy source that origin magnetic card."))
        
        elif vals.has_key('destiny_magnetic_card_id'):
            magnetic_card_destiny_energy = magnetic_card_obj.browse(cr,uid,vals['destiny_magnetic_card_id'],context=context)
            if obj.origin_magnetic_card_id.energy_source_id.name != magnetic_card_destiny_energy.energy_source_id.name:
                raise osv.except_osv(_("Error !"), _("The destiny magnetic card must have the same energy source that origin magnetic card."))
            
        res = super(df_magnetic_card_transfer_amount, self).write(cr, uid, ids, vals, context)
        return res
    
df_magnetic_card_transfer_amount()

    

#Tarjeta cambio de portador
class df_energy_card_change_energy(osv.osv):
    _name = 'df.energy.card.change.energy'       
    _columns = {
            'magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Magnetic card', required=True, ondelete='cascade', readonly=True, states={'draft':[('readonly',False)]}),            
            'old_energy_source': fields.char('Energy source before',size=50, readonly=True),
            'energy_source_id': fields.many2one('df.energy.source', 'Energy source', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'date': fields.datetime('Dates', required=True, readonly=True, states={'draft':[('readonly',False)]}),
            'visibility':fields.boolean('', required=False),
            'state': fields.selection([('draft','Draft'), ('confirmed','Confirmed'), ('done','Done')], 'State', readonly=True),
            'close_date': fields.datetime('Dates of close'),
            'company_id': fields.many2one('res.company', 'Company',select=1),
            
                }
    def onchange_magnetic_card(self, cr, uid, ids, magnetic_card_id):
        
        if magnetic_card_id:
            card=self.pool.get('df.energy.magnetic.card').browse(cr,uid,magnetic_card_id)
            
            return {'value': {'old_energy_source':card.energy_source_id.name}} 
    
    def create(self, cr, uid, vals, context=None):
    
        magnetic_card = self.pool.get('df.energy.magnetic.card').browse(cr, uid, vals['magnetic_card_id'])
        if vals['date']> '2000-01-01 00:00:00':
            if magnetic_card.energy_source_id.id == vals['energy_source_id']: 
                raise osv.except_osv(_("Error !"), _("You can not select the same energy source."))
        
            type1 = self.pool.get('df.energy.source').browse(cr,uid,vals['energy_source_id'])
            type2 = self.pool.get('df.energy.source').browse(cr, uid, magnetic_card.energy_source_id.id)
         
            if type1.type_id.id != type2.type_id.id and  magnetic_card.current_balance !=0:
                raise osv.except_osv(_("Error !"), _("The new energy source must have the same type of energy source as the previous, if the magnetic card has a balance greater than zero."))
        
        
        vals.update({'visibility': False, 'old_energy_source': magnetic_card.energy_source_id.id}) 
        self.pool.get('df.energy.magnetic.card').write(cr, uid, vals['magnetic_card_id'],{'energy_source_id': vals['energy_source_id']})           
        res = super(df_energy_card_change_energy, self).create(cr, uid, vals, context) 
        
        return res
    
    def unlink(self, cr, uid, ids, context=None):
        
        res = {}
        for id_unlink in ids:          
            
            change_energy = self.browse(cr, uid, id_unlink)
            change_energy_id = self.search(cr, uid, [('magnetic_card_id', '=', change_energy.magnetic_card_id.id)])            
            
            change = self.browse(cr, uid, change_energy_id[-2])
            
            self.pool.get('df.energy.magnetic.card').write(cr, uid, change_energy.magnetic_card_id.id, { 'energy_source_id': change.energy_source_id.id})
          
        res = super(df_energy_card_change_energy, self).unlink(cr, uid, ids)
        return res  
   
    
        
    _defaults = {
            'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
            'visibility': True,
            'state': 'draft',
                }
    _sql_constraints = [('uniq','unique(magnetic_card_id, date)', 'Nro Card and date in this energy change must be unique!')] 

df_energy_card_change_energy()

class df_energy_card_general_view(osv.osv):
    _name = 'df.energy.card.general.view'
    _auto = False
    _columns = {
            
            'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic card', required=True),
            'date':fields.datetime('Dates', required=True),  
            'document_type':fields.selection ([('1','Carga'),('2','Cert. Traspaso'),('3','Tickect'),('4','Ajuste'),('5','Cambio Portador'),('6','Transferencia'),('7','Cambio Portador')], 'Document type', readonly=True),
            'document_number':fields.char('Document number', size=10, required=True), 
            'input_units':fields.float('Input units', required=True),
            'input_amount':fields.float('Input amount', required=True),
            'output_units':fields.float('Output units', required=True),
            'output_amount':fields.float('Output amount', required=True),
            'energy_source_id': fields.many2one('df.energy.source', 'Energy Source', required=True),
           
    }
    
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_energy_card_general_ledger_view')
        tools.sql.drop_view_if_exists(cr, 'df_energy_card_general_view')
 # Escoger close_date is null       
        cr.execute("""
            create or replace view df_energy_card_general_view as (
                (SELECT  df_magnetic_card.company_id, df_magnetic_card_consume.magnetic_card_id, df_magnetic_card_consume.date, df_magnetic_card_consume.number as document_number, 
                    3::text as document_type, round(sum(df_magnetic_card_consume_line.amount)::numeric/ df_energy_source.price,2) as output_units,         
                    sum(df_magnetic_card_consume_line.amount) as output_amount, 0 as input_units , 0 as input_amount , 
                    df_energy_card_change_energy.energy_source_id     
                FROM df_magnetic_card_consume
                INNER JOIN df_magnetic_card on  df_magnetic_card_consume.magnetic_card_id =  df_magnetic_card.id     
                INNER JOIN df_magnetic_card_consume_line ON df_magnetic_card_consume_line.consume_id = df_magnetic_card_consume.id                                             
                INNER JOIN df_energy_card_change_energy on 
                    df_magnetic_card_consume.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                    
                    df_energy_card_change_energy.date =                                       
                                 (select max(df_energy_card_change_energy.date)                                        
                                  from df_energy_card_change_energy                                       
                                  where df_magnetic_card_consume.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                             
                                        df_magnetic_card_consume.date >=  df_energy_card_change_energy.date)    
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id     
                /* Where df_magnetic_card_consume.date between '01/08/2012' and  '31/08/2012'  */ 
                group by df_magnetic_card.company_id, df_magnetic_card_consume.date, df_magnetic_card_consume.number, df_magnetic_card_consume.magnetic_card_id,  
                    df_energy_card_change_energy.energy_source_id, df_energy_source.price)  
                UNION ALL  
                (SELECT  df_magnetic_card.company_id, df_magnetic_card_load.magnetic_card_id, df_magnetic_card_load.date, df_magnetic_card_load.number as document_number, 
                    1::text as document_type, 0  as output_units, 0 as output_amount,       
                    round(df_magnetic_card_load.amount::numeric / df_energy_source.price,2) as input_units,  
                    df_magnetic_card_load.amount as input_amount, df_energy_card_change_energy.energy_source_id      
                FROM df_magnetic_card_load
                INNER JOIN df_magnetic_card on  df_magnetic_card_load.magnetic_card_id =  df_magnetic_card.id
                INNER JOIN df_energy_card_change_energy on 
                    df_magnetic_card_load.magnetic_card_id  = df_energy_card_change_energy.magnetic_card_id  and                 
                    df_energy_card_change_energy.date =                  
                                 (select max(df_energy_card_change_energy.date)                  
                                 from df_energy_card_change_energy                 
                                 where df_magnetic_card_load.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                             
                                       df_magnetic_card_load.date >=  df_energy_card_change_energy.date)   
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id   
                /*where df_magnetic_card_load.date between '01/08/2012' and  '31/08/2012'*/)
                UNION ALL   
                (SELECT df_magnetic_card.company_id, df_magnetic_card_transfer_amount.origin_magnetic_card_id, df_magnetic_card_transfer_amount.date, 
                    df_magnetic_card_transfer_amount.number as document_number, 2::text as document_type,  
                    round(df_magnetic_card_transfer_amount.amount::numeric / df_energy_source.price ,2) as output_units, 
                    df_magnetic_card_transfer_amount.amount as output_amount, 
                    0 as input_units ,0 as input_amount, df_energy_card_change_energy.energy_source_id       
                FROM df_magnetic_card_transfer_amount
                INNER JOIN df_magnetic_card on  df_magnetic_card_transfer_amount.origin_magnetic_card_id =  df_magnetic_card.id   
                INNER JOIN df_energy_card_change_energy on 
                    df_magnetic_card_transfer_amount.origin_magnetic_card_id  = df_energy_card_change_energy.magnetic_card_id  and                 
                    df_energy_card_change_energy.date =                  
                                 (select max(df_energy_card_change_energy.date)                  
                                 from df_energy_card_change_energy                 
                                 where df_magnetic_card_transfer_amount.origin_magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                             
                                       df_magnetic_card_transfer_amount.date >=  df_energy_card_change_energy.date)   
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id  
                /*Where df_magnetic_card_transfer_amount.date between '01/08/2012' and  '31/08/2012'*/) 
                UNION ALL   
                (SELECT df_magnetic_card.company_id, df_magnetic_card_transfer_amount.destiny_magnetic_card_id, df_magnetic_card_transfer_amount.date, 
                    df_magnetic_card_transfer_amount.number as document_number, 2::text as document_type,  0 as output_units, 0 as output_amount,  
                    round(df_magnetic_card_transfer_amount.amount::numeric / df_energy_source.price,2) as input_units,  
                    df_magnetic_card_transfer_amount.amount as input_amount, df_energy_card_change_energy.energy_source_id            
                FROM df_magnetic_card_transfer_amount
                INNER JOIN df_magnetic_card on  df_magnetic_card_transfer_amount.destiny_magnetic_card_id =  df_magnetic_card.id   
                INNER JOIN df_energy_card_change_energy on 
                    df_magnetic_card_transfer_amount.destiny_magnetic_card_id  = df_energy_card_change_energy.magnetic_card_id  and                 
                    df_energy_card_change_energy.date =                  
                                 (select max(df_energy_card_change_energy.date)                  
                                 from df_energy_card_change_energy                 
                                 where df_magnetic_card_transfer_amount.destiny_magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                             
                                       df_magnetic_card_transfer_amount.date >=  df_energy_card_change_energy.date)      
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id    
                /*Where df_magnetic_card_transfer_amount.date between '01/08/2012' and  '31/08/2012'*/)
                UNION ALL   
                (SELECT df_magnetic_card.company_id, df_magnetic_card_adjustment_amount.magnetic_card_id, df_magnetic_card_adjustment_amount.date,  
                    df_magnetic_card_adjustment_amount.number as document_number, 4::text as document_type,     
                    round(df_magnetic_card_adjustment_amount.lower_amount::numeric / df_energy_source.price,2) as output_units, 
                    df_magnetic_card_adjustment_amount.lower_amount as output_amount, 
                    round(df_magnetic_card_adjustment_amount.increasing_amount::numeric / df_energy_source.price,2) as input_units, df_magnetic_card_adjustment_amount.increasing_amount as input_amount,
                    df_energy_card_change_energy.energy_source_id                
                FROM df_magnetic_card_adjustment_amount
                INNER JOIN df_magnetic_card on  df_magnetic_card_adjustment_amount.magnetic_card_id =  df_magnetic_card.id      
                INNER JOIN df_energy_card_change_energy on 
                    df_magnetic_card_adjustment_amount.magnetic_card_id  = df_energy_card_change_energy.magnetic_card_id  and                 
                    df_energy_card_change_energy.date =                  
                                 (select max(df_energy_card_change_energy.date)                  
                                 from df_energy_card_change_energy                 
                                 where df_magnetic_card_adjustment_amount.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                             
                                       df_magnetic_card_adjustment_amount.date >=  df_energy_card_change_energy.date)      
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id   
                /*Where df_energy_card_adjustment_amount.date between '01/08/2012' and  '31/08/2012'*/)
                UNION ALL
                (SELECT df_magnetic_card.company_id, df_magnetic_card_transfer_dependence.magnetic_card_id, df_magnetic_card_transfer_dependence.date,  
                    df_magnetic_card_transfer_dependence.number as document_number, 6::text as document_type,      
                    round(df_magnetic_card_transfer_dependence.amount_sent::numeric / df_energy_source.price,2) as output_units, 
                    df_magnetic_card_transfer_dependence.amount_sent as output_amount, 
                    round(df_magnetic_card_transfer_dependence.amount_received::numeric / df_energy_source.price,2) as input_units, 
                    df_magnetic_card_transfer_dependence.amount_received as input_amount, df_energy_card_change_energy.energy_source_id       
                FROM df_magnetic_card_transfer_dependence
                INNER JOIN df_magnetic_card on  df_magnetic_card_transfer_dependence.magnetic_card_id =  df_magnetic_card.id   
                INNER JOIN df_energy_card_change_energy on df_magnetic_card_transfer_dependence.magnetic_card_id  = df_energy_card_change_energy.magnetic_card_id  and                 
                                 df_energy_card_change_energy.date =                  
                                 (select max(df_energy_card_change_energy.date)                  
                                 from df_energy_card_change_energy                 
                                 where df_magnetic_card_transfer_dependence.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id and                                             
                                       df_magnetic_card_transfer_dependence.date >=  df_energy_card_change_energy.date)    
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id
                /*Where df_energy_card_transfer_dependence.date between '01/08/2012' and  '31/08/2012'*/)
                UNION ALL   
                (select df_magnetic_card.company_id, df_energy_card_change_energy.magnetic_card_id, df_energy_card_change_energy.date, 'CPortador' , 5::text,0,0,0,0,         
                     (select energy_source_id          
                      from df_energy_card_change_energy as sec         
                      where sec.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id             
                          and sec.date < df_energy_card_change_energy.date                     
                      order by  sec.date desc         
                      limit 1 )    
                from df_energy_card_change_energy
                INNER JOIN df_magnetic_card on  df_energy_card_change_energy.magnetic_card_id =  df_magnetic_card.id       
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id    
                where date > '01/01/2000' /*where date between '01/08/2012' and  '31/08/2012'*/)
                UNION ALL   
                (select df_magnetic_card.company_id, df_energy_card_change_energy.magnetic_card_id, df_energy_card_change_energy.date, 'CPortador' as document_number, 
                        7::text as document_type, 0,0,0,0, df_energy_card_change_energy.energy_source_id    
                from df_energy_card_change_energy
                INNER JOIN df_magnetic_card on  df_energy_card_change_energy.magnetic_card_id =  df_magnetic_card.id
                INNER JOIN df_energy_source ON  df_energy_card_change_energy.energy_source_id  = df_energy_source.id    
                where date > '01/01/2000' /*where date between '01/08/2012' and  '31/08/2012'*/ )
                Order by 1, 9, 2, 4, 3
            )
        """)
    
df_energy_card_general_view() 
 
class df_energy_card_general_ledger_view(osv.osv):
    _name = 'df.energy.card.general.ledger.view'
    _auto = False
    _columns = {
            'magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Magnetic card', required=True),
            'date':fields.datetime('Dates', required=True),  
            'document_type':fields.selection ([('1','Carga'),('2','Cert. Traspaso'),('3','Tickect'),('4','Ajuste'),('5','Cambio Portador'),('6','Transferencia'),('7','Cambio Portador')], 'Document type', readonly=True),
            'document_number':fields.char('Document number', size=10, required=True), 
            'opening_balance_units':fields.float('Opening balance units',digits=(9,2), required=True),
            'opening_balance_amount':fields.float('Opening balance amount',digits=(9,2), required=True),
            'input_units':fields.float('Input units',digits=(9,2), required=True),
            'input_amount':fields.float('Input amount',digits=(9,2), required=True),
            'output_units':fields.float('Output units',digits=(9,2), required=True),
            'output_amount':fields.float('Output amount',digits=(9,2), required=True),
            'ending_balance_units':fields.float('Ending balance units',digits=(9,2), required=True),
            'ending_balance_amount':fields.float('Ending balance amount',digits=(9,2), required=True),
            'energy_source_id': fields.many2one('df.energy.source', 'Energy Source', required=True),  
                }
    
    def init(self, cr):
        
         cr.execute("""
            create or replace view df_energy_card_general_ledger_view as 
            (select  company_id, date, magnetic_card_id, document_type::character varying, document_number, 
                    case when document_type ='7'
                         then round( opening_balance_amount::numeric / price,2)::numeric(9,2)
                         else input_units::numeric(9,2)
                    end  as input_units,
                    case when document_type ='7'
                         then opening_balance_amount::numeric(9,2)
                         else input_amount::numeric(9,2)
                    end  as input_amount, 
                    case when document_type ='7'
                         then 0::numeric(9,2)
                         else round(opening_balance_amount::numeric / price,2)::numeric(9,2) 
                    end  as opening_balance_units,  
                    case when document_type ='7'
                         then 0::numeric(9,2)
                         else opening_balance_amount::numeric(9,2) 
                    end  as opening_balance_amount,         
                    case when document_type ='5'
                         then round(opening_balance_amount::numeric / price,2)::numeric(9,2)
                         else output_units::numeric(9,2)
                    end as output_units,
                    case when document_type ='5'
                         then opening_balance_amount::numeric(9,2)
                         else output_amount::numeric(9,2)
                    end  as output_amount,
                    case when document_type ='5'
                         then 0::numeric(9,2)
                         else round( (opening_balance_amount + input_amount - output_amount)::numeric / price,2)::numeric(9,2)
                    end  as  ending_balance_units, 
                    case when document_type ='5'
                         then 0::numeric(9,2)
                         else (opening_balance_amount::numeric(9,2) + input_amount - output_amount)::numeric(9,2)
                    end  as ending_balance_amount,   /*idcierre, */ princfin.energy_source_id 
             from (select company_id, /*idcierre,*/ magnetic_card_id, date, document_number, document_type, output_units, output_amount, input_units, input_amount, energy_source_id,   
                           case when princ.opening_balance_amount is null         
                                then  (select  sum(input_amount - output_amount)           
                                       from   (select b2.*, case when b.initial_balance is null                      
                                                                 then null                      
                                                                 else b.initial_balance                
                                                            end as opening_balance_amount,                  
                                                            case when b.initial_balance is null                      
                                                                 then null                      
                                                                 else b.initial_balance + input_amount - output_amount                 
                                                            end as ending_balance_amount               
                                               from (select DISTINCT ON(b1.magnetic_card_id) b1.magnetic_card_id, date, document_type, document_number, initial_balance                          
                                                     from df_energy_card_general_view as b1                     
                                                      inner join df_magnetic_card on df_magnetic_card.id = b1.magnetic_card_id                     
                                                      Order by b1.magnetic_card_id, date, document_type, document_number) as b          
                                               right join  df_energy_card_general_view as b2 on b.magnetic_card_id =b2.magnetic_card_id  and b.date = b2.date  and b.document_type = b2.document_type and  b.document_number = b2.document_number)  as c         
                                               where princ.magnetic_card_id = c.magnetic_card_id and   (c.date || c.document_type || c.document_number) < (princ.date || princ.document_type || princ.document_number)          
                                               group by c.magnetic_card_id          ) +         
                                      (select initial_balance         
                                       from df_energy_magnetic_card
                                       inner join df_magnetic_card on df_magnetic_card.id = df_energy_magnetic_card.magnetic_card_id          
                                       where df_energy_magnetic_card.id = princ.magnetic_card_id )         
                                else princ.opening_balance_amount   
                           end  as opening_balance_amount, ending_balance_amount 
                   from ( select a2.*, case when a.initial_balance is null          
                                            then null          
                                            else a.initial_balance       
                                       end as opening_balance_amount,       
                                       case when a.initial_balance is null            
                                            then null            
                                            else a.initial_balance + a2.input_amount - a2.output_amount        
                                       end as ending_balance_amount         
                          from (select DISTINCT ON(a1.magnetic_card_id) a1.magnetic_card_id , date , document_type, document_number,  initial_balance            
                                from df_energy_card_general_view as a1               
                                inner join df_magnetic_card on df_magnetic_card.id = a1.magnetic_card_id               
                                Order by a1.magnetic_card_id, date, document_type, document_number
                                ) as a         
                          right join  df_energy_card_general_view as a2 on    a.magnetic_card_id = a2.magnetic_card_id   and  a.date = a2.date  and  a.document_type = a2.document_type and  a.document_number = a2.document_number
                         ) as princ
                   ) as princfin 
             inner join df_energy_source on princfin.energy_source_id = df_energy_source.id ) 
             union all 
             (SELECT  df_magnetic_card.company_id, /*nom_cierre.fechafin, */ '2012/10/01'::date as date, df_magnetic_card.id, '0'::character varying as document_type, '-'::text as document_number, 0::numeric(9,2)  as input_units, 
                      0::numeric(9,2)  as input_amount, round(initial_balance::numeric / price,2)::numeric(9,2)  as opening_balance_units, initial_balance::numeric(9,2)  as opening_balance_amount, 
                      0::numeric(9,2)  as output_units, 0::numeric(9,2)  as output_amount, round(initial_balance::numeric  / price,2)::numeric(9,2)  as ending_balance_units, 
                      initial_balance::numeric(9,2)  as ending_balance_amount,  df_energy_magnetic_card.energy_source_id  
              FROM  df_energy_magnetic_card
              inner join df_magnetic_card on df_magnetic_card.id = df_energy_magnetic_card.magnetic_card_id   
              inner join df_energy_source on df_energy_magnetic_card.energy_source_id = df_energy_source.id  
              LEFT OUTER JOIN df_energy_card_general_view ON df_energy_magnetic_card.magnetic_card_id  = df_energy_card_general_view.magnetic_card_id                                  
              WHERE df_energy_card_general_view.magnetic_card_id IS NULL  and  df_magnetic_card.active = true)
              order by  magnetic_card_id , date , document_type, document_number
                
         """)
        
        
        #=======================================================================
        #records = cr.dictfetchall()
        #d={}
 
        #=======================================================================
        # for record in records:
        #    d={'magnetic_card_id': record['magnetic_card_id'], 'date': record['date'], 'document_type': record['document_type'], 'document_number':record['document_number'],  'opening_balance_units':record['opening_balance_units'], 'opening_balance_amount':record['opening_balance_amount'], 'input_units':record['input_units'], 'input_amount':record['input_amount'], 'output_units':record['output_units'],  'output_amount':record['output_amount'],  'ending_balance_units':record['ending_balance_units'],   'ending_balance_amount':record['ending_balance_amount'],  'energy_source_id':record['energy_source_id']}
        #    self.pool.get('df.energy.card.general.ledger').create(cr, uid, d, context=context) 
        #    
        # return {}    
        #=======================================================================
    
df_energy_card_general_ledger_view()     
    
#=============================
class df_energy_magnetic_card_account(osv.osv):
    _name = 'df.energy.magnetic.card.account'
    
    _columns = {                
                'account_id': fields.many2one('account.account', 'Account Code', required=True),
                'account_type': fields.selection ([('D','Débito en Carga'),('H','Haber en Carga'),('G','Gasto'),('A','Anticipo'),('E','Op. Dependencia Entrada'),('S','Op. Dependencia Salida')], 'Account type', required=True), 
                'magnetic_card_id': fields.many2one('df.magnetic.card', 'Magnetic Card'),
                'energy_source_id': fields.many2one('df.energy.source', 'Energy Source'),
                'supplier_id': fields.many2one('res.partner', 'Supplier'),
                'worker_id': fields.many2one('hr.employee', 'Employee'),
                'dependence_id': fields.many2one('res.company', 'Dependence'),
                'account_line_id': fields.one2many('df.magnetic.card.account.line', 'card_account_id', 'Cost Centers' ),
               }
    
    def onchange_account_type(self, cr, uid, ids, account_type):
         v = {}
        # if account_type != 'G':
        #    v['account_line_id']= ''
         return {'value': v}
        
    
df_energy_magnetic_card_account()    

class df_magnetic_card_account_line(osv.osv):
    _name = 'df.magnetic.card.account.line'
   
       
    _columns = {
                'card_account_id': fields.many2one('df.energy.magnetic.card.account', 'Card Account', required=True, ondelete='cascade', readonly = True),
                'ccost_id': fields.many2one('account.analytic.account', 'Cost Center', required=True ),

                }


#=========================================
class df_magnetic_card_load(osv.osv):
    _name = 'df.magnetic.card.load'
    _inherit = 'df.magnetic.card.load'
    _columns = {
                'magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Magnetic card',required=True, readonly=True, states={'draft':[('readonly',False)]}),
                'account_move_id': fields.many2one('account.move', 'Account Move'),
                'close_date': fields.datetime('Dates of close'),
                }
    
    def unlink(self, cr, uid, ids, context=None):
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_id.id != False:
            if obj[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
        
        return super(df_magnetic_card_load, self).unlink(cr, uid, ids, context)
            
            
        
    
    def load_new(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        load = self.browse(cr,uid,ids)
        if load[0].account_move_id.id != False:
            if load[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(load[0].account_move_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'draft', 'account_move_id':''})
            
            
        return True
    
    def load_close(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        load = self.browse(cr,uid,ids)
        period_obj = self.pool.get('account.period')
        journal = self.pool.get('account.journal')        
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        #TODO arreglar esto para cuando se arregle lo de los diarios
        journal_id =journal.search(cr, uid, [('code', '=', 'TMC')])
        journal_obj = journal.browse(cr,uid,journal_id) 
        
        #Para las cuentas en el debito
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the debit account."))
        
        #Para las cuentas en el haber
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the credit account."))
        
        for lo in load:
        
            #saber porque esta abierta las cuentas
            magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
            energy_source = card_account_setup_obj[0].energy_source_id.id
            supplier = card_account_setup_obj[0].supplier_id.id
            worker = card_account_setup_obj[0].worker_id.id
            
            
            if magnetic_card != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif energy_source != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif worker != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif supplier != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            else:
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
                
           
            #saber porque esta abierta las cuentas
            magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
            energy_source = card_account_setup_obj[0].energy_source_id.id
            supplier = card_account_setup_obj[0].supplier_id.id
            worker = card_account_setup_obj[0].worker_id.id
            
          
            if magnetic_card != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id    
            elif energy_source != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            elif worker != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            elif supplier != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',lo.magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            else:
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H')])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            
            date = lo.date
            reference = lo.number
            period_ids = period_obj.find(cr, uid, date, context=None)
            amount = lo.amount
            name = self.pool.get('ir.sequence').next_by_id(cr,uid,journal_obj[0].sequence_id.id)
            
            #comp_credit = 'LOAD/mc-'+energy_magnetic_card_obj[0].name+'/load-'+load[0].number+'/credit'
            #comp_debit = 'LOAD/mc-'+energy_magnetic_card_obj[0].name+'/load-'+load[0].number+'/debit'
            
            move_vals = {
                    'name': name,
                    'date': date,
                    'ref': reference,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    'module': 'df_energy_magnetic_card',
                    'narration': 'Carga de tarjeta',
                    }
            move_id = move_obj.create(cr, uid, move_vals, context=None)
            move_line_obj.create(cr, uid, {
                    'name': 'Prueba',
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': credit_account.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    #'currency_id': company_currency <> current_currency and  current_currency or False,
                    #'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                    'date': date,
                })
            move_line_obj.create(cr, uid, {
                    'name': 'Prueba3',
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': debit_account.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    #'currency_id': company_currency <> current_currency and  current_currency or False,
                    #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                    #'analytic_account_id': line.asset_id.category_id.account_analytic_id.id,
                    'date': date,
                })
            
            self.write(cr, uid, ids, {'state':'confirmed', 'account_move_id':move_id})
         
        
        return True
    
df_magnetic_card_load()

class df_magnetic_card_transfer_dependence(osv.osv):
    _name = 'df.magnetic.card.transfer.dependence'
    _inherit = 'df.magnetic.card.transfer.dependence'
    
    _columns = {
                'magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Magnetic card', required=True, readonly=True, states={'draft':[('readonly',False)]}),
                'account_move_id': fields.many2one('account.move', 'Account Move'),
                'close_date': fields.datetime('Dates of close'),
                }
    
    def unlink(self, cr, uid, ids, context=None):
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_id.id != False:
            if obj[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
        
        return super(df_magnetic_card_transfer_dependence, self).unlink(cr, uid, ids, context)
    
    def transfer_dependence_new(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid, context= None)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_id.id != False:
            if obj[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(obj[0].account_move_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'draft', 'account_move_id':''})
            
            
        return True
    
    def transfer_dependence_close(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        period_obj = self.pool.get('account.period')
        journal = self.pool.get('account.journal')        
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        #TODO arreglar esto para cuando se arregle lo de los diarios
        journal_id =journal.search(cr, uid, [('code', '=', 'TMC')])
        journal_obj = journal.browse(cr,uid,journal_id) 
        
        #Para las cuentas en el debito
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the debit account."))
        
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
        energy_source = card_account_setup_obj[0].energy_source_id.id
        supplier = card_account_setup_obj[0].supplier_id.id
        worker = card_account_setup_obj[0].worker_id.id
        
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        
        #Para las cuentas en el haber
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'S')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the credit account."))
        
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
        energy_source = card_account_setup_obj[0].energy_source_id.id
        supplier = card_account_setup_obj[0].supplier_id.id
        worker = card_account_setup_obj[0].worker_id.id
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id    
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        
        date = obj[0].date
        reference = obj[0].number
        period_ids = period_obj.find(cr, uid, date, context=None)
        
        if obj[0].amount_sent != 0:
            amount = obj[0].amount_sent
        else:
            #Para las cuentas en el debito
            card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'E')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            #saber porque esta abierta las cuentas
            magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
            energy_source = card_account_setup_obj[0].energy_source_id.id
            supplier = card_account_setup_obj[0].supplier_id.id
            worker = card_account_setup_obj[0].worker_id.id
            
            if magnetic_card != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'E'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif energy_source != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'E'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif worker != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'E'),('energy_source_id','=',energy_magnetic_card_obj[0].worker_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif supplier != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'E'),('energy_source_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            else:
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'E')])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            
            amount = obj[0].amount_received
            account_aux = debit_account
            debit_account = credit_account
            credit_account = account_aux
        
        name = self.pool.get('ir.sequence').next_by_id(cr,uid,journal_obj[0].sequence_id.id)
        #name = 'LOAD/'+energy_magnetic_card_obj[0].name+'/'+load[0].number
        
        move_vals = {
                'name': name,
                'date': date,
                'ref': reference,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                'module': 'df_energy_magnetic_card',
                'narration': 'Transferencia de tarjeta',
                }
        move_id = move_obj.create(cr, uid, move_vals, context=None)
        move_line_obj.create(cr, uid, {
                'name': 'Prueba',
                'ref': reference,
                'move_id': move_id,
                'account_id': credit_account.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                'date': date,
            })
        move_line_obj.create(cr, uid, {
                'name': 'Prueba2',
                'ref': reference,
                'move_id': move_id,
                'account_id': debit_account.id,
                'credit': 0.0,
                'debit': amount,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                #'analytic_account_id': line.asset_id.category_id.account_analytic_id.id,
                'date': date,
            })
         
        self.write(cr, uid, ids, {'state':'confirmed', 'account_move_id':move_id})
        return True

df_magnetic_card_transfer_dependence()

class df_magnetic_card_adjustment_amount(osv.osv):
    _name = 'df.magnetic.card.adjustment.amount'
    _inherit = 'df.magnetic.card.adjustment.amount'
    
    _columns = {
                'magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Magnetic card', required=True, readonly=True, states={'draft':[('readonly',False)]}),
                'account_move_id': fields.many2one('account.move', 'Account Move'),
                'close_date': fields.datetime('Dates of close'),
                }
    
    def unlink(self, cr, uid, ids, context=None):
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_id.id != False:
            if obj[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
        
        return super(df_magnetic_card_adjustment_amount, self).unlink(cr, uid, ids, context)
    
    def adjustment_amount_new(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_id.id != False:
            if obj[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(obj[0].account_move_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'draft', 'account_move_id':''})
                
        return True
    
    def adjustment_amount_close(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        period_obj = self.pool.get('account.period')
        journal = self.pool.get('account.journal')        
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        #TODO arreglar esto para cuando se arregle lo de los diarios
        journal_id =journal.search(cr, uid, [('code', '=', 'TMC')])
        journal_obj = journal.browse(cr,uid,journal_id) 
        
        if obj[0].expense == False:
        
            #Para las cuentas en el debito
            card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            
            if len(card_account_setup_obj) == 0:
                raise osv.except_osv(_("Error !"), _("You have not set the debit account."))
            
            #saber porque esta abierta las cuentas
            magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
            energy_source = card_account_setup_obj[0].energy_source_id.id
            supplier = card_account_setup_obj[0].supplier_id.id
            worker = card_account_setup_obj[0].worker_id.id
            
            
            if magnetic_card != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif energy_source != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif worker != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif supplier != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            else:
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'D')])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
        else:
            ccost = obj[0].ccost_id.id
            card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
            card_account_setup_line = self.pool.get('df.magnetic.card.account.line').search(cr, uid, [('ccost_id', '=', ccost)])
            card_account_setup_id = self.pool.get('df.energy.magnetic.card.account').search(cr, uid, [('account_line_id', '=', card_account_setup_line[0])])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            debit_account = card_account_setup_obj[0].account_id
        
        #Para las cuentas en el haber
        card_account_setup = self.pool.get('df.energy.magnetic.card.account') 
        card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H')])
        card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
        
        if len(card_account_setup_obj) == 0:
            raise osv.except_osv(_("Error !"), _("You have not set the credit account."))
        
        #saber porque esta abierta las cuentas
        magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
        energy_source = card_account_setup_obj[0].energy_source_id.id
        supplier = card_account_setup_obj[0].supplier_id.id
        worker = card_account_setup_obj[0].worker_id.id
        
        if magnetic_card != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id    
        elif energy_source != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        elif worker != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        elif supplier != False:
            energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',obj[0].magnetic_card_id.id)]) 
            energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        else:
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'H')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
            credit_account = card_account_setup_obj[0].account_id
        
        date = obj[0].date
        reference = obj[0].number
        period_ids = period_obj.find(cr, uid, date, context=None)
        
        if obj[0].lower_amount == 0:
            amount = obj[0].increasing_amount
        else:
            amount = obj[0].lower_amount
            account = credit_account
            credit_account = debit_account
            debit_account = account
        name = self.pool.get('ir.sequence').next_by_id(cr,uid,journal_obj[0].sequence_id.id)
        #name = 'LOAD/'+energy_magnetic_card_obj[0].name+'/'+load[0].number
        
        move_vals = {
                'name': name,
                'date': date,
                'ref': reference,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                'module': 'df_energy_magnetic_card',
                'narration': 'Ajuste de tarjeta',
                }
        move_id = move_obj.create(cr, uid, move_vals, context=None)
        move_line_obj.create(cr, uid, {
                'name': 'Prueba',
                'ref': reference,
                'move_id': move_id,
                'account_id': credit_account.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': period_ids and period_ids[0] or False,
                'journal_id': journal_obj[0].id,
                #'currency_id': company_currency <> current_currency and  current_currency or False,
                #'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                'date': date,
            })
        if obj[0].expense == False:
            move_line_obj.create(cr, uid, {
                    'name': 'Prueba2',
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': debit_account.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    #'currency_id': company_currency <> current_currency and  current_currency or False,
                    #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                    #'analytic_account_id': line.asset_id.category_id.account_analytic_id.id,
                    'date': date,
                })
        else:
            move_line_obj.create(cr, uid, {
                    'name': 'Prueba2',
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': debit_account.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    #'currency_id': company_currency <> current_currency and  current_currency or False,
                    #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                    'analytic_account_id': obj[0].ccost_id.id,
                    'date': date,
                })
            
        self.write(cr, uid, ids, {'state':'confirmed', 'account_move_id':move_id}) 
        
        return True

df_magnetic_card_adjustment_amount()

class df_magnetic_card_consume(osv.osv):
    _name = 'df.magnetic.card.consume'
    _inherit = 'df.magnetic.card.consume'
    _columns = {
                'magnetic_card_id': fields.many2one('df.energy.magnetic.card', 'Magnetic card',required=True, readonly=True, states={'draft':[('readonly',False)]}),
                'account_move_id': fields.many2one('account.move', 'Account Move'),
                'close_date': fields.datetime('Dates of close'),
                }
    
    def unlink(self, cr, uid, ids, context=None):
        obj = self.browse(cr,uid,ids)
        if obj[0].account_move_id.id != False:
            if obj[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
        
        return super(df_magnetic_card_consume, self).unlink(cr, uid, ids, context)
    
    def consume_new(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        load = self.browse(cr,uid,ids)
        if load[0].account_move_id.id != False:
            if load[0].account_move_id.state != 'draft':
                raise osv.except_osv(_("Error !"), _("Journal posted."))
            else:
                list = []
                list.append(load[0].account_move_id.id)            
                self.pool.get('account.move').unlink(cr, uid, list, None, True)
                self.write(cr, uid, ids, {'state':'draft', 'account_move_id':''})
            
            
        return True
    
    def consume_close(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        obj = self.browse(cr,uid,ids)
        for ob in obj:
       
            period_obj = self.pool.get('account.period')
            journal = self.pool.get('account.journal')        
            move_obj = self.pool.get('account.move')
            move_line_obj = self.pool.get('account.move.line')
            #TODO arreglar esto para cuando se arregle lo de los diarios
            journal_id =journal.search(cr, uid, [('code', '=', 'TMC')])
            journal_obj = journal.browse(cr,uid,journal_id)
           
            #Para las cuentas en el debito
            card_account_setup = self.pool.get('df.energy.magnetic.card.account')
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'G')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
           
            if len(card_account_setup_obj) == 0:
                raise osv.except_osv(_("Error !"), _("You have not set the debit account."))
           
            #saber porque esta abierta las cuentas
            magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
            energy_source = card_account_setup_obj[0].energy_source_id.id
            supplier = card_account_setup_obj[0].supplier_id.id
            worker = card_account_setup_obj[0].worker_id.id
           
           
            if magnetic_card != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'G'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif energy_source != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'G'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif worker != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'G'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            elif supplier != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'G'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
            else:
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'G')])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
               
           
            #Para las cuentas en el haber
            card_account_setup = self.pool.get('df.energy.magnetic.card.account')
            card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A')])
            card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
           
            if len(card_account_setup_obj) == 0:
                raise osv.except_osv(_("Error !"), _("You have not set the credit account."))
           
            #saber porque esta abierta las cuentas
            magnetic_card = card_account_setup_obj[0].magnetic_card_id.id
            energy_source = card_account_setup_obj[0].energy_source_id.id
            supplier = card_account_setup_obj[0].supplier_id.id
            worker = card_account_setup_obj[0].worker_id.id
           
         
            if magnetic_card != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('magnetic_card_id','=',energy_magnetic_card_obj[0].id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id    
            elif energy_source != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('energy_source_id','=',energy_magnetic_card_obj[0].energy_source_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            elif worker != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('worker_id','=',energy_magnetic_card_obj[0].worker_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            elif supplier != False:
                energy_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr,uid,[('magnetic_card_id','=',ob.magnetic_card_id.id)])
                energy_magnetic_card_obj = self.pool.get('df.energy.magnetic.card').browse(cr,uid,energy_magnetic_card)
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A'),('supplier_id','=',energy_magnetic_card_obj[0].supplier_id.id)])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
            else:
                card_account_setup_id = card_account_setup.search(cr, uid, [('account_type', '=', 'A')])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                credit_account = card_account_setup_obj[0].account_id
           
            date = ob.date
            reference = ob.number
            period_ids = period_obj.find(cr, uid, date, context=None)
            amount = 0
            for line in ob.consume_line_id:
                amount = amount + line.amount
           
            name = self.pool.get('ir.sequence').next_by_id(cr,uid,journal_obj[0].sequence_id.id)
           
            comp_credit = 'CONSUME/'+ob.magnetic_card_id.name+'/'+ob.number+'/credit'
            comp_debit = 'CONSUME/'+ob.magnetic_card_id.name+'/'+ob.number+'/debit'
           
            move_vals = {
                    'name': name,
                    'date': date,
                    'ref': reference,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    'module': 'df_energy_magnetic_card',
                    'narration': 'Consumo de tarjeta',
                    }
            move_id = move_obj.create(cr, uid, move_vals, context=None)
            move_line_obj.create(cr, uid, {
                    'name': comp_credit,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': credit_account.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': period_ids and period_ids[0] or False,
                    'journal_id': journal_obj[0].id,
                    #'currency_id': company_currency <> current_currency and  current_currency or False,
                    #'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                    'date': date,
                })
           
            indicator_id = ob.magnetic_card_id.energy_source_id.indicator_id.id
            for line in ob.consume_line_id:
                ccost = line.ccost_id.id
                amount = line.amount
               
               
                card_account_setup_line = self.pool.get('df.magnetic.card.account.line').search(cr, uid, [('ccost_id', '=', ccost)])
                card_account_setup_id = self.pool.get('df.energy.magnetic.card.account').search(cr, uid, [('account_line_id', '=', card_account_setup_line[0])])
                card_account_setup_obj = card_account_setup.browse(cr,uid,card_account_setup_id)
                debit_account = card_account_setup_obj[0].account_id
               
                move_line_obj.create(cr, uid, {
                        'name': comp_debit,
                        'ref': reference,
                        'move_id': move_id,
                        'account_id': debit_account.id,
                        'credit': 0.0,
                        'debit': amount,
                        'period_id': period_ids and period_ids[0] or False,
                        'journal_id': journal_obj[0].id,
                        #'currency_id': company_currency <> current_currency and  current_currency or False,
                        #'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                        'analytic_account_id': ccost,
                        'date': date,
                        'indicator_id': indicator_id,
                           
                    })
           
            self.write(cr, uid, ids, {'state':'confirmed', 'account_move_id':move_id})
         
       
        return True
    
df_magnetic_card_consume()

