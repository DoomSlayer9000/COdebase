'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_risk_priority_level(osv.osv):
    """Risk Grouped by Priority Level"""
    _name = "df.internal.control.risk.priority.level"
    _description = "Risk Grouped by Priority Level"
    _auto = False
    _columns = {
        'name': 
            fields.char('Name', size=200, readonly=True),
        'priority_level_id': 
            fields.many2one('df.internal.control.assessment.priority.level',
                            'Priority level', readonly=True),
        'subprocess_ids_text':
            fields.text('Subprocesses', readonly=True),
        'objectivespecific_ids_text':
            fields.text('Specific objectives', readonly=True),
        'activity_ids_text':
            fields.text('Activities', readonly=True),
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
        'cant': 
            fields.integer('Risks count', readonly=True),
    }
    
#     def init(self, cr):
#         tools.drop_view_if_exists(cr, 'df_internal_control_risk_priority_level')
#         cr.execute("""
#              create or replace view df_internal_control_risk_priority_level as (
#                   select risk.id as id,
#                          risk.name as name,
#                          risk.priority_level_id as priority_level_id,
#                          risk.organizational_unit_id as organizational_unit_id,                        
#                          (select array_to_string(array_agg(' - ' || df_internal_control_subprocess.name), '\r')
#                                       from df_internal_control_risk
#                                          inner join df_internal_control_subprocess_risk_rel on df_internal_control_risk.id = df_internal_control_subprocess_risk_rel.risk_id
#                                          inner join df_internal_control_subprocess on df_internal_control_subprocess_risk_rel.subprocess_id = df_internal_control_subprocess.id
#                                              where df_internal_control_risk.id = risk.id
#                                              group by df_internal_control_subprocess_risk_rel.risk_id)
#                              as subprocess_ids_text,
#                          (select array_to_string(array_agg(' - ' || df_internal_control_objectivespecific.name), '\r')
#                                       from df_internal_control_risk
#                                          inner join df_internal_control_objectivespecific_risk_rel on df_internal_control_risk.id = df_internal_control_objectivespecific_risk_rel.risk_id
#                                          inner join df_internal_control_objectivespecific on df_internal_control_objectivespecific_risk_rel.objectivespecific_id = df_internal_control_objectivespecific.id
#                                              where df_internal_control_risk.id = risk.id
#                                              group by df_internal_control_objectivespecific_risk_rel.risk_id)
#                              as objectivespecific_ids_text,
#                          (select array_to_string(array_agg(' - ' || df_internal_control_activity.name), '\r')
#                                       from df_internal_control_risk
#                                          inner join df_internal_control_activity_risk_rel on df_internal_control_risk.id = df_internal_control_activity_risk_rel.risk_id
#                                          inner join df_internal_control_activity on df_internal_control_activity_risk_rel.activity_id = df_internal_control_activity.id
#                                              where df_internal_control_risk.id = risk.id
#                                              group by df_internal_control_activity_risk_rel.risk_id)
#                              as activity_ids_text,
#                          count(risk.*) as cant
#                  from df_internal_control_risk as risk
#                  left join df_internal_control_assessment_priority_level as pl on (risk.priority_level_id=pl.id)
#                  left join df_internal_control_organizational_unit as orgaunit on (risk.organizational_unit_id=orgaunit.id)
#                  where risk.historical = false                
#                  group by risk.priority_level_id,
#                     risk.id,
#                     risk.name,
#                     risk.organizational_unit_id
#          )""")
        
df_internal_control_risk_priority_level()
