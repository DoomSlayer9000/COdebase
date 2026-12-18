from report import report_sxw
import time

class df_internal_control_prevention_plan_report(report_sxw.rml_parse):
    _name = 'report.prevention.plan.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_prevention_plan_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.prevention.plan.report', 'df.internal.control.prevention.plan', 'df_internal_control_risk_assessment/report/df_internal_control_prevention_plan_report.rml', 
                      parser=df_internal_control_prevention_plan_report, header="False")
