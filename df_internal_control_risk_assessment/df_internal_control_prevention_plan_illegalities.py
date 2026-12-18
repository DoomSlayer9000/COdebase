'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_prevention_plan_illegalities(osv.osv):
    """Illegalities Prevention Plan"""
    _name = "df.internal.control.prevention.plan.illegalities"
    _description = "Illegalities Prevention Plan"
    _auto = False
    _columns = {
        'name': 
            fields.char('Name', size=200, readonly=True),
        'risk_id': 
            fields.many2one('df.internal.control.risk', 'Risk', readonly=True),
        'subprocess_ids_text':
            fields.text('Subprocesses', readonly=True),
        'indiscipline': 
            fields.boolean('Indiscipline'),
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
    }
    
#     def init(self, cr):
#         tools.drop_view_if_exists(cr, 'df_internal_control_prevention_plan_illegalities')
#         cr.execute("""
#              create or replace view df_internal_control_prevention_plan_illegalities as (
#                   select prevention_plan.id as id,
#                          prevention_plan.name as name,
#                          risk.id as risk_id,
#                          risk.organizational_unit_id as organizational_unit_id,
#                          (select array_to_string(array_agg(' - ' || df_internal_control_subprocess.name), '\r')
#                                       from df_internal_control_prevention_plan
#                                          inner join df_internal_control_risk on prevention_plan.risk_id=df_internal_control_risk.id
#                                          inner join df_internal_control_subprocess_risk_rel on df_internal_control_risk.id = df_internal_control_subprocess_risk_rel.risk_id
#                                          inner join df_internal_control_subprocess on df_internal_control_subprocess_risk_rel.subprocess_id = df_internal_control_subprocess.id
#                                              where df_internal_control_prevention_plan.id = prevention_plan.id
#                                              group by df_internal_control_subprocess_risk_rel.risk_id)
#                              as subprocess_ids_text,
#                          risk.indiscipline as indiscipline,
#                          count(prevention_plan.*) as cant
#                  from df_internal_control_prevention_plan as prevention_plan
#                  left join df_internal_control_risk as risk on (prevention_plan.risk_id=risk.id)
#                  left join df_internal_control_organizational_unit as orgaunit on (risk.organizational_unit_id=orgaunit.id)
#                  where ( risk.indiscipline=true and risk.historical = false  )
#                  group by prevention_plan.id,
#                     prevention_plan.name,
#                     risk.id,
#                     risk.organizational_unit_id,
#                     risk.indiscipline                  
#          )""")
        
df_internal_control_prevention_plan_illegalities()
