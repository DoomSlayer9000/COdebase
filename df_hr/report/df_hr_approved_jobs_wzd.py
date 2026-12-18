# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_approved_jobs_wzd(osv.osv_memory):
	_name = 'df_hr.approved.jobs.wzd'
	_description = 'Plantilla aprobada'

	def check_report(self, cr, uid, ids, context=None):
		data = self.read(cr, uid, ids, context=context)[0]
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'plantilla_aprobada',
			'datas': data,
		}

df_hr_approved_jobs_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
