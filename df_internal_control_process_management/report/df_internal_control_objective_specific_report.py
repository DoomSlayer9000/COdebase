from report import report_sxw
import time

class df_internal_control_objective_specific_report(report_sxw.rml_parse):
    _name = 'report.objective.specific.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_objective_specific_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.objective.specific.report', 'df.internal.control.objectivespecific', 'df_internal_control_process_management/report/df_internal_control_objective_specific_report.rml', 
                      parser=df_internal_control_objective_specific_report, header="False")
