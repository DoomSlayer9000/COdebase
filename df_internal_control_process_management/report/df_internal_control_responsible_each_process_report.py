from report import report_sxw
import time

class df_internal_control_responsible_each_process_report(report_sxw.rml_parse):
    _name = 'report.responsible.each.process.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_responsible_each_process_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.responsible.each.process.report', 'df.internal.control.responsible.process', 'df_internal_control_process_management/report/df_internal_control_responsible_each_process_report.rml', 
                      parser=df_internal_control_responsible_each_process_report, header="False")
