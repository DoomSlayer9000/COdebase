from report import report_sxw
import time

class df_internal_control_prevention_plan_risk_report(report_sxw.rml_parse):
    _name = 'report.prevention.plan.risk.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_prevention_plan_risk_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.prevention.plan.risk.report', 'df.internal.control.prevention.plan.risk', 'df_internal_control_risk_assessment/report/df_internal_control_prevention_plan_risk_report.rml', 
                      parser=df_internal_control_prevention_plan_risk_report, header="False")