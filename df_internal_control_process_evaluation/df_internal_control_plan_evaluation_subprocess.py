'''
Created on Nov 8, 2012

@author: adre
'''
import time

from osv import osv, fields

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_plan_evaluation_subprocess(osv.osv):
    """Plan Subprocess Evaluation"""
    _name = 'df.internal.control.plan.evaluation.subprocess'
    _inherit = 'df.internal.control.plan.evaluation.subprocess'
    _description = 'Plan Subprocess Evaluation'
    _columns = {
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            required=True,),
        'control_entity':
            fields.char('Control Entity', size=64, required=True),
        'date':
            fields.date('Date Completed', select=True, required=True),
        'date_creation':
            fields.date('Creation Date', select=True, required=True),
        'measurement_process_evaluation_plan_ids':
            fields.one2many('df.internal.control.measurement.evaluation.subprocess',
                            'plan_process_evaluation_measure_id',
                            'Measurement Subprocess Evaluation',
                             required=True),
        'organizational_unit_id':
            fields.many2one('df.internal.control.organizational.unit',
                             'Organizational Unit', required=True),
    }

    _defaults = {
        'date': lambda *a: time.strftime('%Y-%m-%d'),
        'date_creation': lambda *a: time.strftime('%Y-%m-%d'),
        'subprocess_id': None,
    }
   
    def onchange_subprocess_domain(self, cr, uid, ids,
                                    organizational_unit_id, context=None):
        values = {}
        if organizational_unit_id:
            unit_subprocess_ids = self.pool.\
                            get('df.internal.control.organizational.unit').\
                                browse(cr, uid, organizational_unit_id).unit_subprocess_responsible_ids
                                
            values = {
                'domain': {
                    'subprocess_id':  
                        [('unit_subprocess_responsible_ids', 'in',
                                    [iter.id for iter in unit_subprocess_ids])]
                },
                'value': {
                    'subprocess_id': None
                }
            }

        return values
        
    def _check_date(self, cr, uid, ids): 
    # TODO : check condition and return boolean accordingly
        flag = True
        for plan_obj in self.browse(cr, uid, ids):
            if len(plan_obj.measurement_process_evaluation_plan_ids):
                for measurement_obj in plan_obj.measurement_process_evaluation_plan_ids:
                    if plan_obj.date < measurement_obj.date:
                        flag = False
        return flag
    
    _constraints = [(_check_date,
                    'The plan date is to less than the measurement date',
                    ['date']),
                    (upper._check_unique_insesitive,
                     'The name of the plan subprocess evaluation must be unique !',
                     ['name'])] 
    
    _sql_constraints = [('name_uniq', 'unique (name)',
                         'The name of the plan subprocess evaluation must be unique !'), ]
    
df_internal_control_plan_evaluation_subprocess()
