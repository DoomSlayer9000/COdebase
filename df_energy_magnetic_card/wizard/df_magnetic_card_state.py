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


class df_energy_magnetic_card_state(osv.osv_memory):
    _name = 'df.magnetic.card.state'
    _description = 'Cerrar Carga Inicial'
    _columns = {
       'insurance': fields.boolean('Insurance'),
       'company_id': fields.many2one('res.company', 'Company',select=1),       
    }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.versat.import', context=c),     
    }
    
    def confirm(self, cr, uid, ids, context=None): 
        if context is None:
            context = {}
        
        objet_confirm = self.browse(cr, uid, ids[0], context=context)
        
        cant_magnetic_card = self.pool.get('df.energy.magnetic.card').search(cr, uid, [('state', '=', 'assigned'), ('company_id', '=', objet_confirm.company_id.id)], count = True)
        if cant_magnetic_card != 0:
            raise osv.except_osv(_("Warning !"), _("Initial load closed"))
        
        
        
        
        if objet_confirm.insurance:        
            magnetic_card_ids = self.pool.get('df.energy.magnetic.card').search(cr, uid, [('state', '=', 'new'), ('company_id', '=', objet_confirm.company_id.id)])
            magnetic_card = self.pool.get('df.energy.magnetic.card').browse(cr, uid, magnetic_card_ids)
            for m in magnetic_card:
                
                self.pool.get('df.energy.magnetic.card').write(cr, uid, m.id,{ 'state': 'assigned', 'initial_balance': m.current_balance }) 
                
            
            
            #==================================================================
            # journal_obj = self.pool.get('account.journal')
            # if journal_obj.search(cr, uid, [('name', '=', 'Energy Journal')], count = True) == 0:
            #    journal_obj.create(cr, uid, {
            #        'name': 'Energy Journal',
            #        'code': 'ENJ',
            #        'type': 'general',
            #        'view_id': '3',            
            #    }, context=context)
            #==================================================================
            
            
            
            return {'type': 'ir.actions.act_window_close'}
        
           
df_energy_magnetic_card_state()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

