import time
from report import report_sxw


class df_internal_control_graph_bar_evaluation_process_report(report_sxw.rml_parse):
    _name = 'report.graph.bar.evaluation.process.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_graph_bar_evaluation_process_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.graph.bar.evaluation.process.report', 'df.internal.control.graph.bar.evaluation.process',
                      'df_internal_control_process_evaluation/report/df_internal_control_graph_bar_evaluation_process_report.rml',
                      parser=df_internal_control_graph_bar_evaluation_process_report, header="False")
