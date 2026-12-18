# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_actual_situation_jobs_wzd(osv.osv_memory):
	_name = 'df_hr.actual.situation.jobs.wzd'
	_description = 'Situación actual de la plantilla'

	def check_report(self, cr, uid, ids, context=None):
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'situacion_actual_plantilla'
		}

df_hr_actual_situation_jobs_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
