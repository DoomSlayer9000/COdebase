from lxml import etree

import tools
from tools.translate import _
from osv import fields, osv
import time


class df_reading_record_add(osv.osv_memory):
    _name = "df.reading.record.add"
    _description = "Meter Reading Record"
    
    _columns = {
        'resource_id': fields.many2one('df.resource', 'Resource', 
                                    required=True, readonly=True),
        'reading_date': fields.date('Reading date', required=True), 
        'reset_date': fields.date('Reset date', required=True),
        'last_reading_date': fields.date('Last Reading date', required=True, 
                                         readonly=True), 
        'uom_id': fields.many2one('product.uom', 'Meter', required=True, 
                                  readonly=True),     
        'average_value': fields.integer('Daily Average Usage', required=True),        
        'base_value': fields.integer('Base Value', digits=(16, 4), 
                                     required=True, readonly=True),
        'reading_value': fields.integer('Reading Value', required=True),
        'reset_value': fields.integer('Value at Reset', required=True),
        'after_reset_value': fields.integer('Value after Reset', 
                                            required=True),
        'last_reading_value': fields.integer('Last Reading Value', 
                                             required=True, readonly=True),
        'accumulated_value': fields.integer('Accumulated Value', 
                                            required=True, readonly=True),
        'action':fields.selection([('update','Update'),('reset','Reset'),
                                   ('create','Create'),], 'Action', 
                                   select=True, readonly=True),
        'calc_usage':fields.boolean('Calculate Usage', 
                       help='Calculate Daily Average Usage with provided data',
                       required=False)
    }
    
    _defaults = {
        'reading_date' : lambda *a : time.strftime('%Y-%m-%d'),
        'reset_date' : lambda *a : time.strftime('%Y-%m-%d') 
     }
    
    def default_get(self, cr, uid, fields, context=None):
        """
        This function gets default values
        """
        res = super(df_reading_record_add, self).default_get(cr, uid, fields, 
                                                             context=context)
        if context is None:
            context = {}
        record_id = context and context.get('active_id', False) or False
        if not record_id:
            return res
        operation = context.get('op', False)
        reading_pool = self.pool.get('df.reading.record')
        reading = reading_pool.browse(cr, uid, record_id, context=context)
        res['resource_id'] = int(reading.resource_id.id) \
                                          if reading.resource_id else False
        res['uom_id'] = int(reading.uom_id.id) if reading.uom_id else False
        res['average_value'] = reading.average_value
        res['base_value'] = reading.base_value
        res['base_value'] = reading.base_value
        res['last_reading_date'] = reading.reading_date
        res['last_reading_value'] = reading.reading_value
        res['accumulated_value'] = reading.accumulated_value
        res['action'] = operation
        res['calc_usage'] = reading.calc_usage
        return res
    
    def update_reset(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        reading_id = context.get('active_id', False)
        reading_pool = self.pool.get('df.reading.record')
        reading_data = self.read(cr, uid, ids, context=context)[0]
        reading_values = {}
        reading_records_values = {}
        if reading_data['action'] == 'update':  
            reading_values['reading_date']= reading_data['reading_date']
            reading_values['reading_value']= reading_data['reading_value']
        if reading_data['action'] == 'reset': 
            reading_values['reading_date']= reading_data['reset_date'] 
            reading_values['reading_value']= reading_data['after_reset_value']
            reading_values['reset_value']= reading_data['reset_value']
            reading_values['base_value']= reading_data['base_value']
        reading_values['action']= reading_data['action']
        reading_values['calc_usage']= reading_data['calc_usage']
        reading_records_values[reading_id]= reading_values
        readingRec = reading_pool.do_update_reset(cr, uid, [reading_id], 
                                    reading_records_values, context=context)
        return {'type': 'ir.actions.act_window_close'}  
df_reading_record_add()

