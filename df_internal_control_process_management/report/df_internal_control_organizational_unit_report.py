from report import report_sxw
import time

class df_internal_control_organizational_unit_report(report_sxw.rml_parse):
    _name = 'report.organizational.unit.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_organizational_unit_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.organizational.unit.report', 'df.internal.control.organizational.unit', 'df_internal_control_process_management/report/df_internal_control_organizational_unit_report.rml', 
                      parser=df_internal_control_organizational_unit_report, header="False")
