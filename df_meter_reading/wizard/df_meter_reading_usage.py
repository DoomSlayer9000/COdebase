from lxml import etree

import tools
from tools.translate import _
from osv import fields, osv
import time, datetime


class df_reading_record_usage(osv.osv_memory):
    _name = "df.reading.record.usage"
    _description = "Meter Reading Usage Calculation"
    
    def _calc_value(self, cr, uid, ids, field_name, arg, context={}):
        result = {}
        reading_pool = self.pool.get('df.reading.record')
        reading_data = self.browse(cr, uid, ids, context=context)
        record_id = context['reading_id']
        result[ids[0]] = reading_pool.do_calc_usage_interval(cr, uid, 
                                            [reading_data[0].from_date.id, 
                                             reading_data[0].until_date.id], 
                                                             context)
        return result
    
    _columns = {
        'reading_id':fields.many2one('df.reading.record', 'Reading', 
                                     required=False),
        'from_date':fields.many2one('df.reading.history', 'From', 
                                    required=True, 
                                    domain="[('reading_id','=',reading_id)]"),
        'until_date':fields.many2one('df.reading.history', 'Until', 
                                     required=True, 
                                     domain="[('reading_id','=',reading_id)]"),
        'average_value_old': fields.integer('Present Value', required=True, 
                                            readonly=True),
        'average_value': fields.function(_calc_value, method=True, 
                                         type="integer", store=True,
                                         string='Calculated Value') 
    }

    def default_get(self, cr, uid, fields, context=None):
        
        res = super(df_reading_record_usage, self).default_get(cr, uid, 
                                                    fields, context=context)
        if context is None:
            context = {}
        record_id = context and context.get('reading_id', False) or False
        if not record_id:
            return res
        history_pool = self.pool.get('df.reading.history')
        reading_pool = self.pool.get('df.reading.record')
        res['reading_id'] = record_id
        res['average_value_old'] = reading_pool.read(cr, uid, record_id, 
                                              ['average_value'], 
                                              context=context)['average_value']
        return res
    
    def name_search(self,cr,uid,name='', args=[],operator='like',
                                                    context={}, limit=80):
        ids = []
        if name and len(name) == 2:
            ids = self.search(cr, user, [('code', '=', name)] + args, 
                                                limit=limit, context=context)
        if not ids:
            ids = self.search(cr, user, [('name', operator, name)] + args, 
                                                limit=limit, context=context)
        return self.name_get(cr,uid,ids)
    
    def onchange_date(self, cr, uid, ids, *args):
        calculated_value = {}
        user_pool = self.pool.get('res.users')
        user_data = user_pool.read(cr, uid, uid, ['context_lang'])
        context={'lang': user_data['context_lang'] }
        if False not in args:
            reading_id, history_from, history_until = args
            reading_pool = self.pool.get('df.reading.record')
            calculated_value = {'average_value':\
                                 reading_pool.do_calc_usage_interval(cr, uid, 
                                                [history_from, history_until], 
                                                context = context)}
        return {'value': calculated_value}
    
    def set_usage(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        record_id = context and context.get('reading_id', False) or False
        reading_pool = self.pool.get('df.reading.record')
        reading_data = self.read(cr, uid, ids, context=context)[0]
        if record_id:
            reading_pool.write(cr, uid, record_id, {'calc_usage':False, 
                                                    'average_value':\
                                            reading_data['average_value']}, 
                                             context)
        return {'type': 'ir.actions.act_window_close'}
    
df_reading_record_usage()