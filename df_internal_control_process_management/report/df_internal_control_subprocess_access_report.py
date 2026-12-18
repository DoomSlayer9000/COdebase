from report import report_sxw
import time

class df_internal_control_subprocess_access_report(report_sxw.rml_parse):
    _name = 'report.subprocess.access.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_subprocess_access_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.subprocess.access.report', 
                      'df.internal.control.security.subprocess.access',
                      'df_internal_control_process_management/report/df_internal_control_subprocess_access_report.rml', 
                      parser=df_internal_control_subprocess_access_report, header="False")
