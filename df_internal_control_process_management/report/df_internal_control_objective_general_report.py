from report import report_sxw
import time

class df_internal_control_objective_general_report(report_sxw.rml_parse):
    _name = 'report.objective.general.report'
    
    def __init__(self, cr, uid, name, context):
        super(df_internal_control_objective_general_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({'time':time})
                   

report_sxw.report_sxw('report.objective.general.report', 'df.internal.control.objectivegeneral', 'df_internal_control_process_management/report/df_internal_control_objective_general_report.rml', 
                      parser=df_internal_control_objective_general_report, header="False")
