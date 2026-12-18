import time
from report import report_sxw


class df_internal_control_vulnerable_area_report(report_sxw.rml_parse):
    _name = 'report.vulnerable.area.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_vulnerable_area_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.vulnerable.area.report', 'df.internal.control.vulnerable',
                      'df_internal_control_process_evaluation/report/df_internal_control_vulnerable_area_report.rml',
                      parser=df_internal_control_vulnerable_area_report, header="False")
