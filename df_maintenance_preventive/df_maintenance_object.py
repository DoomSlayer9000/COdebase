# -*- coding: utf-8 -*-
##############################################################################
#
# Computerized maintenance management system (CMMS) module,
# Copyright (C) 
#    Nextma (http://www.nextma.com). All Right Reserved
#    2005 - 2011 Héonium (http://heonium.com). All Right Reserved
#
# CMMS module is free software: you can redistribute
# it and/or modify it under the terms of the Affero GNU General Public License
# as published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# CMMS module is distributed in the hope that it will
# be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the Affero GNU
# General Public License for more details.
#
# You should have received a copy of the Affero GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from osv import osv, fields
from datetime import datetime, date, timedelta 
from dateutil.relativedelta import relativedelta
from tools.translate import _
import sys
import netsvc

def calc_next_execution_schedule(last_execution_date, 
                                 frequency_schedule, uom_calendar):
    """
    Returns next execution schedule
    :param date last_execution_date: date value of last execution date
    :param integer frequency_schedule: integer value of frequency schedule
    :param string uom_calendar: string value of unit of measure of the calendar  
    """        
    if(uom_calendar == 'day'):
        next_execution = last_execution_date + \
        timedelta(days = frequency_schedule)
    elif(uom_calendar == 'week'):
        next_execution = last_execution_date + \
        timedelta(weeks = frequency_schedule)          
    elif(uom_calendar == 'month'):
        next_execution = last_execution_date + \
        relativedelta(months = frequency_schedule)
    else:
        next_execution = last_execution_date + \
        relativedelta(years = frequency_schedule)   
    return next_execution

def str_to_date(string_date, format = '%Y-%m-%d'):
    return datetime.strptime(string_date, format).date()    

