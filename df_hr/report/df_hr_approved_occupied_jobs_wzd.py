# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_approved_occupied_jobs_wzd(osv.osv_memory):
	_name = 'df_hr.approved.occupied.jobs.wzd'
	_description = 'Plantilla aprobada y cubierta'

	def check_report(self, cr, uid, ids, context=None):
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'plantilla_aprobada_y_cubierta'
		}

df_hr_approved_occupied_jobs_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
