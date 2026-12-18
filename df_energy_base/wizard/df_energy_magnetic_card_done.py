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
import calendar
import time


class df_energy_magnetic_card_done(osv.osv_memory):
    _name = 'df.magnetic.card.done'
    _description = 'Cerrar periodo'
    _columns = {
       'insurance': fields.boolean('Insurance'), 
       'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
       'age': fields.char('Year', size=4),      
    }
    
    def confirm(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
       
       
       
        ban = False
        time_format = "%Y-%m-%d %H:%M:%S"
       
        objet_confirm = self.browse(cr, uid, ids[0], context=context)
        #periods = self.pool.get('account.period').find(cr, uid)
        #period = self.pool.get('account.period').browse(cr, uid, periods)
        company = self.pool.get('res.company')._company_default_get(cr, uid, 'df.magnetic.card', context=context),
       
        #aux = period[0].date_start
       
        date = calendar.monthrange(int(objet_confirm.age),int(objet_confirm.month))
       
        if objet_confirm.month < 10:
            start_date = str(objet_confirm.age)+'-0'+str(objet_confirm.month)+'-01 00:00:00'
            start_stop = str(objet_confirm.age)+'-0'+str(objet_confirm.month)+'-'+str(date[1])+' 23:59:59'
        else:
            start_date = str(objet_confirm.age)+'-'+str(objet_confirm.month)+'-01 00:00:00'
            start_stop = str(objet_confirm.age)+'-'+str(objet_confirm.month)+'-'+str(date[1])+ ' 23:59:59'
           
       
       
        if objet_confirm.insurance:    
        
            obj_model = self.pool.get('ir.model')
            
            if (obj_model.search(cr, uid, [('model','=', 'df.energy.electricity.readings')], context = context)):
                readings = self.pool.get('df.energy.electricity.readings')
                cant_readings = readings.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                if len(cant_readings) != 0:
                    raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
               
                cant_readings = readings.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                readingss = readings.browse(cr, uid, cant_readings)
                for r in readingss:
                    readings.write(cr, uid, r.id,{'state': 'done', 'close_date': start_stop})
                ban = True
                
            if (obj_model.search(cr, uid, [('model','=', 'df.energy.electricity.reading.reactive')], context = context)):
                readings_reative = self.pool.get('df.energy.electricity.reading.reactive')
                cant_readings_reative = readings_reative.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                if len(cant_readings_reative) != 0:
                    raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
               
                cant_readings_reative = readings_reative.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                readingss_reative = readings.browse(cr, uid, cant_readings_reative)
                for r in readingss_reative:
                    readings_reative.write(cr, uid, r.id,{'state': 'done', 'close_date': start_stop})
                ban = True
                   
            if (obj_model.search(cr, uid, [('model','=', 'df.energy.stock.receive')], context = context)):
                receive = self.pool.get('df.energy.stock.receive')
                cant_receives = receive.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                if len(cant_receives) != 0:
                    raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
               
                cant_receives = receive.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                receives = receive.browse(cr, uid, cant_receives)
                for r in receives:
                    receive.write(cr, uid, r.id,{ 'state': 'done', 'close_date': start_stop})
                ban = True
                   
            if (obj_model.search(cr, uid, [('model','=', 'df.energy.stock.consume')], context = context)):
                consume_stock = self.pool.get('df.energy.stock.consume')
                cant_consumes_stock = consume_stock.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                if len(cant_consumes_stock) != 0:
                    raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
               
                cant_consumes_stock = consume_stock.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                consumes_stock = consume_stock.browse(cr, uid, cant_consumes_stock)
                for c in consumes_stock:
                    consume_stock.write(cr, uid, c.id,{ 'state': 'done', 'close_date': start_stop})
                ban = True
                   
            if (obj_model.search(cr, uid, [('model','=', 'df.magnetic.card.load')], context = context)):
                load = self.pool.get('df.magnetic.card.load')
                consume = self.pool.get('df.magnetic.card.consume')
                transfer_amount = self.pool.get('df.magnetic.card.transfer.amount')
                transfer_dependence = self.pool.get('df.magnetic.card.transfer.dependence')
                adjustment_amount = self.pool.get('df.magnetic.card.adjustment.amount')
                deliver = self.pool.get('df.magnetic.card.deliver')
                change_energy = self.pool.get('df.energy.card.change.energy')
            
                cant_load = load.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                cant_consume = consume.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                cant_transfer_dependence = transfer_dependence.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                cant_adjustment_amount = adjustment_amount.search(cr, uid, [('close_date', '=', start_stop), ('company_id', '=' , company[0])])
                if (len(cant_load) != 0) or (len(cant_consume) != 0) or (len(cant_transfer_dependence) != 0 or (len(cant_adjustment_amount) != 0)):
                    raise osv.except_osv(_("Warning !"), _("Previously closed period can not close it again"))
           
           
                
                cant_load = load.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_consume = consume.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_transfer_dependence = transfer_dependence.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_adjustment_amount = adjustment_amount.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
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
               
                cant_load = load.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_consume = consume.search(cr, uid, [('state', '=', 'confirmed'), ('date', '=>', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_transfer_dependence = transfer_dependence.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_adjustment_amount = adjustment_amount.search(cr, uid, [('state', '=', 'confirmed'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_transfer_amount = transfer_amount.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                cant_change_energy = change_energy.search(cr, uid, [('state', '=', 'draft'), ('date', '>=', start_date), ('date', '<=', start_stop), ('company_id', '=' , company[0])])
                       
               
                loads = load.browse(cr, uid, cant_load)
                consumes = load.browse(cr, uid, cant_consume)
                transfer_dependences = load.browse(cr, uid, cant_transfer_dependence)
                adjustment_amounts = load.browse(cr, uid, cant_adjustment_amount)
                #delivers = load.browse(cr, uid, cant_deliver)
                transfer_amounts = transfer_amount.browse(cr, uid, cant_transfer_amount)
                change_energys = change_energy.browse(cr, uid, cant_change_energy)
               
               
                for l in loads:
                    load.write(cr, uid, l.id,{ 'state': 'done', 'close_date': start_stop})
                for c in consumes:
                    consume.write(cr, uid, c.id,{ 'state': 'done', 'close_date': start_stop})                
                for td in transfer_dependences:
                    transfer_dependence.write(cr, uid, td.id,{ 'state': 'done', 'close_date': start_stop})
                for aa in adjustment_amounts:
                    adjustment_amount.write(cr, uid, aa.id,{ 'state': 'done', 'close_date': start_stop})
                #for d in delivers:
                #    deliver.write(cr, uid, d.id,{ 'state': 'done', 'close_date': start_stop})
                for ta in transfer_amounts:
                    transfer_amount.write(cr, uid, ta.id,{ 'state': 'done', 'close_date': start_stop})
                for ce in change_energys:
                    change_energy.write(cr, uid, ce.id,{ 'state': 'done', 'close_date': start_stop})
                ban = True
                   
                
            
            if ban == False:
                raise osv.except_osv(("Error !"), _("Error."))
            else:
                return {'type': 'ir.actions.act_window_close'}
            
                
                
       
        else:
            raise osv.except_osv(("Error !"), _("Must be insurance."))
        
           
df_energy_magnetic_card_done()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

