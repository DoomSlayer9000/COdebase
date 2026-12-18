from osv import osv

class df_project_import_task(osv.osv):
    _inherit = "project.task"
    
    def import_task(self, cr, uid, ids, context): 
        default = {
                    'name': self.browse(cr, uid, ids, context)[0].name,
                    'project_id': context.get('active_id')
                  }
        return self.copy(cr, uid, ids[0], default, context)
        
df_project_import_task()
