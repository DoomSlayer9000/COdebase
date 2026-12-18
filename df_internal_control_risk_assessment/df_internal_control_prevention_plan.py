'''
Created on July 10, 2012

@author: soporte
'''
import time

from osv import osv, fields
from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_prevention_plan(osv.osv):
    """Prevention Plan"""
    _name = 'df.internal.control.prevention.plan'
    _description = 'Prevention Plan'
    _columns = {
        'name':
            fields.char('Name', size=64, required=True),
        'description':
            fields.text('Description'),
        'date': 
            fields.date('Compliance Date', select=True, required=True),
        'date_creation': 
            fields.date('Creation Date', select=True, required=True),    
        'risk_id': 
            fields.many2one('df.internal.control.risk', 'Risk', required=True,
                            ondelete="cascade"),
        'measurement_plan_ids':
            fields.one2many('df.internal.control.measurement.plan',
                            'prevention_plan_id', 'Measurement plans',
                             required=True),                                                           
    }    
    
    _defaults = {  
        'date': lambda *a: time.strftime('%Y-%m-%d'),
        'date_creation': lambda *a: time.strftime('%Y-%m-%d'),              
    }
    
    def _check_date(self, cr, uid, ids): 
    #TODO : check condition and return boolean accordingly
        flag = True
        for plan_obj in self.browse(cr, uid, ids):
            if len(plan_obj.measurement_plan_ids):
                for measurement_obj in plan_obj.measurement_plan_ids:
                    if plan_obj.date < measurement_obj.date:
                        flag = False
        return flag
    
    _constraints = [(_check_date,
                    'The plan date is to less than the measurement date', 
                    ['date']),
                    (upper._check_unique_insesitive,
                     'The Name of the prevention plan must be unique !', 
                     ['name'])] 
    
    _sql_constraints = [('name_uniq', 'unique (name)',
                         'The Name of the prevention plan must be unique !'),]     
    
df_internal_control_prevention_plan()
