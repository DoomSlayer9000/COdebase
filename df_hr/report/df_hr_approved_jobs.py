# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted

def _get_company_address(company):
	address = False
	concat_address = []
	company_address = company.partner_id.address[0]
	if company_address:
		if company.street: concat_address.append('Calle' + ' ' + company.street)
		if company.number: concat_address.append('No.' + ' ' + company.number)
		street3 = company.street3 and (' ' + 'y' + ' ' + company.street3) or ''
		if company.street2: concat_address.append('e/' + ' ' + company.street2 + street3)
		if not company.street2 and company.street and street3: concat_address.append(street3)
		if company.city: concat_address.append(company.city)
		if company.municipality_id: concat_address.append(company.municipality_id.name)
		if company.state_id: concat_address.append(company.state_id.name)
		if company.country_id: concat_address.append(company.country_id.name)
		if concat_address: address = ", ".join(concat_address)
	return address

class df_hr_approved_jobs(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_approved_jobs, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
			'time': time,
			'get_data': self.get_data,
			'total': self.total,
			'get_company_address': self.get_company_address
		})
		self.logo = False
		self.total = 0

	def get_data(self):
		job_obj = self.pool.get('hr.job')
		pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
		job_ids = job_obj.search(self.cr, self.uid, [(('position_id','in',pos_ids))])
		result = []

		for job in job_obj.browse(self.cr, self.uid, job_ids):
			self.total += job.no_approved_job
			pos_categ = is_inserted(job.occupational_cat_id.id, result)
			if pos_categ == -1:
				result.append({ 'id': job.occupational_cat_id.id,
								'name': job.occupational_cat_id.name,
								'cantidad': job.no_approved_job
								})
			else:
				result[pos_categ]['cantidad'] += job.no_approved_job

		return result

	def total(self):
		return self.total

	def get_company_address(self, company):
		return _get_company_address(company)

report_sxw.report_sxw('report.plantilla_aprobada', 'hr.job', 'addons/df_hr/report/df_hr_approved_jobs.rml', parser=df_hr_approved_jobs, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
