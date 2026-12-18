import time
from report import report_sxw


class df_internal_control_wizard_organizationalunit_evaluation_report(report_sxw.rml_parse):
    _name = 'report.wizard.organizationalunit.evaluation.report'

    def __init__(self, cr, uid, name, context):
        super(df_internal_control_wizard_organizationalunit_evaluation_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'df_internal_control_process_evaluation': time})

report_sxw.report_sxw('report.wizard.organizationalunit.evaluation.report', 'df.internal.control.wizard.organizationalunit.evaluation',
                      'df_internal_control_process_evaluation/report/df_internal_control_wizard_organizationalunit_evaluation_report.rml',
                      parser=df_internal_control_wizard_organizationalunit_evaluation_report, header="False")
