from report import report_sxw
import time

class df_internal_control_risk_map_report(report_sxw.rml_parse):
    _name = 'report.risk.map.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_risk_map_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.risk.map.report', 'df.internal.control.risk.map', 'df_internal_control_risk_assessment/report/df_internal_control_risk_map_report.rml', 
                      parser=df_internal_control_risk_map_report, header="False")
