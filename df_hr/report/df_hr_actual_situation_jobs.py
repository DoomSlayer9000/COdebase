# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted
from tools import float_round

class df_hr_actual_situation_jobs(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_actual_situation_jobs, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
			'time': time,
			'get_data': self.get_data,
			'compute_qty_by_gender': self.compute_qty_by_gender,
			'compute_percent': self.compute_percent,
			'grand_total': self.grand_total
		})
		self.logo = False
		self.grand_total = {'aprobada': 0, 'cubierta': 0, 'vacante': 0, 'male': 0, 'female': 0 }

	def get_data(self):
		job_obj = self.pool.get('hr.job')
		pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
		job_ids = job_obj.search(self.cr, self.uid, [('position_id','in',pos_ids)])
		result = []

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			self.grand_total['aprobada'] += job.no_approved_job or 0
			self.grand_total['cubierta'] += job.no_occupied_job or 0
			self.grand_total['vacante'] += job.no_vacancy_job or 0
			pos_categ = is_inserted(job.occupational_cat_id.id, result)
			if pos_categ == -1:
				result.append({	'id': job.occupational_cat_id.id,
								'name': job.occupational_cat_id.name or '',
								'aprobada': job.no_approved_job or 0,
								'cubierta': job.no_occupied_job or 0,
								'vacante': job.no_vacancy_job or 0
								})
			else:
				result[pos_categ]['aprobada'] += job.no_approved_job or 0
				result[pos_categ]['cubierta'] += job.no_occupied_job or 0
				result[pos_categ]['vacante'] += job.no_vacancy_job or 0

		return result

	def compute_qty_by_gender(self, categ_id, gender):
		job_obj = self.pool.get('hr.job')
		job_ids = job_obj.search(self.cr, self.uid, [])
		qty = 0

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			if job.occupational_cat_id.id == categ_id:
				for emp in job.employee_ids:
					if emp.gender == gender:
						qty += 1;
		self.grand_total[gender] += qty

		return qty

	def compute_percent(self, number1, number2):
		return float_round((number1*100/float(number2)), precision_digits=2)

	def grand_total(self, type):
		return self.grand_total.get(type,0)

report_sxw.report_sxw('report.situacion_actual_plantilla', 'hr.job', 'addons/df_hr/report/df_hr_actual_situation_jobs.rml', parser=df_hr_actual_situation_jobs, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
