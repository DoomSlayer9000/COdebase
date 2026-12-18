from osv import fields, osv

class df_hr_job_training_installer(osv.osv_memory):
    _name = 'df.hr.job.training.installer'
    _columns = {
        'name': fields.char('Name', size = 128),
    }
           
    def _update_configuration_menu(self, cr, uid, *args):
        parent_ids = self.pool.get('ir.ui.menu').search(cr,uid,[('name','=','Human Resources')])
        config_id = self.pool.get('ir.ui.menu').search(cr,uid,[('name','=','Configuration'),('parent_id','in',parent_ids)]) if parent_ids else []
        class_id = self.pool.get('ir.ui.menu').search(cr,uid,[('name','=','Classifiers'),('parent_id','in',config_id)]) if config_id else []
        group_id = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
        if parent_ids and config_id and class_id and group_id:
            for menu in parent_ids:
                cr.execute('INSERT into ir_ui_menu_group_rel (menu_id,gid) values (%s,%s)', (menu, group_id[0]))
            cr.execute('INSERT into ir_ui_menu_group_rel (menu_id,gid) values (%s,%s)', (config_id[0], group_id[0]))
            cr.execute('INSERT into ir_ui_menu_group_rel (menu_id,gid) values (%s,%s)', (class_id[0], group_id[0]))
            
    def _update_access_rights(self, cr, uid, *args):
        ids = self.pool.get('hr.employee').search(cr,uid,[('status','not in',['not_hired','in_hiring'])])
        for employee in self.pool.get('hr.employee').browse(cr,uid,ids):
            if employee.coach_id:
                user_id = self.pool.get('hr.employee').read(cr,uid,employee.coach_id.id,['user_id'])['user_id']
                if user_id:
                    group_ids = self.pool.get('res.users').read(cr,uid,user_id[0],['groups_id'])['groups_id']
                    group_tutor = self.pool.get('res.groups').search(cr,uid,[('name','=','HR Trainer')])
                    if group_tutor[0] not in group_ids:
                        context = {}
                        res_users_obj = self.pool.get('res.users')
                        user = res_users_obj.browse(cr, uid, uid)
                        context.update({'lang': user.context_lang})
                        self.pool.get('res.users').write(cr,uid,user_id[0],{'in_group_'+str(group_tutor[0]):True},context)
            
df_hr_job_training_installer()