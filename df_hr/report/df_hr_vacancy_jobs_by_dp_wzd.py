# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_vacancy_jobs_by_dp_wzd(osv.osv_memory):
	_name = 'df_hr.vacancy.jobs.by.dp.wzd'
	_description = 'Plazas vacantes por áreas'

	def check_report(self, cr, uid, ids, context=None):
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'plazas_vacantes_dpto'
		}

df_hr_vacancy_jobs_by_dp_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
