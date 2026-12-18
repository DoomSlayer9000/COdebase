# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_total_vacancy_jobs_wzd(osv.osv_memory):
	_name = 'df_hr.total.vacancy.jobs.wzd'
	_description = 'Plazas vacantes'

	def check_report(self, cr, uid, ids, context=None):
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'plazas_vacantes_total'
		}

df_hr_total_vacancy_jobs_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
