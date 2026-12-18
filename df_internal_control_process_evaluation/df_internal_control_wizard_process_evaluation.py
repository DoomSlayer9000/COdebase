'''
Created on Feb 28, 2013

@author: adre
'''

from osv import osv, fields


class df_internal_control_wizard_process_evaluation(osv.osv_memory):
    _name = 'df.internal.control.wizard.process.evaluation'
    _description = 'Evaluations By Process'
    _columns = {
        'process_id':
            fields.many2one('df.internal.control.process',
                            'Process', readonly=True),
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan',
                            'Evaluation plan', required=True),
        'date':
            fields.date('Date of Evaluation', readonly=True),
        'responsible_id':
            fields.many2one('hr.employee', 'Responsible of Evaluation',
                            required=True),
        'type_evaluation_id':
            fields.many2one('df.internal.control.typeevaluation',
                            'Type Evaluation', readonly=True),
        'type_evaluation_index':
            fields.related('type_evaluation_id', 'index', type='integer',
                           string='Index'),
        'result':
            fields.float('Process Evaluation Result', required=True),
    }

df_internal_control_wizard_process_evaluation()
