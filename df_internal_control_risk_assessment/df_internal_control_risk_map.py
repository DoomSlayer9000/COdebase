'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_risk_map(osv.osv):
    """Risk Map"""
    _name = "df.internal.control.risk.map"
    _description = "Risk Map"
    _auto = False
    
    def _function_get_order_number(self, cr, uid, ids, field_name,
                                                        arg, context=None):
        if not len(ids):
            return {}

        res = {}
        for my_index, my_id in enumerate(ids):
            res[my_id] = my_index + 1 
        return res
    
    _columns = {
        'name': 
            fields.char('Name', size=200, readonly=True),
        'type_risk_id': 
            fields.many2one('df.internal.control.assessment.type.risk',
                            'Type of risk', readonly=True),
        'frequency_id': 
            fields.many2one('df.internal.control.assessment.frequency',
                            'Frequency', readonly=True),
        'impact_id': 
            fields.many2one('df.internal.control.assessment.impact',
                            'Impact', readonly=True),
        'level_detection_id': 
            fields.many2one('df.internal.control.assessment.level.detection',
                            'Level of detection', readonly=True),
        'priority_level_id': 
            fields.many2one('df.internal.control.assessment.priority.level',
                            'Priority level', readonly=True),
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
        'subprocess_ids_text':
            fields.text('Subprocesses', readonly=True),
        'source_risk':
            fields.text('Source of risk', readonly=True),
        'objectivespecific_text':
            fields.text('Specific objectives', readonly=True),
        'estimated_loss':
            fields.float('Estimated loss', False, readonly=True),
        'expected_loss':
            fields.float('Expected loss', False, readonly=True),
        'order_number':              
            fields.function(_function_get_order_number, type='integer',
                            string='No')    
                    
    }
    
#     def init(self, cr):
#         tools.drop_view_if_exists(cr, 'df_internal_control_risk_map')
#         cr.execute("""
#                  create or replace view df_internal_control_risk_map as (
#                       select risk.id as id,
#                              risk.name as name,
#                              risk.type_risk_id as type_risk_id,
#                              risk.organizational_unit_id as organizational_unit_id,
#                              (select array_to_string(array_agg(' - ' || df_internal_control_subprocess.name), '\r')
#                                       from df_internal_control_risk
#                                          inner join df_internal_control_subprocess_risk_rel on df_internal_control_risk.id = df_internal_control_subprocess_risk_rel.risk_id
#                                          inner join df_internal_control_subprocess on df_internal_control_subprocess_risk_rel.subprocess_id = df_internal_control_subprocess.id
#                                              where df_internal_control_risk.id = risk.id
#                                              group by df_internal_control_subprocess_risk_rel.risk_id)
#                              as subprocess_ids_text,
#                              risk.source_risk as source_risk,
#                              (select array_to_string(array_agg(' - ' || df_internal_control_objectivespecific.name), '\r')
#                                       from df_internal_control_risk
#                                          inner join df_internal_control_objectivespecific_risk_rel on df_internal_control_risk.id = df_internal_control_objectivespecific_risk_rel.risk_id
#                                          inner join df_internal_control_objectivespecific on df_internal_control_objectivespecific_risk_rel.objectivespecific_id = df_internal_control_objectivespecific.id
#                                              where df_internal_control_risk.id = risk.id
#                                              group by df_internal_control_objectivespecific_risk_rel.risk_id)
#                              as objectivespecific_text,
#                              risk.frequency_id as frequency_id,
#                              risk.impact_id as impact_id,
#                              risk.level_detection_id as level_detection_id,
#                              risk.priority_level_id as priority_level_id,
#                              risk.estimated_loss as estimated_loss,
#                              risk.expected_loss as expected_loss                         
#                      from df_internal_control_risk as risk
#                      left join df_internal_control_assessment_type_risk as tr on (risk.type_risk_id=tr.id)
#                      left join df_internal_control_assessment_frequency as fre on (risk.frequency_id=fre.id)
#                      left join df_internal_control_assessment_impact as imp on (risk.impact_id=imp.id)
#                      left join df_internal_control_assessment_level_detection as levdet on (risk.level_detection_id=levdet.id)
#                      left join df_internal_control_assessment_priority_level as levpri on (risk.priority_level_id=levpri.id)
#                      left join df_internal_control_organizational_unit as orgaunit on (risk.organizational_unit_id=orgaunit.id)
#                      where risk.historical = false                    
#                      group by risk.id,
#                      risk.name,
#                      risk.type_risk_id,
#                      risk.organizational_unit_id,
#                      risk.source_risk,
#                      risk.frequency_id,
#                      risk.impact_id,
#                      risk.level_detection_id,
#                      risk.priority_level_id,
#                      risk.estimated_loss,
#                      risk.expected_loss
#              )""")
        
df_internal_control_risk_map()
