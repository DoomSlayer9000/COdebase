# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw

class df_hr_p1(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_p1, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
            'time': time,
            'get_data': self.get_data
		})
		self.logo = False

	#To be implemented
	def get_data(self):
		return True


report_sxw.report_sxw('report.p1', 'hr.contract', 'addons/df_hr/report/df_hr_p1.rml', parser=df_hr_p1, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
