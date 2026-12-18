# -*- coding: utf-8 -*-
from osv import fields, osv
import time
import datetime
from tools.translate import _
import pooler

class df_hr_init_config(osv.osv_memory):
    _inherit = 'df.hr.init.config'
    
    _columns = {
        'max_days_accum_holi': fields.integer('Maximum of days to accumulate for holidays'),
    }
    
    def _get_default_max_days_accum_holi(self, cr, uid, context=None):
       user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
       return  user.company_id.max_days_accum_holi if user.company_id and user.company_id.max_days_accum_holi else 24  
       
    _defaults = {
        'max_days_accum_holi':_get_default_max_days_accum_holi, 
    }
      
    def onchange_company(self, cr, uid, ids, company_id, context=None):
        result = super(df_hr_init_config,self).onchange_company(cr,uid,ids,company_id,context=context)
        if company_id and result and 'value' in result and result['value']:
            company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            result['value']['max_days_accum_holi'] = company.max_days_accum_holi
        return result     
    
    def update_company(self, cr, uid, ids, context=None):
        result = super(df_hr_init_config,self).update_company(cr,uid,ids,context=context)
        obj= self.browse(cr,uid,ids[0])
        vals = {}
        #New fields inherits         
        vals['max_days_accum_holi'] = obj.max_days_accum_holi 
        self.pool.get('res.company').write(cr,uid,[obj.company_id.id],vals, context=context)
    
    def _update_holidays_menus(self, cr, uid, *args):
        
        user = self.pool.get('res.users').browse(cr,uid,uid)
        models_data = self.pool.get('ir.model.data')
        menu_hider_item =  models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'menu_holiday_configuration_hide')
        menu_item1 = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holiday_initial_charge_item_menu')[1]
        menu_item2 = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holiday_sl_consultation_item_menu')[1]
        menu_item3 = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holiday_vacation_planning_item_menu')[1]
        menu_item4 = models_data.get_object_reference(cr, uid, 'df_hr_holidays', 'df_hr_holiday_vacation_request_item_menu')[1]
        if user.company_id and not user.company_id.holidays_initial_charge_done:
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(3,menu_item1)]})
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(6,0,[menu_item2,menu_item3,menu_item4])]})
        else:    
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(6,0,[menu_item1])]})
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(3,menu_item2)]})
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(3,menu_item3)]})
            self.pool.get('ir.ui.menu.hider').write(cr,uid,menu_hider_item[1],{'hidden_items':[(3,menu_item4)]})
    
df_hr_init_config()

class df_hr_init_config1(osv.osv_memory):
    _inherit = 'df.hr.init.config1'
          
    def execute(self, cr, uid, ids, context=None):
        action = super(df_hr_init_config1,self).execute(cr, uid, ids, context)
        if self.pool.get('hr.contract').search(cr,uid,[('contract_code','!=','1'),('state','=','approved')]):
            context = {}
            context['action'] = action
            return self.pool.get('ir.actions.act_window').for_xml_id(cr, uid, "df_hr_holidays", "action_df_wizard_init_config_holidays",context = context)
        return action
    
df_hr_init_config1()

class df_hr_init_config_holidays(osv.osv_memory):
    _name = 'df.hr.init.config.holidays'
    _inherit = 'res.config'
    
    _columns = {
                'relation_ids':fields.one2many('df.hr.contract','relation_id',string="Contracts"),
               }
   
    def save_relations(self, cr, uid, ids, context=None):
        rel = self.pool.get('df.hr.contract')
        for rel_id in rel.search(cr, uid,[]):
            obj = rel.browse(cr,uid,rel_id)
            self.pool.get('hr.contract').write(cr,uid,[obj.contract_id.id],{'accumulate_holidays':obj.accumulate_holidays}, context=context)
                  
    def execute(self, cr, uid, ids, context=None):
        self.save_relations(cr, uid, ids, context)
        self.pool.get('df.hr.holidays.subsidiary.ledger').register_initial_charge(cr,uid,)
        if context and 'action' in context:
            return context['action']
        return {
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'board.board',
                'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'board_hr_form')[1],
                'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'menu_hr_root')[1]
               }
        
    def _default_relations(self, cr, uid, context=None):
        self.pool.get('df.hr.contract').unlink(cr,uid,self.pool.get('df.hr.contract').search(cr,uid,[]), context=context)
        cont_ids = self.pool.get('hr.contract').search(cr,uid,[('contract_code','!=','1'),('state','=','approved')])
        ids = []
        for read in self.pool.get('hr.contract').read(cr,uid,cont_ids,['accumulate_holidays']):
            ids.append(self.pool.get('df.hr.contract').create(cr,uid,{'contract_id' : read['id'],
                                                                      'accumulate_holidays' : read['accumulate_holidays'],
                                                                      'relation_id':None,                                                                             
                                                                     }, context=context))
        return ids 
    
    _defaults = {
                 'relation_ids': _default_relations,  
                }
    
df_hr_init_config_holidays()

class df_hr_contract(osv.osv_memory):
    _name = 'df.hr.contract'
    _rec_name = 'contract_id'
    _columns = {
          'contract_id':fields.many2one('hr.contract',"Contract",),
          'employee_id':fields.related('contract_id','employee_id',type="many2one",relation='hr.employee', string = "Employee", readonly=True),
          'accumulate_holidays':fields.boolean('Accumulate Holidays'),
          'relation_id':fields.many2one('df.hr.init.config.holidays',"Installer"),
    }
    
    _defaults = {
       'relation_id' : lambda self, cr, uid, context : context['relation_id'] if context and 'relation_id' in context else None,
    }
    
df_hr_contract()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
