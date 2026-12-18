'''
Created on Feb 28, 2013

@author: adre
'''

from osv import osv, fields


class df_internal_control_graph_evaluation_organizational_unit(osv.osv_memory):
    _name = 'df.internal.control.graph.evaluation.organizational.unit'
    _description = 'Trend Assessments By Organizational Unit'
    _columns = {
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan', 
                            'Evaluation plan', required=True),        
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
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
    
df_internal_control_graph_evaluation_organizational_unit()


class df_internal_control_graph_bar_evaluation_organizational_unit(osv.osv_memory):
    _name = 'df.internal.control.graph.bar.evaluation.organizational.unit'
    _description = 'Recent Assessments By Organizational Unit'
    _columns = {
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan', 
                            'Evaluation plan', required=True),        
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                             'Organizational Unit', readonly=True),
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
    
df_internal_control_graph_bar_evaluation_organizational_unit()