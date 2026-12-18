from report import report_sxw
import time

class df_internal_control_responsible_each_subprocess_report(report_sxw.rml_parse):
    _name = 'report.responsible.each.subprocess.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_responsible_each_subprocess_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.responsible.each.subprocess.report', 'df.internal.control.responsible.subprocess', 'df_internal_control_process_management/report/df_internal_control_responsible_each_subprocess_report.rml', 
                      parser=df_internal_control_responsible_each_subprocess_report, header="False")
