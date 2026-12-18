'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_model_prevention_plan(osv.osv):
    """Model of Risk Prevention Plan"""
    _name = "df.internal.control.model.prevention.plan"
    _description = "Model of Risk Prevention Plan"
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
        'order_number':              
            fields.function(_function_get_order_number, type='integer', 
                            string='No'),
        'company_id':fields.many2one('res.company',
                            'Company', readonly=True),
        'organ_unit_id': 
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', readonly=True),
        'subprocess_id': 
            fields.many2one('df.internal.control.subprocess', 
                            'Activity or Area', readonly=True),
        'risk_id': 
            fields.many2one('df.internal.control.risk', 
                            'Risk', readonly=True),        
        'posible_manifestation_text':
            fields.text('Possible Negative Manifestation', readonly=True),
        'prevention_measure_id': 
            fields.many2one('df.internal.control.measurement.plan', 
                            'Prevention Measurement', readonly=True),
        'employeeexec_id': 
            fields.many2one('hr.employee', 
                            'Executor', readonly=True),
        'employeeresp_id': 
            fields.many2one('hr.employee', 
                            'Responsible', readonly=True),
        'case':fields.text('Compliance Date', readonly=True),          
    }
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_internal_control_model_prevention_plan')
        cr.execute("""
             create or replace view df_internal_control_model_prevention_plan as (
                  SELECT
  prevention_measure.id as id,                
  company.id as company_id,
  organ_unit.id as organ_unit_id,
  subprocess.id as subprocess_id,
  risk.id as risk_id,
    (select array_to_string(array_agg(' - ' || df_internal_control_possiblenemanif.name), '\r')
                                      from df_internal_control_risk
                                         inner join df_internal_control_possiblenemanif_risk_rel on df_internal_control_risk.id = df_internal_control_possiblenemanif_risk_rel.risk_id
                                         inner join df_internal_control_possiblenemanif on df_internal_control_possiblenemanif_risk_rel.possiblenemanif_id = df_internal_control_possiblenemanif.id
                                             where (df_internal_control_risk.id = risk.id and df_internal_control_risk.historical = false)
                                             group by df_internal_control_possiblenemanif_risk_rel.risk_id)
                             as posible_manifestation_text,
   prevention_measure.id as prevention_measure_id,
   employeeexec.id as employeeexec_id,
   employeeresp.id as employeeresp_id,
   to_char(prevention_measure.date,'DD/MM/YYYY') as case
FROM 
  df_internal_control_subprocess as subprocess
   inner join df_internal_control_unit_subprocess_responsible as subpro_organ_unit_resp on subpro_organ_unit_resp.subprocess_id = subprocess.id
   inner join df_internal_control_organizational_unit as organ_unit on organ_unit.id = subpro_organ_unit_resp.organizational_unit_id
   inner join res_company as company on company.id = organ_unit.company_id
   inner join df_internal_control_subprocess_risk_rel as sub_risk_rel on subprocess.id = sub_risk_rel.subprocess_id
    inner join df_internal_control_risk as risk on sub_risk_rel.risk_id = risk.id
     left join df_internal_control_prevention_plan as prevention_plan on prevention_plan.risk_id = risk.id
      left join df_internal_control_measurement_plan as prevention_measure on prevention_measure.prevention_plan_id = prevention_plan.id
       left join hr_employee as employeeexec on employeeexec.id = prevention_measure.executor_id
        left join hr_employee as employeeresp on employeeresp.id = prevention_measure.responsible_id
          where risk.historical = false
                 group by company.id,
                    organ_unit.id,
                    subprocess.id,
                    risk.id,
                    prevention_measure.id,
                    employeeexec.id,
                    employeeresp.id            
         )""")
        
df_internal_control_model_prevention_plan()