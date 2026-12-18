from lxml import etree

import tools
from tools.translate import _
from osv import fields, osv
import time


class df_reading_record_history(osv.osv_memory):
    _name = "df.reading.record.history"
    _description = "Meter Reading Record History"
    
    _columns = {
        'resource_id': fields.many2one('df.resource', 'Resource', 
                                    required=True, readonly=True),
        'uom_id': fields.many2one('product.uom', 'Meter', required=True, 
                                  readonly=True),     
        'average_value': fields.integer('Daily Average Usage', required=True),
        'history_ids': fields.dummy(string='History', 
                                    relation='df.reading.history', 
                                    type='one2many', readonly=True)        
    }
    
    
    def default_get(self, cr, uid, fields, context=None):
        res = super(df_reading_record_history, self).default_get(cr, uid, 
                                                    fields, context=context)
        if context is None:
            context = {}
        record_id = context and context.get('active_id', False) or False
        if not record_id:
            return res
        if 'history_ids' in fields:
            history_pool = self.pool.get('df.reading.history')
            reading_pool = self.pool.get('df.reading.record')
            reading = reading_pool.browse(cr, uid, record_id, context=context)
            res['resource_id'] = int(reading.resource_id.id) \
                                             if reading.resource_id else False
            res['uom_id'] = int(reading.uom_id.id) if reading.uom_id else False
            res['average_value'] = reading.average_value
            res['history_ids'] = history_pool.search(cr, uid, 
                                   [('reading_id','=',record_id)], 
                                   order='reading_date desc', context=context)
        return res   
   
df_reading_record_history()