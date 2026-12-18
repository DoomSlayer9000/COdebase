# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted


class df_hr_vacancy_jobs_by_dp(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_vacancy_jobs_by_dp, self).__init__(cr, uid, name, context=context)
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
			pos_dpto = is_inserted(job.department_id.id, result)
			if pos_dpto == -1:
				result.append({ 'id': job.department_id.id,
								'name': job.department_id.name,
								'total_vacantes': job.no_vacancy_job,
								'plantillas': [{'id': job.type_workforce.id or 0,
												'name': job.type_workforce.name or '',
												'plazas': [{'cargo': job.position_id.name, 'grupo_salarial': job.salarial_group_id.name, 'categ_ocup': job.occupational_cat_id.code, 'vacante': job.no_vacancy_job}]
												}]
								})
			else:
				result[pos_dpto]['total_vacantes'] += job.no_vacancy_job
				pos_plant = is_inserted(job.type_workforce.id, result[pos_dpto].get('plantillas',[]))
				if pos_plant == -1:
					result[pos_dpto]['plantillas'].append({ 'id': job.type_workforce.id,
															'name': job.type_workforce.name,
															'plazas': [{'cargo': job.position_id.name, 'grupo_salarial': job.salarial_group_id.name, 'categ_ocup': job.occupational_cat_id.code, 'vacante': job.no_vacancy_job}]
															})
				else:
					result[pos_dpto]['plantillas'][pos_plant]['plazas'].append({'cargo': job.position_id.name, 'grupo_salarial': job.salarial_group_id.name, 'categ_ocup': job.occupational_cat_id.code, 'vacante': job.no_vacancy_job })

		return result

	def total(self):
		return self.total


report_sxw.report_sxw('report.plazas_vacantes_dpto', 'hr.job', 'addons/df_hr/report/df_hr_vacancy_jobs_by_dp.rml', parser=df_hr_vacancy_jobs_by_dp, header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
