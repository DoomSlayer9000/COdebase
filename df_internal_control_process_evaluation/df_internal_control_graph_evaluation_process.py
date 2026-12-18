'''
Created on Feb 28, 2013

@author: adre
'''

from osv import osv, fields


class df_internal_control_graph_evaluation_process(osv.osv_memory):
    _name = 'df.internal.control.graph.evaluation.process'
    _description = 'Trend Assessments By Process'
    _columns = {
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan', 
                            'Evaluation plan', required=True),
        'process_id':
            fields.many2one('df.internal.control.process', 'Process', 
                            readonly=True),
        'type_evaluation_id':
            fields.many2one('df.internal.control.typeevaluation', 
                            'Type evaluation', readonly=True),
        'date':
            fields.date('Date of evaluation', readonly=True),
        'result':
            fields.float('Process evaluation result', readonly=True),
        'type_evaluation_index':
            fields.related('type_evaluation_id', 'index', type='integer', 
                           string='Index') 
    }    
    
df_internal_control_graph_evaluation_process()


class df_internal_control_graph_bar_evaluation_process(osv.osv_memory):
    _name = 'df.internal.control.graph.bar.evaluation.process'
    _description = 'Recent Assessments By Process'
    _columns = {
        'process_id':
            fields.many2one('df.internal.control.process', 'Process', 
                            readonly=True),
        'type_evaluation_id':
            fields.many2one('df.internal.control.typeevaluation', 
                            'Type evaluation', readonly=True),
        'date':
            fields.date('Date of evaluation', readonly=True),
        'type_evaluation_scale':
            fields.integer('Scale of the type evaluation', readonly=True),
        'type_evaluation_index':
            fields.related('type_evaluation_id', 'index', type='integer', 
                           string='Index') 
    }    
    
df_internal_control_graph_bar_evaluation_process()
