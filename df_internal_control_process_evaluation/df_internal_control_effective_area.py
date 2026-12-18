'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_effective(osv.osv):
    """Assessment Effective Subprocess"""
    _name = "df.internal.control.effective"
    _description = "Assessment Effective Subprocess"
    _auto = False
    _columns = {
        'name': 
            fields.char('Evaluation Plan', size=200, readonly=True),
        'date_evaluation': 
            fields.date('Date of Evaluation', select=True),
        'typeevaluation_id': 
            fields.many2one('df.internal.control.typeevaluation',
                            'Type Evaluation', readonly=True),
        'typeevaluationperiod_id': 
            fields.many2one('df.internal.control.typeevaluationperiod',
                            'Type Evaluation Period', readonly=True),
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
        'type_evaluation_index':
            fields.related('typeevaluation_id', 'index', type='integer',
                           string='Index')                        
    }
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_internal_control_effective')
        cr.execute("""
             create or replace view df_internal_control_effective as (
                    select distinct evaluation_plan.id as id,
                    evaluation_plan.name as name,
                    evaluation_plan.date_evaluation as date_evaluation,
                    typeevaluation.id as typeevaluation_id,
                    typeevaluationperiod.id as typeevaluationperiod_id,
                    orgaunit.id as organizational_unit_id
                   from df_internal_control_evaluation_plan as evaluation_plan
                       left join df_internal_control_typeevaluation as typeevaluation on (evaluation_plan.type_evaluation_id=typeevaluation.id)
                       left join df_internal_control_typeevaluationperiod as typeevaluationperiod on (evaluation_plan.type_evaluation_period_id=typeevaluationperiod.id)
                       left join df_internal_control_organizational_unit as orgaunit on (evaluation_plan.organizational_unit_id=orgaunit.id)
                     where (typeevaluation.index = 1 or typeevaluation.index = 2)
                     group by evaluation_plan.id,
                             evaluation_plan.name,
                             evaluation_plan.date_evaluation,
                             typeevaluation.id,
                             typeevaluationperiod.id,
                             orgaunit.id
         )""")
        
df_internal_control_effective()
