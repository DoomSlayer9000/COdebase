
from osv import fields, osv
from tools.translate import _

class df_maintenance_subcontract_evaluate_supplier(osv.osv_memory):
    _name = "df.maintenance.subcontract.evaluate.supplier"
    _description = "Evaluate Supplier"
    
    def evalPartner(self, cr, uid, ids,vals, context=None):
        
        
            subcontract_indicator = self.pool.get('df.maintenance.subcontract.indicator')
            #work_indicator = self.pool.get('df_maintenance_subcontract_indicator')
            subcontract_indicator_id = subcontract_indicator.create(cr, uid, ids,vals,context)
            
            message = _("Created '%s' from Work Order '%s', go to the Sales/Procurement menu to manage it.") % ('Contract', res['name'])
            self.pool.get("df.maintenance.work.order").log(cr, uid, make.id, message)                
#               
        
            return {'type':'ir.actions.act_window_close'}                    
    
    _columns = {
        'partner_id': fields.many2one('res.partner','Partner'),
        'work_order_id': fields.many2one('df.maintenance.work.order','Work Order'),            
        'start_date_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Compliance Start Date', required=True),
        'communication_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Specialist/Client Communication', required=True),
        'logistic_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Securing the necessary logistics', required=True),
        'dexterity_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Dexterity in the execution of the tasks', required=True),       
        
    }
    
    _defaults = {
         'work_order_id': lambda self, cr, uid, context : context['work_order_id'] if context and 'work_order_id' in context else False,
         'partner_id': lambda self, cr, uid, context : context['partner_id'] if context and 'partner_id' in context else False,         
    }
            
     

df_maintenance_subcontract_evaluate_supplier()

# Vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
