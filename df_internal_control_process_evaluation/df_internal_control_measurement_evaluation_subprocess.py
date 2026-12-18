'''
Created on Nov 8, 2012

@author: adre
'''

from osv import osv, fields

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_measurement_evaluation_subprocess(osv.osv):
    """Measurement Subprocess Evaluation"""
    _name = 'df.internal.control.measurement.evaluation.subprocess'
    _description = 'Measurement Subprocess Evaluation'
    _inherit = 'df.internal.control.measurement'
    _columns = {
        'plan_process_evaluation_measure_id':
            fields.many2one('df.internal.control.plan.evaluation.subprocess',
                            'Plan Evaluation Subprocess', required=True,
                            states={
                                'open': [('readonly', True)],
                                'close': [('readonly', True)],
                                'cancel': [('readonly', True)]},
                            ondelete="cascade"),
        'type_rule_id':
            fields.many2one('df.internal.control.typerule', 'Type of Rule',
                            required=True,
                            states={
                                'open': [('readonly', True)],
                                'close': [('readonly', True)],
                                'cancel': [('readonly', True)]}),
#        'subprocess_date':
#             fields.date('Measurement Evaluation Date'),
    }

    _defaults = {
        'type_rule_id':
            lambda self, cr, uid, context = None:
                self.pool.get('df.internal.control.typerule').\
                    search(cr, uid, [('index', '=', 1)], context=context)[0],
#         'subprocess_date': 
#             lambda self, cr, uid, context=None:
#                     super(df_internal_control_measurement_evaluation_subprocess, 
#                           self)._get_default_date(cr, uid, context=context)

    }

    def _check_date(self, cr, uid, ids):
    # TODO : check condition and return boolean accordingly
        for obj in self.browse(cr, uid, ids):
            if obj.plan_process_evaluation_measure_id.date < obj.date:
                return False
        return True

    _constraints = [(_check_date,
                     'The plan date is to less than the measurement date',
                      ['date']),
                    (upper._check_unique_insesitive,
                     'The name of the measurement subprocess evaluation must be unique !',
                     ['name'])] 

    _sql_constraints = [('name_uniq', 'unique (name)',
                         'The name of the measurement subprocess evaluation must be unique !'), ]

df_internal_control_measurement_evaluation_subprocess()

