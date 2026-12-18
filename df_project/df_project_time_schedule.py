from osv import fields,osv
#from tools.translate import _
import string

class df_project_time_schedule(osv.osv):
    
    _inherit = "project.task"
    
    def _check_dates(self, cr, uid, ids, context=None):
        if context == None:
            context = {}
        module = self.pool.get("ir.module.module").search(cr, uid, [("name", "=", "project_time_schedule"),
                                                            ("state", "=", "installed")])
        
        if len(module)>0:          
            obj_task = self.browse(cr, uid, ids[0], context=context)
            start = obj_task.date_earliest_start or False
            end = obj_task.date_latest_finish or False
            if start and end :
                if start > end:
                    return False
            return True
        return True
    
    _constraints = [
        (_check_dates, 'Error ! Task date_latest_finish must be greater then task date_earliest_start', ['date_earliest_start','date_latest_finish'])
    ]
    
    
df_project_time_schedule()

## vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
