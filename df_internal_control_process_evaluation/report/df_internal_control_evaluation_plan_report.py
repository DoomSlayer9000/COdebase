import time
from report import report_sxw


class df_internal_control_evaluation_plan_report(report_sxw.rml_parse):
    _name = 'report.evaluation.plan.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_evaluation_plan_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.evaluation.plan.report', 'df.internal.control.evaluation.plan',
                      'df_internal_control_process_evaluation/report/df_internal_control_evaluation_plan_report.rml',
                      parser=df_internal_control_evaluation_plan_report, header="False")
