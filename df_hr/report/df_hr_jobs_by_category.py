# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted


class df_hr_jobs_by_category(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_jobs_by_category, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
			'time': time,
			'get_data': self.get_data,
			'compute_qty_by_gender': self.compute_qty_by_gender,
			'get_total': self.get_total,
			'grand_total': self.grand_total
		})
		self.logo = False
		self.total = []

	def get_data(self):
		job_obj = self.pool.get('hr.job')
		pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
		job_ids = job_obj.search(self.cr, self.uid, [('position_id','in',pos_ids)])
		result = []

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			pos_type_workforce = is_inserted(job.type_workforce.id, result)
			if pos_type_workforce == -1:
				result.append({ 'id': job.type_workforce.id,
								'name': job.type_workforce.name,
								'categories': [{'id': job.occupational_cat_id.id or 0,
												'name': job.occupational_cat_id.name or ''
												}]
								})
			else:
				pos_categ = is_inserted(job.occupational_cat_id.id, result[pos_type_workforce].get('categories',[]))
				if pos_categ == -1:
					result[pos_type_workforce]['categories'].append({ 	'id': job.occupational_cat_id.id,
																		'name': job.occupational_cat_id.name or ''
																	})
		return result

	def compute_qty_by_gender(self, type_workforce_id, categ_id, gender=None):
		job_obj = self.pool.get('hr.job')
		job_ids = job_obj.search(self.cr, self.uid, [])
		qty = 0

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			if job.type_workforce.id == type_workforce_id and job.occupational_cat_id.id == categ_id:
				if not gender:
					qty += len(job.employee_ids)
				else:
					for emp in job.employee_ids:
						if emp.gender == gender:
							qty += 1;

		pos_t = is_inserted(type_workforce_id, self.total)
		gender_key = 'total' if gender is None else gender
		if pos_t == -1:
			self.total.append({	'id': type_workforce_id,
								gender_key: qty
							})
		else:
			if gender_key in self.total[pos_t]:
				self.total[pos_t][gender_key] += qty
			else:
				self.total[pos_t].update({gender_key: qty})

		return qty


	def get_total(self, type_workforce_id, gender='total'):
		result = 0
		for r in self.total:
			if r.get('id',False) == type_workforce_id:
				result = r.get(gender,0)
		return result

	def grand_total(self):
		result = 0
		for r in self.total:
			result += r.get('total', 0)
		return result


report_sxw.report_sxw('report.plantilla_x_categorias', 'hr.job', 'addons/df_hr/report/df_hr_jobs_by_category.rml', parser=df_hr_jobs_by_category, header='internal')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
