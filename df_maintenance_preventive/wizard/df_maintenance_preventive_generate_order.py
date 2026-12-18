
from osv import fields, osv
from tools.translate import _

class df_maintenance_preventive_generate_order(osv.osv_memory):
    _name = "df.maintenance.preventive.generate.order"
    _description = "Work Order Generation Completed"

    def show_order(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        mod_obj = self.pool.get('ir.model.data')        
        form_res = mod_obj.get_object_reference(cr, uid, 'df_maintenance', 
                                    'df_maintenance_work_order_form_view')
        form_id = form_res and form_res[1] or False          

        return {
            'name': _('Work Order'),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.maintenance.work.order',
            'res_id': int(context['order_id'][0]),
            'view_id': False,
            'views': [(form_id, 'form')],
            'context': "{}",
            'type': 'ir.actions.act_window',
         }        

df_maintenance_preventive_generate_order()

# Vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
