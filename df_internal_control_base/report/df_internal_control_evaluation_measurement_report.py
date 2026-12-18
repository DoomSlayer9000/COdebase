from report import report_sxw
import time

class df_internal_control_evaluation_measurement_report(report_sxw.rml_parse):
    _name = 'report.evaluation.measurement.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_evaluation_measurement_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.evaluation.measurement.report', 
                      'df.internal.control.evaluation.measurement', 
                      'df_internal_control_base/report/df_internal_control_evaluation_measurement_report.rml', 
                      parser=df_internal_control_evaluation_measurement_report, header="False")