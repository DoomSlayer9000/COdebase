import time
from report import report_sxw


class df_internal_control_graph_bar_evaluation_subprocess_report(report_sxw.rml_parse):
    _name = 'report.graph.bar.evaluation.subprocess.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_graph_bar_evaluation_subprocess_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.graph.bar.evaluation.subprocess.report', 'df.internal.control.graph.bar.evaluation.subprocess',
                      'df_internal_control_process_evaluation/report/df_internal_control_graph_bar_evaluation_subprocess_report.rml',
                      parser=df_internal_control_graph_bar_evaluation_subprocess_report, header="False")
