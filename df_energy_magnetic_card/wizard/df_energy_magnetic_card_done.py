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


class df_energy_magnetic_card_done(osv.osv_memory):
    _name = 'df.magnetic.card.done'
    _description = 'Cerrar periodo'
    _columns = {
       'insurance': fields.boolean('Insurance'),       
    }
    
    def confirm(self, cr, uid, ids, context=None): 
        if context is None:
            context = {}
        
        periods = self.pool.get('account.period').find(cr, uid)
        period = self.pool.get('account.period').browse(cr, uid, periods)
        start_date = period[0].date_start
        start_stop = period[0].date_stop
        
        load = self.pool.get('df.magnetic.card.load')
        consume = self.pool.get('df.magnetic.card.consume')
        transfer_amount = self.pool.get('df.magnetic.card.transfer.amount')
        transfer_dependence = self.pool.get('df.magnetic.card.transfer.dependence')
        adjustment_amount = self.pool.get('df.magnetic.card.adjustment.amount')
        deliver = self.pool.get('df.magnetic.card.deliver')
        change_energy = self.pool.get('df.energy.card.change.energy')
        
        #cierre de electricidad
        #readings = self.pool.get('df.energy.electricity.readings')
        
        
        objet_confirm = self.browse(cr, uid, ids[0], context=context)
        
        if objet_confirm.insurance: 
            cant_load = load.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_consume = consume.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_transfer_dependence = transfer_dependence.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_adjustment_amount = adjustment_amount.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
            #cant_deliver = deliver.search(cr, uid, [('state', '=', 'draft'), ('state', '=', 'waiting'), ('date', '>', start_date), ('date', '<', start_stop)])
            
            if len(cant_load) != 0:
                raise osv.except_osv(_("Warning !"), _("Load in state draft"))
            if len(cant_consume) != 0:
                raise osv.except_osv(_("Warning !"), _("Consume in state draft"))
            if len(cant_transfer_dependence) != 0:
                raise osv.except_osv(_("Warning !"), _("Transfer dependence in state draft"))
            if len(cant_adjustment_amount) != 0:
                raise osv.except_osv(_("Warning !"), _("Adjustment amount in state draft"))
            #if len(cant_deliver) != 0:
            #    raise osv.except_osv(_("Warning !"), _("Deliver in state draft or state waiting"))
            
            cant_load = load.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_consume = consume.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_transfer_dependence = transfer_dependence.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_adjustment_amount = adjustment_amount.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_transfer_amount = transfer_amount.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
            cant_change_energy = change_energy.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
            #cant_readings = readings.search(cr, uid, [('state', '=', 'draft'), ('date', '>', start_date), ('date', '<', start_stop)])
                   
            loads = load.browse(cr, uid, cant_load)
            consumes = load.browse(cr, uid, cant_consume)
            transfer_dependences = load.browse(cr, uid, cant_transfer_dependence)
            adjustment_amounts = load.browse(cr, uid, cant_adjustment_amount)
            #delivers = load.browse(cr, uid, cant_consume)
            transfer_amounts = transfer_amount.browse(cr, uid, cant_transfer_amount)
            change_energys = change_energy.browse(cr, uid, cant_change_energy)
            #readingss = readings.browse(cr, uid, cant_readings)
            
            for l in loads:
                load.write(cr, uid, l.id,{ 'state': 'done'})
            for c in consumes:
                consume.write(cr, uid, c.id,{ 'state': 'done'})                
            for td in transfer_dependences:
                transfer_dependence.write(cr, uid, td.id,{ 'state': 'done'})
            for aa in adjustment_amounts:
                adjustment_amount.write(cr, uid, aa.id,{ 'state': 'done'})
            #for d in delivers:
            #    load.write(cr, uid, d.id,{ 'state': 'done'})
            for ta in transfer_amounts:
                transfer_amount.write(cr, uid, ta.id,{ 'state': 'done'}) 
            for ce in change_energys:
                change_energy.write(cr, uid, ce.id,{ 'state': 'done'}) 
            #for r in readingss:
            #    readings.write(cr, uid, r.id,{ 'state': 'done'})
            
            return {'type': 'ir.actions.act_window_close'}
        
           
df_energy_magnetic_card_done()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

