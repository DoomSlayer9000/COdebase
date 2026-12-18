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

from osv import fields, osv
import time 
from datetime import datetime, date
from tools.translate import _

class df_maintenance_initialize_schedule(osv.osv_memory):
    _name = "df.maintenance.initialize.schedule"
    _description = "Object Template Association"
        
    _columns = { 
        'object_template_ids': 
            fields.one2many('df.maintenance.object.template', \
                              'initialize_schedule_id', 'Initialize Schedules'),
        'object_category_id': fields.many2one('df.resource.category',
                                          'Object category', required=True,
                                           ondelete='cascade'),
        'template_id': fields.many2one('df.maintenance.template', 'Template',
                            required=True),   
     }
    
    def onchange_template_id(self, cr, uid, ids, object_category_id, template_id, context=None):
        object_pool = self.pool.get('df.maintenance.object')
        template_pool = self.pool.get('df.maintenance.template')
        object_template_ids = []
        values = dict()
        readings_ids = []
        value = dict()
        object_ids = object_pool.search(cr, uid,
                                             [('category_tool_id','=',
                                             object_category_id),
                                             ('maintenance_template_id',
                                             '=', False)], context = context)  
        
        template = template_pool.browse(cr, 
                                     uid, template_id, context = context) 
              
        for object in object_pool.browse(cr, uid, object_ids, context = context):
            record_id = False           
            last_reading_date =  False 
            base_value = False
            last_reading_value =  False
            accumulated_value = False
            average_value = False
           
             
            if template.uom_id:                  
                reading_ids = self.pool.get('df.reading.record').search(cr, uid, \
                                    [('resource_id', '=', object.resource2_id.id), \
                                     ('uom_id', '=', template.uom_id.id)], 0,
                                                    None, None, context, False)
                if len(reading_ids) > 0:
                    reading = self.pool.get('df.reading.record').browse(cr, 
                                         uid, reading_ids[0], context = context) 
                    record_id = reading.id 
                    base_value = reading.base_value
                    last_reading_value = reading.reading_value
                    accumulated_value = reading.accumulated_value
                    average_value = reading.average_value 
                    last_reading_date = reading.reading_date
                    
            object_template_ids.append({
                                                    'object_id': object.id,
                                                    'template_id': template_id,
                                                    'record_id': record_id,         
                                                      'uom_id': template.uom_id.id,                              
                                                      'regimen': template.regimen, 
                                                      'last_reading_date': last_reading_date, 
                                                      'base_value': base_value,
                                                      'last_reading_value': last_reading_value,
                                                      'accumulated_value': accumulated_value,
                                                      'average_value': average_value
                                                    
                                                    
                                                    })
            
                    
                   
        value={
              'object_template_ids': object_template_ids
            
              }        
        return {'value': value}
   
    
    def initialize(self, cr, uid, ids, context=None):
        context = context or {}        
        object_template_pool = self.pool.get('df.maintenance.object.template')    
        cr.execute('''SELECT o.id 
                   FROM df_maintenance_object_template o
                   INNER JOIN df_maintenance_template t on (o.template_id = t.id)
                   LEFT JOIN df_reading_record r on (o.record_id = r.id)
                   WHERE initialize_schedule_id IN %s AND t.regimen != 'calendar'
                   AND (o.average_value<=0 or o.last_reading_date > %s or (o.record_id is not null and (r.reading_date>=o.last_reading_date or r.reading_value>=o.last_reading_value)))''',(tuple(ids),time.strftime('%Y-%m-%d')))
        record_id = cr.fetchone()
        record_id = record_id and record_id[0]
        if record_id:
            object_template = object_template_pool.browse(cr, uid, record_id, context = context)
            messages = []            
            if object_template.average_value <= 0:                
                messages.append(_('''- Average usage values must be bigger than zero.\n'''))                
            if object_template.last_reading_date > time.strftime('%Y-%m-%d'):    
                messages.append(_('''- The reading date must be equal to or less than today.\n''')) 
            if object_template.record_id and (object_template.last_reading_date !=object_template.record_id.reading_date or object_template.last_reading_value !=object_template.record_id.reading_value):                
                if object_template.record_id.reading_date >= object_template.last_reading_date:
                    reading_date = datetime.strptime(object_template.record_id.reading_date, '%Y-%m-%d').date() 
                    lang = context and context.get('lang', False) or False
                    lang_pool = self.pool.get('res.lang')
                    lang_id = lang_pool.search(cr, uid, [('code','=',lang)], \
                                                                context=context)
                    format = lang_pool.read(cr, uid, lang_id, ['date_format'], \
                                                      context=context)[0]['date_format']  
                    messages.append(_("- The reading date should be bigger than the last reading date '[%s]'.\n" % (date.strftime(reading_date, format)))) 
                if object_template.record_id.reading_value >= object_template.last_reading_value:
                    messages.append(_("- The reading value should be bigger than the last reading value '[%s]'.\n" % (object_template.record_id.reading_value))) 
            if len(messages)>0:
                raise osv.except_osv(_("Error while updating reading of resource '[%s] %s'." % (object_template.object_id.code,object_template.object_id.resource_id.name)),"\n".join(messages))   
            
        context['op'] = 'template'            
        object_ids = []
        for record in self.browse(cr, uid, ids, context = context):
            object_template_ids = []
            for object_template in record.object_template_ids:
                object_template_ids.append(object_template.id)             
                object_ids.append(object_template.object_id.id)       
                
            object_template_pool.initialize(cr, uid, object_template_ids, context)
            context['object_ids']=object_ids
        return {
                'name': _('Initialized Schedules'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.maintenance.preventive.schedule',            
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': context
            } 
            
    def asociate_object_template(self, cr, uid, ids, context=None):
        context = context or {} 
        object_template_pool = self.pool.get('df.maintenance.object.template')  
        qty = object_template_pool.search(cr, uid, [
                                    ('initialize_schedule_id', 'in', ids),
                                    ('template_id.regimen', '!=', 'calendar')],
                                     context=context, count=True)  
        if qty:
            mod_obj = self.pool.get('ir.model.data')        
            form_res = mod_obj.get_object_reference(cr, uid, 'df_maintenance_preventive', 
                                        'df_maintenance_preventive_initialize_meter_readings_form_view')
            form_id = form_res and form_res[1] or False          
    
            return {
                'name': _('Initialize Meter Readings'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.maintenance.initialize.schedule',
                'res_id': int(ids[0]),
                'view_id': False,
                'views': [(form_id, 'form')],                
                'target': 'new',
                'context': {'op': 'reading'},
                'type': 'ir.actions.act_window',
             }        
        else:
          return self.initialize(cr, uid, ids, context) 
     
    def back_initialize(self, cr, uid, ids, context=None):
        context = context or {} 
        context['op'] = 'template'
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        
        result = mod_obj.get_object_reference(cr, uid, 'df_maintenance_preventive', 'df_action_maintenance_initialize_schedule_form')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        result['context'] = context
        result['res_id'] = int(ids[0])

        return result          
           
df_maintenance_initialize_schedule()

class df_maintenance_preventive_object_template(osv.osv_memory):
    _name = "df.maintenance.object.template"
    _description = "Object Template Association"
        
    _columns = {  
        'initialize_schedule_id': 
            fields.many2one('df.maintenance.initialize.schedule', 
                                                    'Initialize Schedule'),               
        'object_id': 
            fields.many2one('df.maintenance.object', 'Maintenance Object',
                            required=True),                                     
        'template_id': 
            fields.many2one('df.maintenance.template', 'Template',
                            required=True),
        'regimen': 
            fields.related('template_id', 'regimen', string='Regimen', \
                         type="char"),                              
        'uom_id': 
            fields.related('template_id', 'uom_id', type='many2one', \
                         string='Meter', relation='product.uom'),             
        'last_reading_date': 
            fields.date('Last Reading Date'),        
        'base_value': 
            fields.integer('Base Value', readonly=True), 
        'last_reading_value': 
            fields.integer('Last Reading Value'), 
        'accumulated_value': 
            fields.integer('Accumulated Value', readonly=True), 
        'average_value': 
            fields.integer('Daily Average Usage'),
        'record_id': 
            fields.many2one('df.reading.record', 'Meter Record')         
    }
    
    
    def default_get(self, cr, uid, fields, context=None):
        context = context or {} 
        res = \
        super(df_maintenance_preventive_object_template, self).default_get(cr, 
                                                uid, fields, context=context)
        object_id = context and context.get('object_id', False)    
        res['object_id'] = object_id        
        return res    
    
    def search(self, cr, uid, args, offset=0, limit=None, order=None, context=None, count=False):
        if context.get('op', False) == 'reading':
            args.append(tuple(['template_id.regimen','!=','calendar']))
        return super(df_maintenance_preventive_object_template, self).search(cr, uid, args, offset, limit, order, context, count)
      
    
    def onchange_object_template(self, cr, uid, ids, template_id, object_id, \
                             context=None):
        template_pool = self.pool.get('df.maintenance.template') 
        template_quantity = template_pool.search(cr, uid, [('state','=','confirmed')],context = context, count = True)
        if not template_quantity:            
            raise osv.except_osv("Error", _('There is not Maintenance Template in Confirmed State.'))
        value={
              'record_id': False,         
              'uom_id': False,                              
              'regimen': False, 
              'last_reading_date': False, 
              'base_value': False,
              'last_reading_value': False,
              'accumulated_value': False,
              'average_value': False
              }
        if (template_id and object_id):
            object = self.pool.get('df.maintenance.object').browse(cr, 
                                         uid, object_id, context = context) 
            template = self.pool.get('df.maintenance.template').browse(cr, 
                                     uid, template_id, context = context)         
            if template.uom_id:                
                reading_ids = self.pool.get('df.reading.record').search(cr, uid, \
                                    [('resource_id', '=', object.resource2_id.id), \
                                     ('uom_id', '=', template.uom_id.id)], 0,
                                                    None, None, context, False)            
                if len(reading_ids) > 0:
                    reading = self.pool.get('df.reading.record').browse(cr, 
                                         uid, reading_ids[0], context = context)                     
                    value.update({
                              'record_id': reading.id,         
                              'uom_id': template.uom_id.id,                              
                              'regimen': template.regimen, 
                              'last_reading_date': reading.reading_date, 
                              'base_value': reading.base_value,
                              'last_reading_value': reading.reading_value,
                              'accumulated_value': reading.accumulated_value,
                              'average_value': reading.average_value})
                else:
                    value.update({
                              'uom_id': template.uom_id.id,                              
                              'regimen': template.regimen, 
                              'last_reading_date': time.strftime('%Y-%m-%d'), 
                              'last_reading_value': 0,
                              'base_value': 0,
                              'accumulated_value': 0})
            else:
                value['regimen']= template.regimen
        return {'value': value}        
        
    def initialize(self, cr, uid, ids, context=None):        
        context = context or {} 
        object_pool = self.pool.get('df.maintenance.object')           
        for object_template in self.browse(cr, uid, ids, context = context): 
            schedule_values = {'object_id': object_template.object_id.id or \
                               context.get('object_id', False), 
                              'template_id': object_template.template_id.id} 
            if object_template.regimen != 'calendar':
                accumulated_value = object_template.last_reading_value + \
                                    object_template.base_value                   
                schedule_values['uom_id']= object_template.uom_id.id
                schedule_values['accumulated_value']= accumulated_value                
                schedule_values['average_value']= \
                                            object_template.average_value 
                schedule_values['reading_date']= \
                                            object_template.last_reading_date
                schedule_values['reading_value']= \
                                            object_template.last_reading_value 
                schedule_values['base_value']= \
                                            object_template.base_value                
                schedule_values['record_id']= \
                                            object_template.record_id.id
            object_pool.initialize_schedule(cr, uid, schedule_values, context)
    
    def initialize_action(self, cr, uid, ids, context=None):
        self.initialize(cr, uid, ids, context) 
        return {'type': 'ir.actions.act_window_close'}    
    
    def onchange_last_reading_value(self, cr, uid, ids,  \
                               base_value, last_reading_value, context=None):        
        return {'value': { 
                  'accumulated_value': last_reading_value + base_value}}

df_maintenance_preventive_object_template()

class df_maintenance_preventive_schedule(osv.osv_memory):
    _name = "df.maintenance.preventive.schedule"
    _description = "Initialized Schedules"        
    
    def open_technical_records(self, cr, uid, ids, context=None):        
        context = context or {} 
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        
        result = mod_obj.get_object_reference(cr, uid, 'df_maintenance', 'df_action_maintenance_object_tree')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        result['domain'] = "[('id','in', ["+','.join(map(str,context.get('object_ids', False)))+"])]"

        return result        
         
df_maintenance_preventive_schedule()