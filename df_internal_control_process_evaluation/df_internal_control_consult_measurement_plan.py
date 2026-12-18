'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_consult_measurement_plan(osv.osv):
    """Plan Measures"""
    _name = "df.internal.control.consult.measurement.plan"
    _description = "Plan Measures"
    _auto = False
    _columns = {
        'name':
            fields.char('Measurement', size=200, readonly=True),
        'id_plan_evaluation_subprocess':
            fields.many2one('df.internal.control.plan.evaluation.subprocess',
                            'Plan evaluation subprocess', readonly=True),
        'control_entity':
            fields.char('Control Entity', size=64, readonly=True),
        'date':
            fields.date('Date Completed', select=True),
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess',
                            'Subprocess', readonly=True),
        'process_id':
            fields.many2one('df.internal.control.process', 'Process',
                            readonly=True),
        'organizational_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
    }
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_internal_control_consult_measurement_plan')
        cr.execute("""
             create or replace view df_internal_control_consult_measurement_plan as (
                  select measurement_evaluation_subprocess.id as id,
                    measurement_evaluation_subprocess.name as name,
                    plan_evaluation_subprocess.id as id_plan_evaluation_subprocess,
                    plan_evaluation_subprocess.control_entity as control_entity,
                    plan_evaluation_subprocess.date as date,                   
                    subprocess.id as subprocess_id,
                    process.id as process_id, 
                    orgaunit.id as organizational_unit_id
                  from df_internal_control_measurement_evaluation_subprocess as measurement_evaluation_subprocess
                       left join df_internal_control_plan_evaluation_subprocess as plan_evaluation_subprocess on (measurement_evaluation_subprocess.plan_process_evaluation_measure_id=plan_evaluation_subprocess.id)
                       left join df_internal_control_organizational_unit as orgaunit on (plan_evaluation_subprocess.organizational_unit_id=orgaunit.id)
                       left join df_internal_control_subprocess as subprocess on (plan_evaluation_subprocess.subprocess_id=subprocess.id)
                       left join df_internal_control_process as process on (subprocess.process_id=process.id)          
                         group by measurement_evaluation_subprocess.id,
                                 measurement_evaluation_subprocess.name,
                                 plan_evaluation_subprocess.id,
                                 plan_evaluation_subprocess.control_entity,
                                 plan_evaluation_subprocess.date,                                
                                 subprocess.id,
                                 process.id,
                                 orgaunit.id
         )""")
        
df_internal_control_consult_measurement_plan()
