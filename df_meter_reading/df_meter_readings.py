from osv import osv, fields
import time 
import datetime
from tools.translate import _

class df_reading_record(osv.osv):
    """
    Defines a reading record for an object and a meter reading
    """
    _name = "df.reading.record"
    _description = "Meter Reading Record"
    _rec_name="resource_id"
    
    def _check_usage(self,cr,uid,ids):
        for reading in self.browse(cr, uid, ids):
            if reading.average_value<=0: 
                return False
        return True    
    
    def _msg_check_usage(self, cr, uid, ids, context=None):
        raise osv.except_osv(_('Error occurred while validating the field(s)'), _('Average usage values must be bigger than zero.'))
    
    def _check_date(self, cr, uid, ids):
        for reading in self.browse(cr, uid, ids):
            if reading.reading_date > time.strftime('%Y-%m-%d'): 
                return True
        return True          
   
    def _msg_check_date(self, cr, uid, ids, context=None):
        raise osv.except_osv(_('Error occurred while validating the field(s)'), _('The reading date must be equal to or less than today.'))
       
    _columns = {
        'resource_id': fields.many2one('df.resource', 'Resource', 
                                    required=True),
        'reading_date': fields.date('Reading date', required=True),   
        'uom_id': fields.many2one('product.uom', 'Meter', required=True),  
        'average_value': fields.integer('Daily Average Usage', required=True),   
        'calc_usage':fields.boolean('Calculate Usage', required=True),     
        'base_value': fields.integer('Base Value', required=True, 
                                      readonly=True),
        'reading_value': fields.integer('Reading Value', required=True),
        'accumulated_value': fields.integer('Accumulated Value', 
                                            required=True, readonly=True),
        'history_ids':fields.one2many('df.reading.history', 'reading_id', 
                                      'History', required=False),
    }
    
    _defaults = {
        'base_value' : 0,
        'reading_date' : lambda *a : time.strftime('%Y-%m-%d'), 
        'calc_usage' : lambda *a : False,
     }
    
    _constraints = [(_check_usage,_msg_check_usage, ['average_value']),
                    (_check_date, _msg_check_date, ['reading_date'])]
     
    _sql_constraints = [('resource_meter_uniq', 'unique (resource_id,uom_id)',
                          'The resource and meter combination of values must be unique'),
                        ('reading_value', 'CHECK(reading_value >= 0)',
                          'The reading value must be positive!'),
                        ('average_value', 'CHECK(average_value >= 0)',
                          'The average value must be positive!'), ]
    
    
    def create(self, cr, uid, vals, context=None):
        vals['accumulated_value'] = vals['reading_value']
        id = super(df_reading_record,self).create(cr, uid, vals, context)
        history_pool = self.pool.get('df.reading.history')
        history_data = {
            'reading_date': vals['reading_date'],
            'reading_id': id,
            'base_value': 0,
            'accumulated_value': vals['reading_value'],
            'average_value': vals['average_value'],
            'reading_value': vals['reading_value'],
            'action':'create'
        }
        history_pool.create(cr, uid, history_data, context=context)    
        return id
    
    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
        if 'op' in context.keys() and context['op']=='delete_last':
            pass
        elif 'reading_date' in vals:
            history_pool = self.pool.get('df.reading.history')
            base_value = 0
            if 'base_value' in vals:
                base_value = vals['base_value']
            else:
                reading_pool = self.pool.get('df.reading.record')
                reading = reading_pool.read(cr, uid, ids[0],['base_value'], 
                                            context=context)
                base_value = reading['base_value']
            vals['accumulated_value'] = base_value + vals['reading_value']    
            history_data = {
                'reading_date': vals['reading_date'],
                'reading_id': ids[0],
                'base_value': base_value,
                'accumulated_value': vals['accumulated_value'],
                'reading_value': vals['reading_value'],
                'action':vals['action']
            }
            history_pool.create(cr, uid, history_data, context=context)    
        if 'average_value' in vals and 'calc_usage' not in vals:
            vals['calc_usage'] = False
        return super(df_reading_record, self).write(cr, uid, ids, vals, 
                                                    context=context)
        
    def validate_update_reset(self, cr, uid, ids, reading, update_data, 
                              context=None):
        """
        :params df_meter_reading reading: old meter reading
        :params df_meter_reading reading: new meter reading
        """
        messages = []
        action = update_data['action']
        if update_data['reading_date']<=reading.reading_date:
            msg = ""
            if action == 'update':
                msg = _('''The reading date should be posterior to the last reading date.''')
            else: 
                if action == 'reset':  
                        msg = _('''The reset date should be posterior to the last reading date.''')    
            messages.append(msg)
        if action == 'update':    
            if update_data['reading_value']<=reading.reading_value:
                messages.append(_('''The reading value should be bigger than the last reading value.''')) 
        elif update_data['reset_value']<reading.reading_value:
                messages.append(_('''The reset value should be equal to or bigger than the last reading value.''')) 
        if len(messages)>0:
            raise osv.except_osv(_("Error occurred while validating the field(s)"),"\n".join(messages))   
        return True
    
    def do_calc_usage_interval(self, cr, uid, reading_ids=[], context={}):
        history_pool = self.pool.get('df.reading.history')
        if reading_ids[0]==reading_ids[1]:
           raise osv.except_osv("Error",_('''Two different dates are required to calculate usage. Please select another set of dates.'''))
        if reading_ids[0]>reading_ids[1]:
           raise osv.except_osv("Error",_('''From date must be early than Until Date.''')) 
        readings =  history_pool.browse(cr, uid, reading_ids, context=context)
        return self.do_calc_usage(cr, uid, readings, context=context)
    
    def do_calc_usage_update(self, cr, uid, id, reading_data={}, context={}):
        history_pool = self.pool.get('df.reading.history')
        history_id = history_pool.search(cr, uid, [('reading_id','=',id)], 
                                         limit=1, order='reading_date desc', 
                                         context=context)[0]
        reading =  history_pool.browse(cr, uid, history_id, context=context)
        readings = [reading_data, {'reading_date': reading.reading_date, 
                                   'accumulated_value': \
                                                  reading.accumulated_value}]
        return self.do_calc_usage(cr, uid, readings, context=context)
    
    def do_calc_usage(self, cr, uid, readings, context={}):
        usage = 0
        dateLast = readings[0]['reading_date'].split('-')
        dateFirst = readings[1]['reading_date'].split('-')    
        lastTime = datetime.date(int(dateLast[0]),int(dateLast[1]),
                                 int(dateLast[2]))
        firstTime = datetime.date(int(dateFirst[0]),int(dateFirst[1]),
                                  int(dateFirst[2]))
        deltaTime = lastTime - firstTime 
        deltaValue = readings[0]['accumulated_value'] - \
                                         readings[1]['accumulated_value']
        usage = deltaValue/(deltaTime.days)
        usage = usage if usage > 0 else 1
        return usage
    
    def do_update(self, cr, uid, ids, reading_data={}, context=None):
        history_pool = self.pool.get('df.reading.history')
        for reading in self.browse(cr, uid, ids, context=context):
            newData = reading_data[reading.id]
            newData['accumulated_value'] = reading.base_value + \
                                                    newData['reading_value']
            self.validate_update_reset(cr, uid, ids, reading, newData, 
                                                           context=context)
            if newData['calc_usage']:
                 average_value = self.do_calc_usage_update(cr, uid, 
                                            reading.id, newData, 
                                                    context=context)
                 newData['average_value'] = average_value
            self.write(cr, uid, ids, newData, context=context) 
        return True
    
    
    
    def do_reset(self, cr, uid, ids, reading_data={}, context=None):
        history_pool = self.pool.get('df.reading.history')
        for reading in self.browse(cr, uid, ids, context=context):
            newData = reading_data[reading.id]
            newData['base_value']= newData['base_value'] + \
                            newData['reset_value'] - newData['reading_value']
            newData['accumulated_value'] = newData['base_value'] + \
                                                     newData['reading_value']
            self.validate_update_reset(cr, uid, ids, reading, newData, context)
            if newData['calc_usage']:
                 average_value = self.do_calc_usage_update(cr, uid, \
                                                    reading.id, newData, 
                                                    context=context)
                 newData['average_value'] = average_value
            self.write(cr, uid, ids, newData, context)
        return True
    
    def do_update_reset(self, cr, uid, ids, reading_data={}, context=None):
        for id in ids:
            if reading_data[id]['action'] == 'update':  
                self.do_update(cr, uid, ids, reading_data, context=context)
            if reading_data[id]['action'] == 'reset': 
                self.do_reset(cr, uid, ids, reading_data, context=context)
        return True
    
    def delete_last(self, cr, uid, ids, reading_data={}, context=None):
        user_pool = self.pool.get('res.users')
        user_data = user_pool.read(cr, uid, uid, ['context_lang'])
        if context is None:
            context = {}
        context['lang'] =  user_data['context_lang']
        history_pool = self.pool.get('df.reading.history')
        for reading in self.browse(cr, uid, ids, context=context):
            history_recs = history_pool.search(cr, uid, 
                                            [('reading_id','=',reading.id)], 
                                            limit=2, order='reading_date desc',
                                            context=context)
            if len(history_recs)>1:
                history_rec = history_pool.browse(cr, uid, history_recs[1], 
                                                  context=context)
                reading_data = {
                'reading_date': history_rec.reading_date,
                'base_value': history_rec.base_value,
                'accumulated_value': history_rec.accumulated_value,                
                'reading_value': history_rec.reading_value,
                }
                context['op'] = 'delete_last'
                self.write(cr, uid, reading.id, reading_data, context=context)
                history_pool.unlink(cr, uid, history_recs[0], context=None)
            else:
                raise osv.except_osv("Error",_('''There is only one meter reading record and it can't be deleted.'''))    
        return True
    
