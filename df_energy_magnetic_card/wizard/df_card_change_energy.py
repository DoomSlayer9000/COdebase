from osv import fields, osv
from tools.translate import _
import pooler
import time


class df_card_change_energy(osv.osv_memory):
    """
    Cerrar carga inicial en las tarjetas seleccionadas
    """
    _name = "df.card.change.energy"
    _description = "Confirmar cambio portador"
    
    _columns = {
            'energy_source_id_new': fields.many2one('df.energy.source', 'Energy source', required=True),
            'date': fields.datetime('Dates', required=True),
                }
 
    _defaults = {
            'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
                }   
            
    def confirm(self, cr, uid, ids, context=None):
        
        if context is None:
            context = {}
        
        magnetic_card_ref = self.pool.get('df.energy.magnetic.card').read(cr, uid, context['active_ids'], ['name', 'energy_source_id','current_balance' ], context=context)
        
        objet_confirm = self.browse(cr, uid, ids[0], context=context)
        
        type1 = self.pool.get('df.energy.source').browse(cr,uid,objet_confirm.energy_source_id_new.id)
        type2 = self.pool.get('df.energy.source').browse(cr, uid, magnetic_card_ref[0]['energy_source_id'][0])
         
        if type1.type_id.id != type2.type_id.id:
            raise osv.except_osv(_("Error !"), _("The new energy source must have the same type of energy source as the previous, if the magnetic card has a balance greater than zero."))
            
        for record in magnetic_card_ref:                
            magnetic_card = self.pool.get('df.energy.magnetic.card').browse(cr, uid,  record['id']) 
            if magnetic_card.energy_source_id.id == objet_confirm.energy_source_id_new:
                raise osv.except_osv(_("Warning !"), _("You can not select the same energy source."))
            
            
            res1 = {'date': objet_confirm.date, 'magnetic_card_id':magnetic_card.id , 'old_energy_source':magnetic_card.energy_source_id.name, 'energy_source_id':objet_confirm.energy_source_id_new.id, 'visibility': True}
            res = self.pool.get('df.energy.card.change.energy').create(cr, uid, res1, context=context)
    
        return {'type': 'ir.actions.act_window_close'}


df_card_change_energy()