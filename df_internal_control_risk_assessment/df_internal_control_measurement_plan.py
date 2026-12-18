'''
Created on July 10, 2012

@author: soporte
'''

import datetime

from osv import osv, fields
from tools.translate import _

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_measurement_plan(osv.osv):
    """Prevention Measurement"""
    _name = 'df.internal.control.measurement.plan'
    _description = 'Prevention of Measurement'
    _inherit = 'df.internal.control.measurement'

    def _function_get_accomplishment_date(self, cr, uid, ids, field_name, 
                                                            arg, context=None):
        if not len(ids):
            return {}
        
        res = {}
        reads = self.read(cr, uid, ids, ['date'])
        now = datetime.date.today()
        for read in reads:
            res_days = -1
            if read['date']:
                year, month, day = read['date'].split('-')
                measurement_date = datetime.date(int(year), int(month), int(day))
                res_days = (measurement_date - now).days 
            else:
                res_days = -1
                
            if res_days > 0:
                res[read['id']] = {
                    'accomplishment_date': _('Time will over %d days') % res_days,
                    'rest_days': res_days
                }
            else:
                res[read['id']] = { 
                    'accomplishment_date': _('Time over %d days ago') %abs(res_days),
                    'rest_days': res_days
                }
        return res
    
    _columns = {
        'prevention_plan_id': 
            fields.many2one('df.internal.control.prevention.plan',
                            'Prevention plan', required=True,
                            states={
                                'open':[('readonly', True)],
                                'close':[('readonly', True)],
                                'cancel':[('readonly', True)]}, 
                            ondelete="cascade"), 
        'accomplishment_date':
            fields.function(_function_get_accomplishment_date, 
                            string='Accomplishment Date', type='char', 
                            multi='var_day'),  
        'rest_days':
            fields.function(_function_get_accomplishment_date, 
                            string='Rest Days', type='integer', 
                            multi='var_day')
    }  
    
    def _check_date(self, cr, uid, ids): 
        for obj in self.browse(cr, uid, ids):
            if obj.prevention_plan_id.date < obj.date:
                return False
        return True
    
    
    _constraints = [(_check_date,
                    'The plan date is to less than the measurement date', 
                    ['date']),                    
                    (upper._check_unique_insesitive,
                     'The name of the measurement must be unique !', 
                     ['name'])] 
    
    _sql_constraints = [('name_uniq', 'unique (name)',
                         'The name of the measurement must be unique !'),]

df_internal_control_measurement_plan()
