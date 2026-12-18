# -*- coding: utf-8 -*-
from osv import fields, osv
import time
import datetime
from tools.translate import _
import pooler

class df_hr_init_config(osv.osv_memory):
    _inherit = 'df.hr.init.config'
    _columns = {
        'pay_extra_hours':fields.boolean('Pay Extra Hours'),
        'pay_nocturnity':fields.boolean('Pay Nocturnity'),
        'extra_hour_before':fields.integer('Minutes Before'),
        'extra_hour_after':fields.integer('Minutes After'),
        'extra_hour_max':fields.float('Max. Hours'),
        'use_watches_control_attendance':fields.boolean('Use watches to control attendance'),
        'watch_files_path':fields.char('Directory path of the output watch files', size=256, help='This is the path where the files read from the watches are located.The files must be of .DAT extension.'),
        'watch_ids':fields.many2many('df.hr.watch','df_hr_watch_installer_rel','rel_id','watch_id', string="Watches"),
    }
    
    _defaults = {
                 'extra_hour_before':30,
                 'extra_hour_after':30,
                 'extra_hour_max':120,
                 }
        
    def onchange_company(self, cr, uid, ids, company_id, context=None):
        result = super(df_hr_init_config,self).onchange_company(cr,uid,ids,company_id,context=context)
        if company_id and result and 'value' in result and result['value']:
            company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            result['value']['pay_extra_hours'] = company.pay_extra_hours 
            result['value']['pay_nocturnity'] = company.pay_nocturnity 
            result['value']['extra_hour_before'] = company.extra_hour_before 
            result['value']['extra_hour_after'] = company.extra_hour_after 
            result['value']['extra_hour_max'] = company.extra_hour_max 
            result['value']['use_watches_control_attendance'] = company.use_watches_control_attendance 
            result['value']['watch_files_path'] = company.watch_files_path 
            result['value']['watch_ids'] = [(6,0,[ w.id for w in company.watch_ids])] 
        return result
    
    def update_company(self, cr, uid, ids, context=None):
        result = super(df_hr_init_config,self).update_company(cr,uid,ids,context=context)
        obj = self.browse(cr,uid,ids[0])
        vals = {}
        vals['pay_extra_hours'] = obj.pay_extra_hours
        vals['pay_nocturnity'] = obj.pay_nocturnity
        vals['extra_hour_before'] = obj.extra_hour_before
        vals['extra_hour_after'] = obj.extra_hour_after
        vals['extra_hour_max'] = obj.extra_hour_max
        vals['use_watches_control_attendance'] = obj.use_watches_control_attendance
        vals['watch_files_path'] = obj.watch_files_path
        vals['watch_ids'] = [(6,0,[w.id for w in obj.watch_ids])]
        self.pool.get('res.company').write(cr,uid,[obj.company_id.id],vals, context=context)        
        
    def execute(self, cr, uid, ids, context=None):
        self.update_company(cr,uid,ids,context = context)        
        return self.pool.get('ir.actions.act_window').for_xml_id(cr, uid, "df_hr", "action_df_wizard_init_config1",context = context)
    
    def _update_timesheet_menus(self, cr, uid, *args):
        user = self.pool.get('res.users').browse(cr,uid,uid)
        models_data = self.pool.get('ir.model.data')
        error = False
        try:
            menu_item1 = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_import_file_item_menu')[1]
        except Exception, e:
            error = True
        menu_item2 = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_extra_hour_item_menu')[1]
        menu_item3 = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_timesheet_nocturnal_report_item_menu')[1]
        menu_item4 = models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'df_hr_classifier_nocturnal_rank_item_menu')[1]
        
        menus_to_show = []
        menus_to_hide = []
        if not error and user.company_id and user.company_id.use_watches_control_attendance:
            menus_to_show.append(menu_item1)
        elif not error:
            menus_to_hide.append(menu_item1)
        
        if user.company_id and user.company_id.pay_extra_hours:
            menus_to_show.append(menu_item2)
        else:
            menus_to_hide.append(menu_item2)
        
        if user.company_id and user.company_id.pay_nocturnity:
            menus_to_show.append(menu_item3)
            menus_to_show.append(menu_item4)
        else:
            menus_to_hide.append(menu_item3)
            menus_to_hide.append(menu_item4)
            
        menu_hider_item =  models_data.get_object_reference(cr, uid, 'df_hr_timesheet', 'menu_import_file_hide')
        context = {}
        if menus_to_hide:
            obj_hider = self.pool.get('ir.ui.menu.hider').browse(cr,uid,menu_hider_item[1],context = context)
            hidden_menus = [menu.id for menu in obj_hider.hidden_items if menu.id not in menus_to_hide]
            menus_to_hide += hidden_menus       
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(6,0,menus_to_hide)]}, context=context)
        if menus_to_show:
            for menu in menus_to_show:
                self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(3,menu)]}, context=context)
        