class df_maintenance_preventive_object(osv.osv):
    """
    Define Maintenance Object that associated with Maintenance Template,
    Meter Reading and Maintenance Preventive Schedule.
    """
    _name = "df.maintenance.object"
    _inherit = 'df.maintenance.object'
    
    _columns = {
        'maintenance_template_id': 
            fields.many2one('df.maintenance.template', \
                                     'Maintenance Template'),
        'regimen': 
            fields.related('maintenance_template_id', 'regimen', \
                           string='Regimen', type="char"),
        'reading_id': 
            fields.many2one('df.reading.record', 'Meter Reading'),
        'uom_id': 
            fields.related('reading_id', 'uom_id', type='many2one', \
                         string='Meter', relation='product.uom', \
                                     readonly=True),
        'reading_date': 
            fields.related('reading_id', 'reading_date', \
                           string='Reading date', type="date"),
        'base_value': 
            fields.related('reading_id', 'base_value', string='Base value', \
                         type="integer"), 
        'reading_value': 
            fields.related('reading_id', 'reading_value', \
                           string='Reading value', type="integer"), 
        'accumulated_value': 
            fields.related('reading_id', 'accumulated_value', \
                           string='Accumulated value', type="integer"),
        'average_value': 
            fields.related('reading_id', 'average_value', \
                           string='Daily Average Usage', type="integer"),                              
        'schedule_ids': 
            fields.one2many('df.maintenance.schedule', \
                                           'object_id', 'Schedule')
    }
    
    def initialize_schedule(self, cr, uid, schedule_values, context=None):
        """Initialize schedule  """        
        if context is None:
            context = {}        
        template_pool = self.pool.get('df.maintenance.template') 
        template =  template_pool.browse(cr, uid,\
                            schedule_values['template_id'], context) 
        object =  self.browse(cr, uid,schedule_values['object_id'], \
                                         context)  
        object_values ={'maintenance_template_id': template.id}
        dict_readings = {}
        if template.regimen != 'calendar':
            reading_pool = self.pool.get('df.reading.record')
            reading_values = {'calc_usage': False,                              
                              'reading_date': schedule_values['reading_date'],
                              'reading_value': schedule_values['reading_value']                                      
                              }            
            if schedule_values['record_id']:
                reading_values['action'] = 'update'
                dict_readings[schedule_values['record_id']] = reading_values  
                object_values['reading_id'] = schedule_values['record_id']
                reading_data = reading_pool.browse(cr, uid, \
                                schedule_values['record_id'], context)
                if (schedule_values['reading_date'] != \
                    reading_data.reading_date or \
                    schedule_values['reading_value'] != \
                    reading_data.reading_value):
                    reading_pool.do_update(cr, uid, \
                              [schedule_values['record_id']], dict_readings, \
                                          context)
                if schedule_values['average_value'] != \
                reading_data.average_value:                        
                    reading_pool.write(cr, uid, schedule_values['record_id'], \
                        {'average_value':schedule_values['average_value']}, \
                                                  context)
            else:
                reading_values['resource_id']= object.resource2_id.id 
                reading_values['accumulated_value']= \
                                        schedule_values['accumulated_value']
                reading_values['uom_id']= schedule_values['uom_id']
                reading_values['average_value']= \
                                        schedule_values['average_value'] 
                reading_values['calc_usage']= False
                reading_values['base_value']= schedule_values['base_value']  
                object_values['reading_id'] = reading_pool.create(cr, uid, 
                                                    reading_values, context) 
        schedules = []
        reading_frequency = False
        frequency_schedule = False
        next_maintenance_value = False
        next_execution_reading = False
        next_execution_schedule = False
        for intervention in template.intervention_ids:                                         
            if (template.regimen == 'reading' or \
                template.regimen == 'both'):                               
                reading_frequency = intervention.number_interval * \
                template.reading_frequency  
                next_execution_reading = reading_frequency + \
                schedule_values['reading_value'] 
                if not next_maintenance_value or next_execution_reading < \
                    next_maintenance_value:
                    next_maintenance_value = next_execution_reading
                reading_pool.write(cr, uid, schedule_values['record_id'], \
                        {'next_maintenance_value':next_maintenance_value}, \
                                                  context)                                                           
            if (template.regimen == 'calendar' or \
                template.regimen == 'both'):                              
                frequency_schedule = intervention.number_interval * \
                template.frequency_schedule 
                last_execution_date = date.today() 
                next_execution_schedule = \
                            calc_next_execution_schedule(last_execution_date,
                                    frequency_schedule, template.uom_calendar)               
            schedules.append(
             (0, 0,{'object_id':object.id,
                    'intervention_id':intervention.intervention_id.id ,
                    'reading_frequency':reading_frequency,                    
                    'next_execution_reading':next_execution_reading,
                    'frequency_schedule':frequency_schedule,
                    'next_execution_schedule':next_execution_schedule}))
        
        object_values['schedule_ids'] = schedules        
        self.write(cr, uid, object.id, object_values, context)
   
    def action_remove(self, cr, uid, ids, context=None):
        if context is None:
            context = {} 
        schedule_pool = self.pool.get('df.maintenance.schedule')    
        schedule_ids = schedule_pool.search(cr, uid, [('object_id', 'in', \
                                                 ids)], context=context)        
        schedule_pool.unlink(cr, uid, schedule_ids, context)
          
        objects = self.read(cr,uid, ids, ['reading_id'], context=context)  
        reading_ids = [object['reading_id'][0] for object in objects \
                      if object['reading_id']]  
        reading_pool = self.pool.get('df.reading.record')
        reading_pool.write(cr, uid, reading_ids, \
                           {'next_maintenance_value':None}, context) 
        self.write(cr, uid, ids, {'reading_id':False, \
                                  'maintenance_template_id':False}, context)
df_maintenance_preventive_object()

