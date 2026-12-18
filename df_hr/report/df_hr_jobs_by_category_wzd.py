# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_jobs_by_category_wzd(osv.osv_memory):
	_name = 'df_hr.jobs.by.category.wzd'
	_description = 'Resumen de plantilla por categorias'

	def check_report(self, cr, uid, ids, context=None):
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'plantilla_x_categorias'
		}

df_hr_jobs_by_category_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
