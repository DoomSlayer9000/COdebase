import time
from report import report_sxw


class df_internal_control_effective_area_report(report_sxw.rml_parse):
    _name = 'report.effective.area.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_effective_area_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.effective.area.report', 'df.internal.control.effective',
                      'df_internal_control_process_evaluation/report/df_internal_control_effective_area_report.rml',
                      parser=df_internal_control_effective_area_report, header="False")
