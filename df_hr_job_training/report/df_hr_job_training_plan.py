# -*- coding: utf-8 -*-
import time
from report import report_sxw
#import addons

class df_hr_job_training_plan_rpt(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_hr_job_training_plan_rpt, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({'time': time, })

#location = addons.get_module_path("df_hr_job_training")+'/report/df_hr_job_training_plan.rml'
report_sxw.report_sxw('report.job.training.plan',                    #report name
                      'df.hr.job.training.plan',          #data will be taked from this model
                      'addons/df_hr_job_training/report/df_hr_job_training_plan.rml',  #.rml location
                      parser=df_hr_job_training_plan_rpt) #
