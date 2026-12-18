'''
Created on Feb 28, 2013

@author: adre
'''

from osv import osv, fields


class df_internal_control_wizard_subprocess_evaluation(osv.osv_memory):
    _name = 'df.internal.control.wizard.subprocess.evaluation'
    _description = 'Evaluations By Subprocess'
    _columns = {
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess',
                            'Subprocess', readonly=True),
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan',
                            'Evaluation Plan', required=True),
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
            fields.float('Subprocess Evaluation Result', required=True),
    }

df_internal_control_wizard_subprocess_evaluation()