class df_maintenance_preventive_schedule(osv.osv):
    """
    Defines the Maintenance Schedule for the Maintenance Objects
    """    
    _name = "df.maintenance.schedule"
    _description = "Maintenance Preventive Schedule"    
    _rec_name = 'id'
    
    def _get_meter_reading(self, cr, uid, ids, context=None):
        """
        Returns the meter reading of the reading of the object
        """
        if context is None:
            context = {} 
        schedule_pool = self.pool.get('df.maintenance.schedule') 
        res = schedule_pool.search(cr, uid, 
                                   [('object_id.reading_id.id', 'in', ids)],
                                   context=context) 
        return res     
    
    def _calc_next_reading_date(self, cr, uid, ids, field_name, arg, 
                                context=None):
        """
        Returns the next reading date.         
        """        
        if context is None:
            context = {}
        result = {} 
        for schedule in self.browse(cr,uid, ids, context=context):
            if schedule.regimen != 'calendar':
                average_value = 0
                next_schedule_day = 0
                reading_date_before = False
                            
                next_execution_reading = schedule.next_execution_reading
                object_id = schedule.object_id
                record_id = object_id.reading_id.id
                
                if next_execution_reading >= object_id.accumulated_value:
                    average_value = object_id.average_value
                    next_schedule_day = (next_execution_reading - \
                                  object_id.accumulated_value) / average_value 
                    reading_date_before = str_to_date(object_id.reading_date)
                else:                                
                    history_pool = self.pool.get('df.reading.history')
                    history_before_ids = history_pool.search(cr, uid,  
                             [('accumulated_value', '<=', next_execution_reading), 
                              ('reading_id.id', '=', record_id)],
                              limit = 1, order = 'reading_date desc', 
                              context=context)
                    history_after_ids = history_pool.search(cr, uid,  
                             [('accumulated_value', '>=', next_execution_reading), 
                              ('reading_id.id', '=', record_id)],
                               limit = 1, order = 'reading_date desc', 
                               context=context)
                    history_before = history_pool.browse(cr,uid, 
                                       history_before_ids[0], context=context)
                    history_after = history_pool.browse(cr,uid, 
                                       history_after_ids[0], context=context)                 
                    reading_date_before = \
                                    str_to_date(history_before.reading_date)
                    reading_value_before = history_before.accumulated_value 
                    
                    reading_date_after = \
                                    str_to_date(history_after.reading_date)
                    reading_value_after = history_after.accumulated_value                
                    
                    dif_date = reading_date_after - reading_date_before   
                    average_value = \
                                (reading_value_after - reading_value_before) \
                                     / dif_date.days
                    next_schedule_day = (next_execution_reading \
                                       - reading_value_before) / average_value  
                result[schedule.id] = \
                         calc_next_execution_schedule(reading_date_before, 
                                                     next_schedule_day, 'day')       
        return result

    def _calc_frequency(self, cr, uid, ids, field_name, arg, context= None):
        """
        Returns the frequency of execution the maintenance. In the case that 
        the regime is by calendar, programming intervals would be by the 
        frequency of calendar and the unit of measure schedule. When the 
        maintenance template is by reading the frequency of reading and the unit
        of measurement of the meter must be set. Finally if the regime is for 
        both, the intervals should be established both by reading and calendar.                               
        """
        if context is None:
            context = {}   
        uom_calendar = {'day':_('Day(s)'), 
                        'week':_('Week(s)'), 
                        'month':_('Month(s)'), 
                        'year':_('Year(s)')
                       }  
        result = {}  
        lang = context and context.get('lang', False) or False
        lang_pool = self.pool.get('res.lang')
        lang_id = lang_pool.search(cr, uid, [('code','=',lang)], \
                                                    context=context)
        format = lang_pool.read(cr, uid, lang_id, ['date_format'], \
                                          context=context)[0]['date_format'] 
        for schedule in self.browse(cr,uid, ids, context=context):             
            frecuencies = []
            last_executions = [] 
            next_executions = [] 
            if (schedule.last_execution_date):
                    last_execution_date = \
                                    str_to_date(schedule.last_execution_date) 
                    last_executions.append('%s' \
                                          %(date.strftime(last_execution_date, 
                                                                format)))                        
            if (schedule.regimen == 'calendar' or schedule.regimen == 'both'):
                frecuencies.append('%s %s' %(schedule.frequency_schedule, 
                    uom_calendar[schedule.object_id.maintenance_template_id.uom_calendar]))                
                next_execution_schedule = \
                                str_to_date(schedule.next_execution_schedule) 
                next_executions.append('%s' \
                                      %(date.strftime(next_execution_schedule, 
                                                                format)))                                              
            if (schedule.regimen == 'reading' or schedule.regimen == 'both'):
                uom_name = \
                        schedule.object_id.maintenance_template_id.uom_id.name
                frecuencies.append('%s %s' %(schedule.reading_frequency, 
                                             uom_name))
                if (schedule.last_execution_reading):
                    last_executions.append('%s %s' \
                                           %(schedule.last_execution_reading, 
                                                 uom_name))
                next_reading_date = str_to_date(schedule.next_reading_date) 
                next_executions.append('%s %s (%s)' \
                                       %(schedule.next_execution_reading, 
                                       uom_name, 
                                       date.strftime(next_reading_date, 
                                       format)))  
            result[schedule.id]= \
                            {'frequency': _(' or ').join(frecuencies),
                             'last_execution':_(' and ').join(last_executions),
                             'next_execution': _(' or ').join(next_executions)}           
        return result 
    
    def _calc_execute_date(self, cr, uid, schedule_ids, execute_date, \
                           context=None): 
        """
        Returns the execution date.
        :param integer array schedule_ids: integer array value of schedule's ids
        :param date execute_date: date value of execute_date
        """       
        if context is None:
            context = {}
        result = {} 
        for schedule in self.browse(cr,uid, schedule_ids, context):
            if schedule.object_id.reading_date > execute_date:
                raise osv.except_osv(_('Error occurred while validating the field(s)'), 
                         _('The execute date must be equal or latter than the object reading date'))                     
            result[schedule.id]={'last_execution_date': execute_date}
            if(schedule.regimen == 'reading' or schedule.regimen == 'both'):            
                accumulated_value = schedule.object_id.accumulated_value
                result[schedule.id]['last_execution_reading']= \
                                                            accumulated_value
                result[schedule.id]['next_execution_reading']= \
                             accumulated_value + schedule.reading_frequency                
            if(schedule.regimen == 'calendar' or schedule.regimen == 'both'):
                result[schedule.id]['next_execution_schedule']= \
                    calc_next_execution_schedule(str_to_date(execute_date),
                    schedule.frequency_schedule, 
                    schedule.object_id.maintenance_template_id.uom_calendar)                    
        
        return result
     
    def reschedule(self, cr, uid, object_id, intervention_id, execute_date, 
                                            context=None):
        """
        Update the schedule
        :param integer object_id: integer value of the maintenance object
        :param integer intervention_id: integer value of the maintenance intervention
        :param date execute_date: date value of the execute date 
        """
        if context is None:
            context = {}
        result = {} 
        intervention_pool = self.pool.get('df.maintenance.intervention') 
        intervention_ids = intervention_pool._get_includes_by_id(cr, uid, \
                                    intervention_id, True, True, context)
        schedule_ids = self.search(cr, uid, 
                                [('object_id', '=', object_id), \
                                 ('intervention_id', 'in', intervention_ids)],
                                 context=context)
        result = self._calc_execute_date(cr, uid, schedule_ids, execute_date, 
                                         context)
        for schedule_id in schedule_ids:
            self.write(cr, uid, [schedule_id], result[schedule_id], context) 
            
    _columns = {
        'object_id': 
            fields.many2one('df.maintenance.object', \
                            'Maintenance Object', required=True), 
        'order_id': 
            fields.many2one('df.maintenance.work.order', \
                            'Work Order', readonly=True),   
        'regimen': 
            fields.related('object_id','maintenance_template_id', 'regimen', \
                           string='Regimen', type="char"),
        'code': 
            fields.related('object_id','code', string='Code', type="char"),
        'intervention_id': 
            fields.many2one('df.maintenance.intervention', \
                            'Intervention', required=True, readonly=True),        
        'frequency_schedule': 
            fields.integer('Frequency schedule'),            
        'reading_frequency': 
            fields.integer('Reading Frequency'), 
        'last_execution_reading': 
            fields.integer('Last execution reading'),
        'last_execution_date': 
            fields.date('Last execution date'),
        'next_execution_schedule': 
            fields.date('Next execution'),
        'next_execution_reading': 
            fields.integer('Next execution reading'),                
        'frequency': 
            fields.function(_calc_frequency, method=True, \
                             type="char", string='Frequency', 
                                multi='calc_frequency'), 
        'last_execution': 
            fields.function(_calc_frequency, \
                            method=True, type="char", \
                                  string='Last execution',\
                                       multi='calc_frequency'),
        'next_execution': 
            fields.function(_calc_frequency, \
                            method=True, type="char", \
                                  string='Next execution',\
                                      multi='calc_frequency') ,
        'next_reading_date': 
            fields.function(_calc_next_reading_date, method=True, \
                             type="date", string='Next Reading Date', \
                             store = {
                                   'df.maintenance.schedule': (lambda self, \
                                            cr, uid, ids, c={}: ids, \
                                            ['next_execution_reading'], 10),
                                   'df.reading.record': (_get_meter_reading, \
                                      ['average_value', 'reading_date'], \
                                                 10)}),
        'category_tool_id': fields.related('object_id', 'category_tool_id',
                  relation="df.resource.category", string='Resource Category',
                           type="many2one", readonly=True, store=True)        
    }
    
    def write(self, cr, uid, ids, vals, context=None):        
        if context is None:
            context = {}
        super(df_maintenance_preventive_schedule, self).write(cr, 
                                        uid, ids, vals, context=context)
        if ('next_execution_reading' in vals):
            for schedule in self.browse(cr,uid, ids, context):                                
                next_maintenance_value = reduce(lambda x, item: x \
                                        if not item.next_execution_reading \
                                           or x < item.next_execution_reading \
                                        else item.next_execution_reading, \
                                schedule.object_id.schedule_ids, sys.maxint)
                
                reading_pool = self.pool.get('df.reading.record')
                reading_pool.write(cr, uid, schedule.object_id.reading_id.id, \
                        {'next_maintenance_value':next_maintenance_value}, \
                                                  context) 
        return True  
    
    def action_update(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        mod_obj = self.pool.get('ir.model.data')
        for order in self.browse(cr, uid, ids, context=context):
            form_res = mod_obj.get_object_reference(cr, uid, 
                                        'df_maintenance_preventive', 
                                        'df_maintenance_schedule_form_view')
            form_id = form_res and form_res[1] or False            

        return {
            'name': _('Forward/Backward Schedule'),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.maintenance.schedule',
            'res_id': ids[0],
            'view_id': False,
            'views': [(form_id, 'form')],
            'target': 'new',
            'type': 'ir.actions.act_window',
         }  
        
    def action_close(self, cr, uid, ids, context=None):        
        return {            
            'type': 'ir.actions.act_window_close'
         } 
    
    def _validate_associated_order(self, cr, uid, schedule, context):
        intervention_pool = self.pool.get('df.maintenance.intervention')
        schedule_pool = self.pool.get('df.maintenance.schedule')
        intervention_ids = intervention_pool._get_includes_by_id(cr, uid, \
                                    schedule.intervention_id.id, True, False, \
                                    context=None)
        if (len(intervention_ids) and
            schedule_pool.search(cr, uid, 
                                [('object_id', '=', schedule.object_id.id), 
                                 ('intervention_id', 'in', intervention_ids),
                                 ('order_id', '!=', False)], context=context,
                                 count=True)):
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                _('''There is an open work order that includes the activities of the selected intervention.'''))   
        return True     
    
    def action_generate_order(self, cr, uid, ids, context=None):
        """Generates order for given ids of requests."""
        
        order_pool = self.pool.get('df.maintenance.work.order')
        intervention_pool = self.pool.get('df.maintenance.intervention')
        wf_service = netsvc.LocalService('workflow')
        list_order = []
        for schedule in self.browse(cr, uid, ids, context=context):  
            schedule_intervention_id = schedule.intervention_id.id          
            self._validate_associated_order(cr, uid, schedule, context=context)
            object = schedule.object_id            
            activities = []             
            products = {} 
            products_work = []           
            sequence = 0
            intervention_ids = intervention_pool._get_includes_by_id(cr, uid, \
                                    schedule_intervention_id, True, True, \
                                    context=None)
            for intervention_id in intervention_ids:
                intervention = intervention_pool.browse(cr, uid, \
                                            intervention_id, context=context)
                for activity in intervention.activity_ids:
                    sequence+= 1
                    activities.append(
                     (0, 0,{'sequence':sequence, 
                            'name':activity.name})) 
                for product in intervention.product_ids:
                    if not product.product_id.id in products:
                        products[product.product_id.id] = {                    
                            'product_id':product.product_id.id, 
                            'product_uom':product.uom_id.id, 
                            'product_req':product.quantity, 
                            'price_unit': product.product_id.standard_price}
                    else:
                        products[product.product_id.id]['product_req'] += product.quantity        
            for product in products.values():
                products_work.append(
                  (0, 0,{'product_id':product['product_id'], 
                         'product_uom':product['product_uom'], 
                         'product_req':product['product_req'], 
                         'price_unit': product['price_unit']}))  
            order_data = {
                'work_type': 'preventive',
                'object_id': object.id,
                'local_id': object.local_id.id,                                
                'company_id': object.company_id.id,
                'intervention_id':schedule_intervention_id, 
                'activity_ids':activities,
                'product_ids':products_work                            
            }
            
            order_id = order_pool.create(cr, uid, order_data, context=context)
            wf_service.trg_validate(uid, 'df.maintenance.work.order', order_id,
                                         'button_open', cr)
            list_order.append(order_id)
            self.write(cr, uid, schedule.id, {'order_id':order_id}, context)             
        context.update({'order_id':list_order})
        
        return {
            'name': _('Work Order Generate Completed'),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.maintenance.preventive.generate.order',            
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': context
        }         
df_maintenance_preventive_schedule()