df_hr_init_config()


class df_hr_init_config1(osv.osv_memory):
    _inherit = 'df.hr.init.config1'
                   
    def execute(self, cr, uid, ids, context=None):
        self.update_company(cr,uid,ids,context = context)
        count = self.pool.get('hr.department').search(cr,uid,[],count=True)
        if count:
            return self.pool.get('ir.actions.act_window').for_xml_id(cr, uid, "df_hr_timesheet", "action_df_wizard_init_config2")
        else:
            action = {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'board.board',
            'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'board_hr_form')[1],
            'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'menu_hr_root')[1]
            }
            return action
                  
df_hr_init_config1()              

class df_hr_init_config2(osv.osv_memory):
    _name = 'df.hr.init.config2'
    _inherit = 'res.config'
    
    _columns = {
                'relation_ids':fields.one2many('df.hr.department.cost.center.rel','relation_id',string="Department/Cost Center"),
               }
    
    def _default_relations(self, cr, uid, context=None):
        ids = self.pool.get('df.hr.department.cost.center.rel').search(cr,uid,[])
        self.pool.get('df.hr.department.cost.center.rel').unlink(cr,uid,ids, context=context)
        dep_ids = self.pool.get('hr.department').search(cr,uid,[])
        dep_ids = self.pool.get('hr.department').read(cr,uid,dep_ids,['id','account_id'])
        for dep in dep_ids:
            self.pool.get('df.hr.department.cost.center.rel').create(cr,uid,{'department_id' : dep['id'],
                                                                             'cost_center_id': dep['account_id'][0] if dep['account_id'] else None,
                                                                             'relation_id':None,                                                                             
                                                                             }, context=context) 
        ids = self.pool.get('df.hr.department.cost.center.rel').search(cr, uid,[])
        return ids 

    def save_relations(self, cr, uid, ids, context=None):
        rel = self.pool.get('df.hr.department.cost.center.rel')
        for rel_id in rel.search(cr, uid,[]):
            obj = rel.browse(cr,uid,rel_id) 
            if not obj.department_id:
                raise osv.except_osv(_('Error'), _('There are records without department set'))
            if not obj.cost_center_id:
                raise osv.except_osv(_('Error'), _('There are records without cost center set'))
            self.pool.get('hr.department').write(cr,uid,[obj.department_id.id],{'account_id':obj.cost_center_id.id}, context=context)
    
    def update_marks(self, cr, uid, ids, context=None):
        self.pool.get('df.hr.watch.component').process_attendances(cr,uid) 
        emp_ids = self.pool.get('hr.employee').search(cr,uid,[],context=context)
        for id in emp_ids:
           reference_contract_deleted = self.pool.get('hr.employee').read(cr,uid,id,['reference_contract_deleted'])['reference_contract_deleted']
           self.pool.get('hr.employee').write(cr,uid,[id],{'reference_contract_deleted': not reference_contract_deleted}, context=context) 
                
    def execute(self, cr, uid, ids, context=None):
        self.save_relations(cr, uid, ids, context)
        self.update_marks(cr,uid,ids,context) 
        action = {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'board.board',
            'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'board_hr_form')[1],
            'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'menu_hr_root')[1]
        }
        return action 
        
    _defaults = {
                 'relation_ids': _default_relations,  
                 }
    
df_hr_init_config2()

class df_hr_department_cost_center_rel(osv.osv_memory):
    _name = 'df.hr.department.cost.center.rel'
    _rec_name = 'department_id'
    _columns = {
          'department_id':fields.many2one('hr.department',"Department",),
          'cost_center_id':fields.many2one('account.analytic.account',"Cost Center"),
          'relation_id':fields.many2one('df.hr.init.config2',"Installer"),
    }
    
df_hr_department_cost_center_rel()


class wizard_multi_charts_accounts(osv.osv_memory):
    _inherit='wizard.multi.charts.accounts'
    '''
       Redefining this method in order not to break with the 
       flow of the wizards of human resources     
    '''    
    def execute(self, cr, uid, ids, context=None):
        result = super(wizard_multi_charts_accounts,self).execute(cr, uid, ids, context=context)
        return
         
wizard_multi_charts_accounts()        


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
