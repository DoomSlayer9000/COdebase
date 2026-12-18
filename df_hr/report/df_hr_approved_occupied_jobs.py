# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted


class df_hr_approved_occupied_jobs(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_approved_occupied_jobs, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
			'time': time,
			'get_data': self.get_data,
			'get_total': self.get_total
		})
		self.logo = False
		self.total = {'aprobada': 0, 'cubierta': 0}

	def get_data(self):
		job_obj = self.pool.get('hr.job')
		pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
		job_ids = job_obj.search(self.cr, self.uid, [('position_id','in',pos_ids)])
		result = []

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			self.total['aprobada'] += job.no_approved_job or 0
			self.total['cubierta'] += job.no_occupied_job or 0

			pos_cargo = is_inserted(job.position_id.id, result)
			if pos_cargo == -1:
				result.append({ 'id': job.position_id.id,
								'name': job.position_id.name,
								'grupo_escala': job.salarial_group_id.name,
								'categ_ocup': job.occupational_cat_id.code,
								'aprobada': job.no_approved_job or 0,
								'cubierta': job.no_occupied_job or 0
								})
			else:
				result[pos_cargo]['aprobada'] += job.no_approved_job or 0
				result[pos_cargo]['cubierta'] += job.no_occupied_job or 0

		return result

	def get_total(self, type):
		return self.total.get(type, 0)

report_sxw.report_sxw('report.plantilla_aprobada_y_cubierta', 'hr.job', 'addons/df_hr/report/df_hr_approved_occupied_jobs.rml', parser=df_hr_approved_occupied_jobs, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