df_reading_record()

class df_reading_history(osv.osv):
    """Defines the history for a reading record"""
    
    _name = "df.reading.history"
    _description = "Meter Reading History"
    _rec_name="reading_date"
    
    def _calc_accumulated(self, cr, uid, ids, context=None, *a):
        result = {}
        iter = self.browse(cr, uid, ids)
        for elem in iter:
            result[elem.id] = elem.base_value + elem.reading_value
        return result
    
    _columns = {
        'reading_date': fields.date('Reading date', readonly=True),   
        'reading_id':fields.many2one('df.reading.record', 'Reading', 
                                     required=True, readonly=True),   
        'base_value': fields.integer('Base Value', readonly=True),
        'reading_value': fields.integer('Reading Value', readonly=True),
        'accumulated_value': fields.function(_calc_accumulated, method=True, 
                                             type="integer", 
                                             string='Accumulated Value', 
                                             store=True, readonly=True),
        'action':fields.selection([
            ('update','Update'),
            ('reset','Reset'),
            ('create','Create'),
             ],    'Operation', select=True, readonly=True),
    }
    _sql_constraints = [('reading_date_uniq', 
                         'unique (reading_id,reading_date)', 
                         'There must be one unique meter reading per date.')]
    _order = 'reading_date desc'
    _defaults = {
        'action' : lambda *a : 'update', 
     }
    
    def name_get(self, cr, uid, ids, context={}):
        res = []
        lang = context and context.get('lang', False) or False
        lang_pool = self.pool.get('res.lang')
        lang_id = lang_pool.search(cr, uid, [('code','=',lang)], 
                                   context=context)
        format = lang_pool.read(cr, uid, lang_id, ['date_format'], 
                                         context=context)[0]['date_format']
        for record in self.read(cr, uid, ids, ['reading_date']):
            dateMembers = record['reading_date'].split('-') 
            dateComplete = datetime.date(int(dateMembers[0]),
                                         int(dateMembers[1]),
                                         int(dateMembers[2]))
            record['reading_date'] = dateComplete.strftime(format)
            res.append((record['id'], record['reading_date']))
        return res
    
    def name_search(self,cr,uid,name='', args=[],operator='like',context={}, 
                    limit=80):
        ids = []
        ids = self.search(cr, uid, args , limit=limit, context=context)
        return self.name_get(cr,uid,ids,context=context)
        
df_reading_history()
