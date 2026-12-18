import time
from report import report_sxw


class df_internal_control_variable_evaluation_option_report(report_sxw.rml_parse):
    _name = 'report.variable.evaluation.option.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_variable_evaluation_option_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.variable.evaluation.option.report', 'df.internal.control.variable.evaluation',
                      'df_internal_control_process_evaluation/report/df_internal_control_variable_evaluation_option_report.rml',
                      parser=df_internal_control_variable_evaluation_option_report, header="False")
