'''
Created on Feb 28, 2013

@author: adre
'''

from osv import osv, fields


class df_internal_control_graph_evaluation_subprocess(osv.osv_memory):
    _name = 'df.internal.control.graph.evaluation.subprocess'
    _description = 'Trend Assessments By Subprocess'
    _columns = {
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan', 
                            'Evaluation plan', required=True),
        'evaluation_subprocess_id':
            fields.many2one('df.internal.control.evaluation.subprocess', 
                            'Subprocess Evaluation', required=True),        
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess', 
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
    
df_internal_control_graph_evaluation_subprocess()


class df_internal_control_graph_bar_evaluation_subprocess(osv.osv_memory):
    _name = 'df.internal.control.graph.bar.evaluation.subprocess'
    _description = 'Recent Assessments By Subprocess'
    _columns = {
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan', 
                            'Evaluation plan', required=True),        
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess', 
                            readonly=True),
        'evaluation_subprocess_id':
            fields.many2one('df.internal.control.evaluation.subprocess', 
                            'Subprocess Evaluation', readonly=True),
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
    
df_internal_control_graph_bar_evaluation_subprocess()