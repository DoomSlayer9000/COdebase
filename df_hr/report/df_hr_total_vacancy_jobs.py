# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted


class df_hr_total_vacancy_jobs(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_total_vacancy_jobs, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
			'time': time,
			'get_data': self.get_data,
			'total': self.total
		})
		self.logo = False
		self.total = 0

	def get_data(self):
		job_obj = self.pool.get('hr.job')
		pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
		job_ids = job_obj.search(self.cr, self.uid, [('position_id','in',pos_ids)])
		result = []

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			if job.no_vacancy_job==0 or not job.no_vacancy_job:
				continue
			self.total += job.no_vacancy_job
			pos_cargo = is_inserted(job.position_id.id, result)
			if pos_cargo == -1:
				result.append({ 'id': job.position_id.id,
								'name': job.position_id.name,
								'grupo_escala': job.salarial_group_id.name,
								'categ_ocup': job.occupational_cat_id.code,
								'vacante': job.no_vacancy_job or 0
								})
			else:
				result[pos_cargo]['vacante'] += job.no_vacancy_job or 0

		return result

	def total(self):
		return self.total

report_sxw.report_sxw('report.plazas_vacantes_total', 'hr.job', 'addons/df_hr/report/df_hr_total_vacancy_jobs.rml', parser=df_hr_total_vacancy_jobs, header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
