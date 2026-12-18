import time
from report import report_sxw


class df_internal_control_consult_plan_measure_report(report_sxw.rml_parse):
    _name = 'report.consult.plan.measure.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_consult_plan_measure_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.consult.plan.measure.report', 'df.internal.control.consult.measurement.plan',
                      'df_internal_control_process_evaluation/report/df_internal_control_consult_plan_measure_report.rml',
                      parser=df_internal_control_consult_plan_measure_report, header="False")
